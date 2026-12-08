"""Mutation testing of the Ground Truth fixtures (R01-R15).

Two mutant families are checked against the fixture expectations:

* AST mutants: single-point source mutations of each reference classifier and
  the module functions it calls (relational operators, integer constants,
  and/or, removed ``not``, +/-, disabled ``if`` guards, dropped literal
  elements, dropped characters of character-set strings).
* Curated mutants (``domain_mutants.py``): plausible misreadings of the contract.

A mutant is *killed* when some in-domain fixture's expected outcome differs
from the mutant's outcome. Survivors are re-run on the verifier probes and on
deterministic fuzz inputs, using the reference classifier as the reference:

* killed there  -> FIXTURE GAP: a fixture is missing (witness printed)
* never killed  -> likely an equivalent mutant (listed for manual triage)

Usage: python mutation_test.py [R01 R07 ...] [--report PATH] [--workers N]
"""

import argparse
import ast
from collections import Counter, defaultdict
import copy
import inspect
import multiprocessing as mp
import re
from pathlib import Path
import sys
import time

import qa_common
from qa_common import OUT_OF_SCOPE, REGISTRY, fixtures, same_outcome, short

TASK_TIMEOUT = 90

# Survivors reviewed and accepted, with the reason. They stay visible in the
# report as "accepted" instead of "GAP". Patterns match mutant descriptions.
ACCEPTED = [
    ("R11", r"^_until_calendar:63\.",
     "Per-month UNTIL day limits. R06 fixtures pin every month length, R11 fixtures keep "
     "one 31-day, one 30-day and the February boundaries, and the verifier compares UNTIL "
     "with datetime.strptime for every month and day 0-32 (r11_probes)."),
    ("R11", r"^_until_calendar:58\.33 4 -> 5$",
     "Field-slicing mutant that differs only for year 0000 with particular month digits; "
     "an implementation detail killed by the verifier probes."),
]

_COMPARE_SWAP = {
    ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt,
    ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In,
    ast.Is: ast.IsNot, ast.IsNot: ast.Is,
}
_OP_SYMBOL = {
    ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=", ast.Eq: "==", ast.NotEq: "!=",
    ast.In: "in", ast.NotIn: "not in", ast.Is: "is", ast.IsNot: "is not",
}


# ------------------------------------------------------------ AST mutants

def _module_functions(tree):
    return {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}


def _reachable(tree, root):
    functions = _module_functions(tree)
    seen, stack = [], [root]
    while stack:
        name = stack.pop()
        if name in seen or name not in functions:
            continue
        seen.append(name)
        for node in ast.walk(functions[name]):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in functions:
                stack.append(node.id)
    return seen


def _referenced_names(tree, function_names):
    functions = _module_functions(tree)
    return {
        node.id
        for name in function_names
        for node in ast.walk(functions[name])
        if isinstance(node, ast.Name)
    }


def _mutation_sites(tree, root):
    """Deterministic list of (node, owner) for the mutable region."""
    targets = _reachable(tree, root)
    names = _referenced_names(tree, targets)
    sites = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in targets:
            sites.extend((child, node.name) for child in ast.walk(node))
        elif isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id in names for t in node.targets
        ):
            owner = "/".join(t.id for t in node.targets if isinstance(t, ast.Name))
            sites.extend((child, owner) for child in ast.walk(node.value))
    return sites


def _charset_string(node):
    return (
        isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        and node.func.id in ("frozenset", "set") and len(node.args) == 1
        and isinstance(node.args[0], ast.Constant) and type(node.args[0].value) is str
        and len(node.args[0].value) > 1
    )


def _operators(node):
    """Yield (op_key, description) pairs applicable to one node."""
    if isinstance(node, ast.Compare):
        for i, op in enumerate(node.ops):
            new = _COMPARE_SWAP.get(type(op))
            if new:
                yield ("cmp", i), f"{_OP_SYMBOL[type(op)]} -> {_OP_SYMBOL[new]}"
    elif isinstance(node, ast.Constant) and type(node.value) is int:
        yield ("int", 1), f"{node.value} -> {node.value + 1}"
        yield ("int", -1), f"{node.value} -> {node.value - 1}"
    elif isinstance(node, ast.BoolOp):
        yield ("bool",), "and -> or" if isinstance(node.op, ast.And) else "or -> and"
    elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        yield ("not",), "remove not"
    elif isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)):
        yield ("arith",), "+ -> -" if isinstance(node.op, ast.Add) else "- -> +"
    elif isinstance(node, ast.If):
        yield ("if-false",), "disable if (test -> False)"
        yield ("if-true",), "force if (test -> True)"
    elif isinstance(node, (ast.Tuple, ast.Set, ast.List)) and len(node.elts) >= 2 and all(
        isinstance(e, ast.Constant) for e in node.elts
    ):
        for i, element in enumerate(node.elts):
            yield ("drop", i), f"drop element {element.value!r}"
    elif _charset_string(node):
        for i, char in enumerate(node.args[0].value):
            yield ("dropchar", i), f"drop char {char!r} from charset"


