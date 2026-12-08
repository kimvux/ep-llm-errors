"""Annotation tooling for the EP error study (protocol v0.2).

Subcommands
  init       write a blank annotation file for one run, listing every reference obligation
  validate   check annotation files against the schema and cross-references
  metrics    compute c(r,k), C(k), D(k), Q(k), F(k), F(any), co-occurrence and coverage
  agreement  compare two annotators unit by unit (observed agreement and Cohen's kappa)

The schema is described in README.md in this folder. Reference obligation IDs
are read from the Ground Truth tables (GroundTruth/Pilot/*.md, GroundTruth/Main/*.md);
--registry adds extra requirements, as the self-test does.
"""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
import re
import sys

SCHEMA_VERSION = "0.1"
DATASET = Path(__file__).resolve().parents[1]
GT_DIRS = (DATASET / "GroundTruth" / "Pilot", DATASET / "GroundTruth" / "Main")
TYPES = ("E1", "E2", "E3", "E4", "E5")

COVERAGE = {"full", "partial", "absent"}
PARTITION_ASSESSMENT = {"correct", "incorrect", "out_of_scope", "not_assessable"}
INPUT_ASSESSMENT = {"valid", "invalid", "out_of_scope", "not_assessable"}
EXPECTED_ASSESSMENT = {"correct", "incorrect", "missing", "not_assessable"}
STAGE_STATE = {"complete", "partial", "refused", "empty", "missing"}


# ---------------------------------------------------------------- registry

def stratum_of(requirement):
    if requirement == "P02":
        return "pilot-P02-features"
    if requirement.startswith("P"):
        return "pilot"
    number = int(requirement[1:])
    return "main-simple" if number <= 5 else "main-medium" if number <= 10 else "main-complex"


def load_registry(extra=None):
    """Map requirement ID -> {'obligations': [...], 'stratum': ...} from the GT tables."""
    registry = {}
    for folder in GT_DIRS:
        for path in sorted(folder.glob("[PR][0-9][0-9].md")):
            req = path.stem
            text = path.read_text(encoding="utf-8")
            ids = re.findall(rf"^\| ({req}-(?!T\d)[A-Z]\d*) \|", text, re.M)
            registry[req] = {"obligations": ids, "stratum": stratum_of(req)}
    if extra:
        for req, spec in json.loads(Path(extra).read_text(encoding="utf-8")).items():
            registry[req] = spec
    return registry


# ---------------------------------------------------------------- loading and validation

def load_annotations(paths):
    files = []
    for p in paths:
        p = Path(p)
        files.extend(sorted(p.rglob("*.json")) if p.is_dir() else [p])
    out = []
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("schema_version") == SCHEMA_VERSION:
            out.append((f, data))
    return out


