"""Check the Complex Draft references against their fixtures and separate oracles."""

from collections import Counter
from copy import deepcopy
import platform
import re

from oracles_R11 import r11, r11_oracle, r11_probes
from oracles_R12_R13 import r12, r12_oracle, r12_probes, r13, r13_oracle, r13_probes
from oracles_R14_R15 import r14, r14_oracle, r14_probes, r15, r15_oracle, r15_probes
from verify_R06_R10 import MAIN, check, read_json, verify_document


REQUIREMENTS = {
    "R11": ("ABCDEFGHIJKLMNO", r11, r11_oracle, r11_probes),
    "R12": ("ABCDE", r12, r12_oracle, r12_probes),
    "R13": ("ABCDEF", r13, r13_oracle, r13_probes),
    "R14": ("ABCDEFGHIJ", r14, r14_oracle, r14_probes),
    "R15": ("ABCDEFGHIJ", r15, r15_oracle, r15_probes),
}


def same_json(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(same_json(left[key], right[key]) for key in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(same_json(a, b) for a, b in zip(left, right))
    return left == right


def check_json(actual, expected, context):
    if not same_json(actual, expected):
        raise AssertionError(f"{context}: values or JSON types differ")


def verify_requirement(requirement, group, status):
    letters, classify, oracle, probes = REQUIREMENTS[requirement]
    parts = set(letters)
    verify_document(requirement, parts, group, status)
    seen_cases = set()
    fixture_parts = Counter()
    scope_guards = 0

    for case in group:
        case_id = case["id"]
        check(bool(re.fullmatch(rf"{requirement}-T[0-9]{{2,}}", case_id)), True, case_id)
        check(case_id in seen_cases, False, f"{case_id} duplicate ID")
        seen_cases.add(case_id)

        value, expected = case["input"], case["expected"]
        original = deepcopy(value)
        part, actual = classify(value)
        check_json(value, original, f"{case_id} classifier input")
        part_id = f"{requirement}-{part}" if part is not None else None
        check(part_id, case["partition"], f"{case_id} partition")
        check_json(actual, expected, f"{case_id} expected result")
        if part is None:
            scope_guards += 1
        else:
            check_json(oracle(value), expected, f"{case_id} separate oracle result")
            check_json(value, original, f"{case_id} oracle input")
            fixture_parts[part] += 1
    check(set(fixture_parts), parts, f"{requirement} fixture coverage")

    probe_parts = Counter()
    for index, value in enumerate(probes(), 1):
        context = f"{requirement} probe {index}"
        original = deepcopy(value)
        part, actual = classify(value)
        check_json(value, original, f"{context} classifier input")
        check(part in parts, True, f"{context} partition")
        check_json(actual, oracle(value), f"{context} separate oracle result")
        check_json(value, original, f"{context} oracle input")
        probe_parts[part] += 1
    check(set(probe_parts), parts, f"{requirement} probe coverage")
    return len(parts), sum(fixture_parts.values()), scope_guards, sum(probe_parts.values())


def main():
    dataset = read_json((MAIN / "cases_R11_R15.json").read_text(encoding="utf-8"))
    check(dataset["version"], "0.2", "Fixture version")
    check(dataset["contract_version"], "0.2", "Contract version")
    groups = dataset["requirements"]
    check(set(groups), set(REQUIREMENTS), "Fixture requirement IDs")

    status = dataset["status"]
    results = {
        requirement: verify_requirement(requirement, groups[requirement], status)
        for requirement in REQUIREMENTS
    }
    print(f"PASS | {platform.python_implementation()} {platform.python_version()}")
    total = 0
    for requirement, (partitions, fixtures, scope_guards, probes) in results.items():
        total += fixtures + probes
        print(
            f"{requirement}: {partitions} obligations, {fixtures} in-domain fixtures, "
            f"{scope_guards} scope guards, {probes} generated probes"
        )
    print(f"Total oracle comparisons: {total}")
    print(f"Ground Truth status: {status}")


if __name__ == "__main__":
    main()