def _apply(node, op_key):
    kind = op_key[0]
    if kind == "cmp":
        node.ops[op_key[1]] = _COMPARE_SWAP[type(node.ops[op_key[1]])]()
    elif kind == "int":
        node.value += op_key[1]
    elif kind == "bool":
        node.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
    elif kind == "not":
        node.op = ast.UAdd()  # placeholder, replaced below via operand passthrough
    elif kind == "arith":
        node.op = ast.Sub() if isinstance(node.op, ast.Add) else ast.Add()
    elif kind == "if-false":
        node.test = ast.Constant(False)
    elif kind == "if-true":
        node.test = ast.Constant(True)
    elif kind == "drop":
        del node.elts[op_key[1]]
    elif kind == "dropchar":
        text = node.args[0].value
        node.args[0].value = text[:op_key[1]] + text[op_key[1] + 1:]


class _RemoveUAddNot(ast.NodeTransformer):
    """Turn the placeholder ``+x`` produced for a removed ``not`` back into ``x``."""

    def visit_UnaryOp(self, node):
        self.generic_visit(node)
        if isinstance(node.op, ast.UAdd) and getattr(node, "_qa_removed_not", False):
            return node.operand
        return node


def _parse(requirement):
    classifier = REGISTRY[requirement]["classifier"]
    module = sys.modules[classifier.__module__]
    source = inspect.getsource(module)
    return module, ast.parse(source), classifier.__name__


def list_ast_mutants(requirement):
    _, tree, root = _parse(requirement)
    mutants = []
    for index, (node, owner) in enumerate(_mutation_sites(tree, root)):
        for op_key, description in _operators(node):
            where = f"{getattr(node, 'lineno', '?')}.{getattr(node, 'col_offset', '?')}"
            mutants.append((index, op_key, f"{owner}:{where} {description}"))
    # Chained comparisons and nested operators can share a position.
    seen = Counter()
    unique = []
    for index, op_key, description in mutants:
        seen[description] += 1
        suffix = f" #{seen[description]}" if seen[description] > 1 else ""
        unique.append((index, op_key, description + suffix))
    return unique


def build_ast_mutant(requirement, index, op_key):
    module, tree, root = _parse(requirement)
    tree = copy.deepcopy(tree)
    node, _ = _mutation_sites(tree, root)[index]
    _apply(node, op_key)
    if op_key[0] == "not":
        node._qa_removed_not = True
        tree = _RemoveUAddNot().visit(tree)
    ast.fix_missing_locations(tree)
    namespace = {"__name__": module.__name__ + "__mutant", "__file__": module.__file__}
    exec(compile(tree, module.__file__, "exec"), namespace)  # noqa: S102 - local reference code
    return namespace[root]


# ------------------------------------------------------------ evaluation

def _safe(function, value):
    try:
        result = function(value)
    except Exception as error:  # noqa: BLE001
        return "<crash>", {"crash": f"{type(error).__name__}"}
    if isinstance(result, tuple):
        return result
    return "?", result


def evaluate(mutant, context):
    """Classify one mutant. ``context`` holds fixtures and reference outcomes."""
    fixture_kills, guard_kills, label_kills = [], [], []
    for case in context["fixtures"]:
        part, outcome = _safe(mutant, case["input"])
        if case["partition"] is None:
            if not same_outcome(outcome, OUT_OF_SCOPE):
                guard_kills.append(case["id"])
        elif not same_outcome(outcome, case["expected"]):
            fixture_kills.append(case["id"])
        elif part not in ("?", case["partition"].split("-")[1]):
            label_kills.append(case["id"])
    if fixture_kills:
        return {"status": "killed", "by": fixture_kills}
    for pool in ("probes", "fuzz"):
        for value, (_, expected) in context[pool]:
            _, outcome = _safe(mutant, value)
            if not same_outcome(outcome, expected):
                return {
                    "status": "GAP", "pool": pool, "witness": short(value),
                    "reference": short(expected), "mutant": short(outcome),
                    "guard_kills": guard_kills,
                }
    if guard_kills:
        return {"status": "killed-guard", "by": guard_kills}
    if label_kills:
        return {"status": "label-only", "by": label_kills}
    return {"status": "equivalent?"}