def validate(annotation, registry):
    """Return a list of problems (empty when the annotation is usable)."""
    problems = []
    a = annotation

    def need(cond, msg):
        if not cond:
            problems.append(msg)

    for key in ("run_id", "requirement_id", "phase", "annotator", "eligibility"):
        need(key in a, f"missing field {key}")
    if problems:
        return problems
    req = a["requirement_id"]
    need(req in registry, f"unknown requirement {req}")
    need(a["phase"] in ("pilot", "main", "selftest"), "phase must be pilot, main or selftest")
    elig = a["eligibility"]
    need(isinstance(elig.get("eligible"), bool), "eligibility.eligible must be true/false")
    for stage in ("stage1", "stage2"):
        need(elig.get(stage) in STAGE_STATE, f"eligibility.{stage} must be one of {sorted(STAGE_STATE)}")
    if elig.get("eligible") is False:
        need(bool(elig.get("reason")), "an ineligible run needs eligibility.reason")
        return problems
    if req not in registry:
        return problems

    obligations = registry[req]["obligations"]
    partitions = a.get("generated_partitions", [])
    tests = a.get("tests", [])
    part_ids = [p.get("id") for p in partitions]
    test_ids = [t.get("id") for t in tests]
    need(len(set(part_ids)) == len(part_ids), "duplicate generated partition IDs")
    need(len(set(test_ids)) == len(test_ids), "duplicate test IDs")
    parts = {p["id"]: p for p in partitions if "id" in p}

    for p in partitions:
        pid = p.get("id")
        need(p.get("assessment") in PARTITION_ASSESSMENT, f"partition {pid}: bad assessment")
        dup = p.get("duplicate_of")
        if dup is not None:
            need(dup in parts and parts[dup].get("duplicate_of") is None,
                 f"partition {pid}: duplicate_of must name a canonical partition")
        if p.get("assessment") in ("incorrect", "out_of_scope", "not_assessable"):
            need(bool(p.get("rationale")), f"partition {pid}: rationale required for {p.get('assessment')}")

    coverage = a.get("reference_coverage", [])
    listed = [c.get("obligation") for c in coverage]
    need(sorted(listed) == sorted(obligations),
         f"reference_coverage must list each obligation once: expected {obligations}, got {listed}")
    for c in coverage:
        oid = c.get("obligation")
        need(c.get("coverage") in COVERAGE, f"{oid}: coverage must be full, partial or absent")
        covered_by = c.get("covered_by", [])
        for pid in covered_by:
            need(pid in parts, f"{oid}: covered_by names unknown partition {pid}")
            need(parts.get(pid, {}).get("assessment") == "correct",
                 f"{oid}: covered_by may only name correct partitions ({pid})")
        if c.get("coverage") in ("full", "partial"):
            need(bool(covered_by), f"{oid}: full or partial coverage needs covered_by")
        if c.get("coverage") in ("partial", "absent"):
            need(bool(c.get("gap")), f"{oid}: describe the uncovered region in gap")

    tests_by_id = {t["id"]: t for t in tests if "id" in t}
    for t in tests:
        tid = t.get("id")
        need(t.get("input_assessment") in INPUT_ASSESSMENT, f"test {tid}: bad input_assessment")
        need(t.get("expected_assessment") in EXPECTED_ASSESSMENT, f"test {tid}: bad expected_assessment")
        link = t.get("linked_partition")
        need(link is None or link in parts, f"test {tid}: linked_partition {link} not found")
        dup = t.get("duplicate_of")
        if dup is not None:
            need(dup in tests_by_id and tests_by_id[dup].get("duplicate_of") is None,
                 f"test {tid}: duplicate_of must name a canonical test")
            need(tests_by_id.get(dup, {}).get("linked_partition") == link,
                 f"test {tid}: duplicates must share the claimed link")
        if t.get("input_assessment") == "out_of_scope":
            need(t.get("expected_assessment") == "not_assessable",
                 f"test {tid}: an out-of-scope input makes E5 not assessable")
        for oid in t.get("covers_obligations", []):
            need(oid in obligations, f"test {tid}: unknown obligation {oid}")
        if t.get("input_assessment") == "invalid" or t.get("expected_assessment") == "incorrect":
            need(bool(t.get("rationale")), f"test {tid}: rationale required for an error label")
    return problems


# ---------------------------------------------------------------- per-run derivation

def canonical(items):
    return [i for i in items if i.get("duplicate_of") is None]


