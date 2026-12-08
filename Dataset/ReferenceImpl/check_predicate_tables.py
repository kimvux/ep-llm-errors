"""Check the Markdown partition tables, re-encoded in predicate_tables.py.

For every in-domain input from the fixtures, the verifier probes and
deterministic fuzz inputs (qa_common.fuzz_inputs):

1. exactly one table row holds          (disjoint and exhaustive),
2. that row's behavior equals the separate oracle,
3. that row's ID equals the reference classifier's ID (table order = code order),
4. each standalone failure condition implies rejection (RAW_FAILURES),
and finally that every row is reached and the encoded IDs match the .md table.

Usage: python check_predicate_tables.py [R01 R07 ...] [--report PATH]
"""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re
import sys

import qa_common
from qa_common import MAIN, REGISTRY, fixtures, same_outcome, short
from predicate_tables import RAW_FAILURES, TABLES

REJECT = ({"value": "Invalid"}, {"value": "DoNotSend"})
MAX_WITNESSES = 3


def md_ids(requirement):
    text = (MAIN / f"{requirement}.md").read_text(encoding="utf-8")
    return sorted(re.findall(rf"^\| {requirement}-([A-Z]) \|", text, re.M))


def check(requirement):
    table = TABLES[requirement]
    raw = RAW_FAILURES.get(requirement, {})
    classifier = REGISTRY[requirement]["classifier"]
    oracle = REGISTRY[requirement]["oracle"]
    problems = defaultdict(list)

    def note(kind, value, detail):
        if len(problems[kind]) < MAX_WITNESSES:
            problems[kind].append(f"`{short(value)}` {detail}")
        else:
            problems[kind].append(None)

    if md_ids(requirement) != sorted(table):
        note("table IDs differ from .md", None, f"md={md_ids(requirement)} encoded={sorted(table)}")

    pools = {
        "fixtures": [c["input"] for c in fixtures(requirement) if c["partition"] is not None],
        "probes": list(REGISTRY[requirement]["probes"]()),
    }
    fuzz, crashes = qa_common.fuzz_inputs(requirement)
    pools["fuzz"] = fuzz
    for value in crashes:
        note("reference classifier crashed", value, "")

    hits, counts = Counter(), Counter()
    for pool, values in pools.items():
        for value in values:
            part, _ = classifier(value)
            if part is None:
                continue
            counts[pool] += 1
            try:
                holding = [letter for letter, (pred, _) in table.items() if pred(value)]
            except Exception as error:  # noqa: BLE001
                note("row predicate raised", value, f"{type(error).__name__}: {error}")
                continue
            if len(holding) != 1:
                note("not exactly one row", value, f"rows={holding}")
                continue
            letter = holding[0]
            hits[letter] += 1
            expected = oracle(value)
            actual = table[letter][1](value)
            if not same_outcome(actual, expected):
                note("row behavior differs from oracle", value,
                     f"row {letter} -> {short(actual)}, oracle -> {short(expected)}")
            if part != letter:
                note("row ID differs from classifier", value, f"table {letter}, classifier {part}")
            for failure, condition in raw.items():
                if condition(value) and expected not in REJECT:
                    note(f"standalone failure {failure} does not imply rejection", value,
                         f"oracle -> {short(expected)}")
    for letter in table:
        if not hits[letter]:
            note("row never reached", None, f"row {letter}")
    return problems, hits, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("requirements", nargs="*", default=list(TABLES))
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    lines, failures = [], 0
    for requirement in args.requirements:
        problems, hits, counts = check(requirement)
        status = "PASS" if not problems else "FAIL"
        failures += bool(problems)
        total = sum(counts.values())
        summary = (f"{requirement}: {status} | {total} in-domain inputs "
                   f"({counts['fixtures']} fixtures, {counts['probes']} probes, {counts['fuzz']} fuzz) | "
                   f"rows {len(TABLES[requirement])}, raw failure conditions {len(RAW_FAILURES.get(requirement, {}))} | "
                   f"min row hits {min(hits.values()) if hits else 0}")
        print(summary, flush=True)
        lines.append(f"- {summary}")
        for kind, witnesses in problems.items():
            shown = [w for w in witnesses if w]
            extra = len(witnesses) - len(shown)
            print(f"   {kind}: {len(witnesses)} input(s)")
            lines.append(f"  - {kind}: {len(witnesses)} input(s)")
            for witness in shown:
                print(f"      {witness}")
                lines.append(f"    - {witness}")
            if extra:
                lines.append(f"    - ... {extra} more")
    if args.report:
        args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("ALL PASS" if not failures else f"{failures} requirement(s) with problems")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