def build_context(requirement):
    classifier = REGISTRY[requirement]["classifier"]
    probes = [(v, classifier(v)) for v in REGISTRY[requirement]["probes"]()]
    fuzz, crashes = qa_common.fuzz_inputs(requirement)
    return {
        "fixtures": fixtures(requirement),
        "probes": probes,
        "fuzz": [(v, classifier(v)) for v in fuzz],
        "fuzz_crashes": crashes,
    }


_WORKER = {}


def _init_worker(requirement):
    _WORKER["requirement"] = requirement
    _WORKER["context"] = build_context(requirement)


def _run_ast_mutant(item):
    index, op_key, description = item
    requirement = _WORKER["requirement"]
    try:
        mutant = build_ast_mutant(requirement, index, op_key)
    except Exception as error:  # noqa: BLE001
        return description, {"status": "invalid", "error": f"{type(error).__name__}: {error}"}
    return description, evaluate(mutant, _WORKER["context"])


def run_ast_mutants(requirement, workers):
    items = list_ast_mutants(requirement)
    results = {}
    pending = list(items)
    while pending:
        with mp.Pool(workers, initializer=_init_worker, initargs=(requirement,)) as pool:
            handles = [(item, pool.apply_async(_run_ast_mutant, (item,))) for item in pending]
            pending = []
            timed_out = False
            for item, handle in handles:
                if timed_out:
                    if handle.ready():
                        description, result = handle.get()
                        results[description] = result
                    else:
                        pending.append(item)
                    continue
                try:
                    description, result = handle.get(timeout=TASK_TIMEOUT)
                    results[description] = result
                except mp.TimeoutError:
                    results[item[2]] = {"status": "timeout"}
                    timed_out = True
            if timed_out:
                pool.terminate()
    return _mark_accepted(requirement, results)


# Mutants with no observable difference, reviewed by hand as equivalent for
# in-domain behavior. Anything not listed stays "equivalent?" (unreviewed).
DOMAIN_GUARD = "Changes only the input-domain guard; in-domain behavior is unchanged."
REVIEWED_EQUIVALENT = [
    ("R01", r"^R01_ALPHABET:", DOMAIN_GUARD),
    ("R07", r"^_is_ipv6:63\.4 disable if",
     "Early return for text without ':'; IPv6Address rejects such text anyway."),
    ("R07", r"^r07:(94\.24|98\.21) ",
     "Length short-circuit before the numeric range check; the value comparison decides."),
    ("R08", r"^r08:(24|27)\.", DOMAIN_GUARD),
    ("R09", r"^_decode_decimal:(57|58|62|63)\.",
     "Threshold of the huge-exponent shortcut; any representative beyond the grid gives the same result."),
    ("R10", r"^parse_version:25\.", DOMAIN_GUARD),
    ("R12", r"^(_dns_name|_finite_seconds|_cookie_input):", DOMAIN_GUARD),
    ("R14", r"^r14:44\.", DOMAIN_GUARD),
]


def _mark_accepted(requirement, results):
    for description, result in results.items():
        if result["status"] == "equivalent?":
            for req, pattern, reason in REVIEWED_EQUIVALENT:
                if req == requirement and re.search(pattern, description):
                    result["status"], result["reason"] = "equivalent", reason
                    break
        if result["status"] != "GAP":
            continue
        for req, pattern, reason in ACCEPTED:
            if req == requirement and re.search(pattern, description):
                result["status"], result["reason"] = "accepted", reason
                break
    return results


# ------------------------------------------------------------ reporting