def derive(annotation, registry):
    """Units and labels for one eligible run: {type: {unit_id: 0/1}} plus extras."""
    parts = annotation.get("generated_partitions", [])
    tests = annotation.get("tests", [])
    canon_parts = canonical(parts)
    canon_tests = canonical(tests)
    root = {p["id"]: (p["duplicate_of"] or p["id"]) for p in parts}

    units = {k: {} for k in TYPES}
    for c in annotation["reference_coverage"]:
        units["E1"][c["obligation"]] = int(c["coverage"] != "full")
    for p in canon_parts:
        if p["assessment"] in ("correct", "incorrect"):
            units["E2"][p["id"]] = int(p["assessment"] == "incorrect")
    linked = {root[t["linked_partition"]] for t in tests if t.get("linked_partition")}
    for p in canon_parts:
        if p["assessment"] == "correct":
            units["E3"][p["id"]] = int(p["id"] not in linked)
    for t in canon_tests:
        if t["input_assessment"] in ("valid", "invalid"):
            units["E4"][t["id"]] = int(t["input_assessment"] == "invalid")
        if t["expected_assessment"] in ("correct", "incorrect"):
            units["E5"][t["id"]] = int(t["expected_assessment"] == "incorrect")

    correct_parts = {p["id"] for p in canon_parts if p["assessment"] == "correct"}
    good_tests = [t for t in canon_tests
                  if t["input_assessment"] == "valid" and t["expected_assessment"] == "correct"]
    linked_good = set()
    incidental = set()
    for t in good_tests:
        link = t.get("linked_partition")
        target = linked_good if link and root[link] in correct_parts else incidental
        target.update(t.get("covers_obligations", []))
    coverage = Counter(c["coverage"] for c in annotation["reference_coverage"])
    extras = {
        "obligations": len(annotation["reference_coverage"]),
        "full": coverage["full"], "partial": coverage["partial"], "absent": coverage["absent"],
        "correct_test_coverage": len(linked_good),
        "incidental_only": len(incidental - linked_good),
        "out_of_scope_units": sum(p["assessment"] == "out_of_scope" for p in canon_parts)
        + sum(t["input_assessment"] == "out_of_scope" for t in canon_tests),
        "not_assessable_units": sum(p["assessment"] == "not_assessable" for p in canon_parts)
        + sum(t["input_assessment"] == "not_assessable" for t in canon_tests),
        "missing_expected": sum(t["expected_assessment"] == "missing" for t in canon_tests),
        "e5_not_assessable": sum(t["expected_assessment"] == "not_assessable" for t in canon_tests),
    }
    return units, extras


# ---------------------------------------------------------------- aggregation

def summarize(runs):
    """runs: list of (requirement, units, extras). Returns a metrics dict for the group."""
    n = len(runs)
    result = {"N": n, "types": {}, "requirements": sorted({r for r, _, _ in runs})}
    flags = []
    for _, units, _ in runs:
        flags.append({k: int(any(units[k].values())) for k in TYPES})
    for k in TYPES:
        c = sum(sum(u[k].values()) for _, u, _ in runs)
        d = sum(len(u[k]) for _, u, _ in runs)
        affected = sum(f[k] for f in flags)
        result["types"][k] = {
            "C": c, "D": d, "Q": (100 * c / d) if d else None,
            "affected_runs": affected, "F": (100 * affected / n) if n else None,
            "runs_with_opportunity": sum(bool(u[k]) for _, u, _ in runs),
        }
    any_runs = sum(any(f.values()) for f in flags)
    result["F_any"] = (100 * any_runs / n) if n else None
    result["affected_any"] = any_runs
    result["cooccurrence"] = {
        f"{a}+{b}": sum(f[a] and f[b] for f in flags)
        for i, a in enumerate(TYPES) for b in TYPES[i + 1:]
    }
    totals = Counter()
    for _, _, e in runs:
        totals.update(e)
    result["coverage"] = dict(totals)
    return result


def bootstrap(runs, reps, seed):
    """Cluster bootstrap over requirements: 95% percentile intervals for Q(k), F(k), F(any)."""
    by_req = defaultdict(list)
    for run in runs:
        by_req[run[0]].append(run)
    reqs = sorted(by_req)
    if len(reqs) < 2 or reps <= 0:
        return None
    rng = random.Random(seed)
    samples = defaultdict(list)
    for _ in range(reps):
        drawn = [run for req in (rng.choice(reqs) for _ in reqs) for run in by_req[req]]
        s = summarize(drawn)
        for k in TYPES:
            for m in ("Q", "F"):
                if s["types"][k][m] is not None:
                    samples[f"{m}({k})"].append(s["types"][k][m])
        samples["F(any)"].append(s["F_any"])

    def interval(values):
        values = sorted(values)
        return [values[int(0.025 * (len(values) - 1))], values[int(0.975 * (len(values) - 1))]]
    return {name: interval(v) for name, v in samples.items() if v}


def group_runs(derived):
    groups = defaultdict(list)
    for meta, units, extras in derived:
        stratum = meta["stratum"]
        groups[stratum].append((meta["requirement_id"], units, extras))
        if stratum.startswith("main-"):
            groups["main-all"].append((meta["requirement_id"], units, extras))
    return groups


def fmt(x):
    return "N/A" if x is None else f"{x:.1f}"


