"""Verify the Draft pilot references P01-P03 against their fixtures and separate oracles."""

from collections import Counter
import json
import math
from pathlib import Path
import platform
import re

import oracles_pilot as o

PILOT = Path(__file__).resolve().parents[1] / "GroundTruth" / "Pilot"
CASE_ROW = re.compile(r"^\| (P\d+-T\d+) \| ([^|]+) \| `([^`]+)` \| `([^`]+)` \|$", re.M)
REQUIREMENTS = {
    "P01": ("ABC", o.p01, o.p01_oracle, o.p01_probes),
    "P02": (tuple(f"B{i}" for i in range(1, 18)), o.p02, o.p02_oracle, o.p02_probes),
    "P03": (tuple(f"C{i:02d}" for i in range(1, 17)), o.p03, o.p03_oracle, o.p03_probes),
}


def check(actual, expected, context):
    if actual != expected:
        raise AssertionError(f"{context}\n  expected {expected!r}\n  actual   {actual!r}")


def same(a, b):
    """Outcome equality that keeps 1 and True apart."""
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def ids(part, req):
    if part is None:
        return None
    if isinstance(part, frozenset):
        return sorted((f"{req}-{p}" for p in part), key=lambda x: int(x.split("-B")[1]))
    return f"{req}-{part}"


def verify_document(req, letters, group):
    text = (PILOT / f"{req}.md").read_text(encoding="utf-8")
    check("**Status: Draft**" in text, True, f"{req} status")
    table_ids = re.findall(rf"^\| ({req}-(?!T\d)[A-Z]\d*) \|", text, re.M)
    check(table_ids, [f"{req}-{x}" for x in letters], f"{req} reference table")
    rows = CASE_ROW.findall(text)
    check(len(rows), len(group), f"{req} documented fixture count")
    for (cid, label, raw_in, raw_exp), case in zip(rows, group, strict=True):
        check(cid, case["id"], f"{req} fixture order")
        recorded = case.get("features", case.get("partition"))
        check(label, ", ".join(recorded) if isinstance(recorded, list) else (recorded or "Out of scope"), cid)
        check(repr(json.loads(raw_in)), repr(case["input"]), f"{cid} documented input")
        check(json.loads(raw_exp), case["expected"], f"{cid} documented result")


def verify(req, group):
    letters, classifier, oracle, probes = REQUIREMENTS[req]
    verify_document(req, letters, group)
    represented, guards = Counter(), 0
    for case in group:
        part, outcome = classifier(case["input"])
        recorded = case.get("features", case.get("partition"))
        check(ids(part, req), recorded, f"{case['id']} reference IDs")
        check(same(outcome, case["expected"]), True, f"{case['id']} expected outcome")
        if part is None:
            guards += 1
            continue
        check(same(oracle(case["input"]), case["expected"]), True, f"{case['id']} separate oracle")
        represented.update(part if isinstance(part, frozenset) else [part])
    check(sorted(represented), sorted(letters), f"{req} every obligation has a fixture")

    reached, compared = Counter(), 0
    for value in probes():
        part, outcome = classifier(value)
        context = f"{req} probe {value!r}"
        check(part is not None, True, context + " in domain")
        if isinstance(value, float) and math.isnan(value):
            check(outcome, {"exception": "TypeError"}, context)
        check(same(outcome, oracle(value)), True, context + " oracle")
        if isinstance(part, frozenset):
            check(bool(part), True, context + " has at least one feature")
            check(bool(part & {f"B{i}" for i in range(12, 18)}), outcome == o.INVALID, context + " defects iff Invalid")
        reached.update(part if isinstance(part, frozenset) else [part])
        compared += 1
    check(sorted(reached), sorted(letters), f"{req} every obligation reached by probes")
    in_domain = len(group) - guards
    return len(letters), in_domain, guards, compared


def main():
    data = json.loads((PILOT / "cases_P01_P03.json").read_text(encoding="utf-8"))
    check(data["version"], "0.2", "fixture version")
    check(set(data["requirements"]), set(REQUIREMENTS), "requirement IDs")
    print(f"PASS | {platform.python_implementation()} {platform.python_version()}")
    for req, group in data["requirements"].items():
        obligations, fixtures, guards, probes = verify(req, group)
        kind = "feature obligations" if req == "P02" else "obligations"
        print(f"{req}: {obligations} {kind}, {fixtures} in-domain fixtures, {guards} scope guards, "
              f"{probes} probes compared with the oracle")
    print(f"Ground Truth status: {data['status']}")


if __name__ == "__main__":
    main()