def summarize(requirement, ast_results, curated_results, context, lines):
    counts = Counter(result["status"] for result in ast_results.values())
    killed = counts["killed"] + counts["killed-guard"] + counts["timeout"]
    behavioral = (sum(counts.values()) - counts["invalid"] - counts["label-only"]
                  - counts["equivalent?"] - counts["equivalent"])
    score = 100 * killed / behavioral if behavioral else 100.0
    lines.append(f"### {requirement}")
    lines.append("")
    lines.append(
        f"AST mutants: {sum(counts.values())} generated; {counts['killed']} killed by in-domain fixtures, "
        f"{counts['killed-guard']} only by scope guards, {counts['timeout']} timeouts (counted killed), "
        f"**{counts['GAP']} fixture gaps**, {counts['label-only']} label-only, "
        f"{counts['accepted']} accepted survivors, "
        f"{counts['equivalent']} reviewed equivalent, "
        f"**{counts['equivalent?']} unreviewed without observable difference**, "
        f"{counts['invalid']} not compilable. "
        f"Mutation score over behavior-changing mutants: **{score:.1f}%**."
    )
    curated_killed = sum(r["status"] in ("killed", "killed-guard") for r in curated_results.values())
    lines.append(f"Curated mutants: {curated_killed}/{len(curated_results)} killed by fixtures.")
    if context["fuzz_crashes"]:
        lines.append(f"Reference classifier crashed on {len(context['fuzz_crashes'])} fuzz inputs, "
                     f"e.g. `{short(context['fuzz_crashes'][0])}`.")
    lines.append("")
    gaps = [(d, r) for d, r in {**ast_results, **curated_results}.items() if r["status"] == "GAP"]
    if gaps:
        lines.append("| Surviving mutant | Found by | Witness input | Reference | Mutant |")
        lines.append("|---|---|---|---|---|")
        for description, result in gaps:
            lines.append(f"| {description} | {result['pool']} | `{result['witness']}` | "
                         f"`{result['reference']}` | `{result['mutant']}` |")
        lines.append("")
    accepted = [(d, r) for d, r in ast_results.items() if r["status"] == "accepted"]
    if accepted:
        lines.append("Accepted survivors (reviewed):")
        lines.append("")
        for reason in dict.fromkeys(r["reason"] for _, r in accepted):
            names = [d for d, r in accepted if r["reason"] == reason]
            lines.append(f"- {len(names)} mutant(s), e.g. `{names[0]}`: {reason}")
        lines.append("")
    reviewed = [(d, r) for d, r in ast_results.items() if r["status"] == "equivalent"]
    if reviewed:
        lines.append("Reviewed equivalent mutants:")
        lines.append("")
        for reason in dict.fromkeys(r["reason"] for _, r in reviewed):
            names = [d for d, r in reviewed if r["reason"] == reason]
            lines.append(f"- {len(names)}: {reason} (" + "; ".join(f"`{n}`" for n in names) + ")")
        lines.append("")
    equivalent = [d for d, r in ast_results.items() if r["status"] == "equivalent?"]
    if equivalent:
        lines.append("<details><summary>Unreviewed: no observable difference (triage manually)</summary>")
        lines.append("")
        lines.extend(f"- {d}" for d in equivalent)
        lines.append("")
        lines.append("</details>")
        lines.append("")
    lines.append("<details><summary>Curated mutants and the fixtures that kill them</summary>")
    lines.append("")
    for description, result in curated_results.items():
        by = ", ".join(result.get("by", [])) or result["status"]
        lines.append(f"- {description}: {by}")
    lines.append("")
    lines.append("</details>")
    lines.append("")
    return counts, gaps


def main():
    import domain_mutants

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("requirements", nargs="*", default=list(REGISTRY))
    parser.add_argument("--report", type=Path)
    parser.add_argument("--workers", type=int, default=max(1, mp.cpu_count() - 1))
    args = parser.parse_args()

    lines, total_gaps, total_unreviewed = [], 0, 0
    for requirement in args.requirements:
        started = time.time()
        context = build_context(requirement)
        ast_results = run_ast_mutants(requirement, args.workers)
        curated_results = {
            f"[curated] {name}": evaluate(function, context)
            for name, function in domain_mutants.MUTANTS.get(requirement, {}).items()
        }
        counts, gaps = summarize(requirement, ast_results, curated_results, context, lines)
        total_gaps += len(gaps)
        total_unreviewed += counts["equivalent?"]
        print(f"{requirement}: {dict(counts)} curated={Counter(r['status'] for r in curated_results.values())} "
              f"gaps={len(gaps)} ({time.time() - started:.0f}s)", flush=True)
        for description, result in gaps:
            print(f"   GAP {description}: {result['witness']} ref={result['reference']} "
                  f"mut={result['mutant']}", flush=True)
    if args.report:
        args.report.write_text("\n".join(lines), encoding="utf-8")
    print(f"Total fixture gaps: {total_gaps}; unreviewed equivalent mutants: {total_unreviewed}")
    return 1 if total_gaps or total_unreviewed else 0


if __name__ == "__main__":
    sys.exit(main())