def report_markdown(groups, excluded, bootstrap_results):
    lines = ["# EP error metrics", ""]
    if excluded:
        lines += ["## Excluded runs", "", "| Run | Requirement | Reason |", "|---|---|---|"]
        lines += [f"| {r} | {q} | {why} |" for r, q, why in excluded] + [""]
    order = ["pilot", "pilot-P02-features", "main-simple", "main-medium", "main-complex", "main-all", "selftest"]
    for name in sorted(groups, key=lambda g: order.index(g) if g in order else 99):
        s = summarize(groups[name])
        lines += [f"## {name} (N = {s['N']} eligible runs; requirements {', '.join(s['requirements'])})", ""]
        if name == "pilot-P02-features":
            lines += ["E1 units are P02's 17 overlapping feature obligations; do not pool with strict EP groups.", ""]
        lines += ["| Type | C(k) | D(k) | Q(k) % | Runs affected | F(k) % | Runs with opportunity |",
                  "|---|---:|---:|---:|---:|---:|---:|"]
        for k in TYPES:
            t = s["types"][k]
            lines.append(f"| {k} | {t['C']} | {t['D']} | {fmt(t['Q'])} | {t['affected_runs']} | "
                         f"{fmt(t['F'])} | {t['runs_with_opportunity']} |")
        lines += ["", f"F(any) = {fmt(s['F_any'])}% ({s['affected_any']} of {s['N']} runs).", ""]
        ci = bootstrap_results.get(name)
        if ci:
            lines.append("Cluster-bootstrap 95% intervals (resampling requirements): "
                         + "; ".join(f"{k} [{fmt(v[0])}, {fmt(v[1])}]" for k, v in sorted(ci.items())))
            lines.append("")
        lines += ["Co-occurrence (runs with both labels, N as above): "
                  + ", ".join(f"{p} {v}" for p, v in s["cooccurrence"].items()), ""]
        cov = s["coverage"]
        if cov.get("obligations"):
            lines += [f"Reference identification coverage: {cov.get('full', 0)}/{cov['obligations']} full, "
                      f"{cov.get('partial', 0)} partial, {cov.get('absent', 0)} absent. "
                      f"Correct-test coverage: {cov.get('correct_test_coverage', 0)}/{cov['obligations']}; "
                      f"incidental-only correct examples: {cov.get('incidental_only', 0)}.",
                      f"Out-of-scope units {cov.get('out_of_scope_units', 0)}, not-assessable units "
                      f"{cov.get('not_assessable_units', 0)}, missing expected results "
                      f"{cov.get('missing_expected', 0)}, E5 not assessable {cov.get('e5_not_assessable', 0)}.", ""]
    return "\n".join(lines)


# ---------------------------------------------------------------- agreement

def kappa(pairs):
    n = len(pairs)
    if not n:
        return None, None
    agree = sum(a == b for a, b in pairs) / n
    pa = sum(a for a, _ in pairs) / n
    pb = sum(b for _, b in pairs) / n
    expected = pa * pb + (1 - pa) * (1 - pb)
    k = None if expected == 1 else (agree - expected) / (1 - expected)
    return agree, k


def agreement(dir_a, dir_b, registry):
    def index(path):
        out = {}
        for f, a in load_annotations([path]):
            if not validate(a, registry) and a["eligibility"]["eligible"]:
                out[a["run_id"]] = derive(a, registry)[0]
        return out
    a_runs, b_runs = index(dir_a), index(dir_b)
    shared = sorted(set(a_runs) & set(b_runs))
    lines = ["# Inter-annotator agreement", "",
             f"Runs annotated by both: {len(shared)} (only A: {len(set(a_runs) - set(b_runs))}, "
             f"only B: {len(set(b_runs) - set(a_runs))}).", "",
             "| Type | Units judged by both | Unit eligible for one only | Observed agreement | Cohen's κ |",
             "|---|---:|---:|---:|---:|"]
    for k in TYPES:
        pairs, one_sided = [], 0
        for run in shared:
            ua, ub = a_runs[run][k], b_runs[run][k]
            for unit in set(ua) | set(ub):
                if unit in ua and unit in ub:
                    pairs.append((ua[unit], ub[unit]))
                else:
                    one_sided += 1
        agree, k_value = kappa(pairs)
        lines.append(f"| {k} | {len(pairs)} | {one_sided} | "
                     f"{'N/A' if agree is None else f'{agree:.3f}'} | {'N/A' if k_value is None else f'{k_value:.3f}'} |")
    lines += ["", "Units eligible for one annotator only usually reflect different judgments of partition "
              "correctness (E3) or input scope (E4/E5); reconcile them before adjudication."]
    return "\n".join(lines)


