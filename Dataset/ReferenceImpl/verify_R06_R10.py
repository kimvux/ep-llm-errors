"""Verify draft Medium fixtures and compare with independent computations."""

from collections import Counter
from decimal import Decimal
import json
from pathlib import Path
import platform
import re

from oracles_R06_R07 import r06, r06_oracle, r06_probes, r07, r07_oracle, r07_probes
from oracles_R08_R09 import r08, r08_oracle, r08_probes, r09, r09_oracle, r09_probes
from oracles_R10 import r10, r10_fixed_probes, r10_oracle, r10_probes


MAIN = Path(__file__).resolve().parents[1] / "GroundTruth" / "Main"
REQUIREMENTS = {
    "R06": ("ABCDEFGH", r06, r06_oracle, r06_probes),
    "R07": ("ABCDEFG", r07, r07_oracle, r07_probes),
    "R08": ("ABCDE", r08, r08_oracle, r08_probes),
    "R09": ("ABCDEF", r09, r09_oracle, r09_probes),
    "R10": ("ABCDEFGHI", r10, r10_oracle, r10_probes),
}
CASE_ROW = re.compile(r"^\| (R\d+-T\d+) \| ([^|]+) \| `([^`]+)` \| `([^`]+)` \|$", re.M)


def reject_non_json(token):
    raise ValueError(f"Non-JSON numeric constant: {token}")


def read_json(text):
    return json.loads(text, parse_float=Decimal, parse_constant=reject_non_json)


def check(actual, expected, context):
    if actual != expected:
        raise AssertionError(f"{context}\n  expected {expected!r}\n  actual   {actual!r}")


def check_outcome(actual, expected, context):
    check(actual, expected, context)
    if "value" in expected:
        check(type(actual["value"]), type(expected["value"]), context + " result type")


def verify_document(requirement, parts, group, status):
    content = (MAIN / f"{requirement}.md").read_text(encoding="utf-8")
    check(f"**Status: {status}**" in content, True, requirement + " documented status")
    reference_ids = set(re.findall(r"^\| (R\d+-[A-Z]) \|", content, re.M))
    check(reference_ids, {f"{requirement}-{p}" for p in parts}, requirement + " reference table")

    doc_rows = CASE_ROW.findall(content)
    check(len(doc_rows), len(group), requirement + " documented fixture count")
    for (case_id, part, raw_input, raw_expected), case in zip(doc_rows, group, strict=True):
        check(case_id, case["id"], requirement + " documented fixture ID")
        check(part, case["partition"] or "Out of scope", case_id + " documented partition")
        # Comparing the decoded representations also distinguishes true from 1.
        check(repr(read_json(raw_input)), repr(case["input"]), case_id + " documented input")
        check(repr(read_json(raw_expected)), repr(case["expected"]), case_id + " documented result")


def verify_requirement(requirement, group, status):
    letters, candidate, oracle, probes = REQUIREMENTS[requirement]
    parts = set(letters)
    verify_document(requirement, parts, group, status)
    fixture_parts = Counter()
    scope_guards = 0
    case_ids = set()
    for case in group:
        case_id = case["id"]
        check(case_id.startswith(requirement + "-T"), True, case_id + " prefix")
        check(case_id in case_ids, False, case_id + " duplicate ID")
        case_ids.add(case_id)
        value, expected = case["input"], case["expected"]
        part, actual = candidate(value)
        check(f"{requirement}-{part}" if part else None, case["partition"], case_id + " partition")
        check_outcome(actual, expected, case_id)
        if part is None:
            scope_guards += 1
        else:
            check_outcome(oracle(value), expected, case_id + " separate oracle")
            fixture_parts[part] += 1
    check(set(fixture_parts), parts, requirement + " representative coverage")

    probe_parts = Counter()
    for number, value in enumerate(probes(), 1):
        context = f"{requirement} probe {number}"
        part, actual = candidate(value)
        check(part in parts, True, context + " partition")
        check_outcome(actual, oracle(value), context)
        probe_parts[part] += 1
    check(set(probe_parts), parts, requirement + " probe coverage")

    fixed = 0
    if requirement == "R10":
        for fixed, (value, expected) in enumerate(r10_fixed_probes(), 1):
            context = f"{requirement} fixed probe {fixed}"
            part, actual = candidate(value)
            check(part in parts, True, context + " partition")
            check_outcome(actual, expected, context)
            check_outcome(oracle(value), expected, context + " separate oracle")

    return len(parts), sum(fixture_parts.values()), scope_guards, sum(probe_parts.values()), fixed


def main():
    dataset = read_json((MAIN / "cases_R06_R10.json").read_text(encoding="utf-8"))
    check(dataset["version"], "0.2", "Fixture version")
    check(dataset["contract_version"], "0.2", "Contract version")
    cases = dataset["requirements"]
    check(set(cases), set(REQUIREMENTS), "Fixture requirement IDs")

    status = dataset["status"]
    results = {
        requirement: verify_requirement(requirement, cases[requirement], status)
        for requirement in REQUIREMENTS
    }
    print(f"PASS | {platform.python_implementation()} {platform.python_version()}")
    comparisons = 0
    for requirement, (parts, fixtures, guards, probes, fixed) in results.items():
        comparisons += fixtures + probes + fixed
        print(
            f"{requirement}: {parts} obligations, {fixtures} in-domain fixtures, "
            f"{guards} scope guards, {probes} generated probes, {fixed} fixed probes"
        )
    print(f"Total oracle comparisons: {comparisons}")
    print(f"Ground Truth status: {status}")


if __name__ == "__main__":
    main()