# ---------------------------------------------------------------- commands

def cmd_init(args, registry):
    if args.requirement not in registry:
        sys.exit(f"unknown requirement {args.requirement}")
    template = {
        "schema_version": SCHEMA_VERSION,
        "run_id": args.run,
        "requirement_id": args.requirement,
        "phase": args.phase,
        "annotator": args.annotator,
        "source_file": args.source or "",
        "eligibility": {"eligible": True, "reason": None, "stage1": "complete", "stage2": "complete"},
        "reference_coverage": [
            {"obligation": o, "coverage": "", "covered_by": [], "gap": "", "evidence": ""}
            for o in registry[args.requirement]["obligations"]
        ],
        "generated_partitions": [],
        "tests": [],
        "notes": "",
    }
    out = Path(args.out)
    if out.exists() and not args.force:
        sys.exit(f"{out} exists; use --force to overwrite")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(template, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out}")


def cmd_validate(args, registry):
    bad = 0
    annotations = load_annotations(args.paths)
    for f, a in annotations:
        problems = validate(a, registry)
        if problems:
            bad += 1
            print(f"INVALID {f}")
            for p in problems:
                print(f"   - {p}")
    print(f"{len(annotations) - bad}/{len(annotations)} annotation files valid")
    return 1 if bad else 0


def cmd_metrics(args, registry):
    derived, excluded, bad = [], [], 0
    for f, a in load_annotations(args.paths):
        problems = validate(a, registry)
        if problems:
            bad += 1
            print(f"skipping invalid {f}: {problems[0]}", file=sys.stderr)
            continue
        if not a["eligibility"]["eligible"]:
            excluded.append((a["run_id"], a["requirement_id"], a["eligibility"]["reason"]))
            continue
        units, extras = derive(a, registry)
        meta = {"requirement_id": a["requirement_id"],
                "stratum": "selftest" if a["phase"] == "selftest" else registry[a["requirement_id"]]["stratum"]}
        derived.append((meta, units, extras))
    groups = group_runs(derived)
    ci = {name: bootstrap(runs, args.bootstrap, args.seed) for name, runs in groups.items()}
    ci = {k: v for k, v in ci.items() if v}
    text = report_markdown(groups, excluded, ci)
    payload = {name: summarize(runs) for name, runs in groups.items()}
    payload["excluded"] = excluded
    payload["bootstrap"] = ci
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    if args.json:
        Path(args.json).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(text)
    return 1 if bad else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--registry", help="extra requirement definitions (JSON)")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("init")
    p.add_argument("--run", required=True)
    p.add_argument("--requirement", required=True)
    p.add_argument("--phase", required=True, choices=("pilot", "main", "selftest"))
    p.add_argument("--annotator", required=True)
    p.add_argument("--source")
    p.add_argument("--out", required=True)
    p.add_argument("--force", action="store_true")
    p = sub.add_parser("validate")
    p.add_argument("paths", nargs="+")
    p = sub.add_parser("metrics")
    p.add_argument("paths", nargs="+")
    p.add_argument("--out")
    p.add_argument("--json")
    p.add_argument("--bootstrap", type=int, default=0, help="cluster-bootstrap replicates (0 = off)")
    p.add_argument("--seed", type=int, default=20261127)
    p = sub.add_parser("agreement")
    p.add_argument("annotator_a")
    p.add_argument("annotator_b")
    args = parser.parse_args()
    registry = load_registry(args.registry)
    if args.command == "init":
        return cmd_init(args, registry)
    if args.command == "validate":
        return cmd_validate(args, registry)
    if args.command == "metrics":
        return cmd_metrics(args, registry)
    print(agreement(args.annotator_a, args.annotator_b, registry))
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
