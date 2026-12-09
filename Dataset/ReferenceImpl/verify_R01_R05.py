"""Verify the draft fixtures and compare candidate behavior with separate oracles."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import platform
import subprocess

import oracles


HERE = Path(__file__).resolve().parent
CASES = HERE.parent / "GroundTruth" / "Main" / "cases_R01_R05.json"
PREDICATES = {
    "R01": (oracles.r01, "ABCD"),
    "R02": (oracles.r02, "ABCD"),
    "R03": (oracles.r03, "ABC"),
    "R04": (oracles.r04, "ABCD"),
    "R05": (oracles.r05, "ABCDEF"),
}
PYTHON_ORACLES = {
    "R03": oracles.median_api,
    "R04": oracles.semver_core_grammar,
    "R05": oracles.json_number_decoder,
}


def check(actual, expected, context):
    if actual != expected:
        raise AssertionError(f"{context}\n  expected {expected!r}\n  actual   {actual!r}")


def check_outcome(requirement, actual, expected, context):
    check(actual, expected, context)
    if requirement != "R03" and "value" in expected:
        check(type(actual["value"]), type(expected["value"]), context + " output type")


def verify_fixtures(cases):
    check(set(cases), set(PREDICATES), "Fixture requirement IDs")
    seen_ids = set()
    for requirement, group in cases.items():
        predicate, partitions = PREDICATES[requirement]
        represented = set()
        for case in group:
            case_id = case["id"]
            check(case_id.startswith(f"{requirement}-T"), True, case_id)
            check(case_id in seen_ids, False, f"Duplicate fixture {case_id}")
            seen_ids.add(case_id)
            part, expected = predicate(case["input"])
            part_id = f"{requirement}-{part}" if part is not None else None
            check(part_id, case["partition"], f"{case_id} partition")
            check_outcome(requirement, expected, case["expected"], case_id)
            if part is not None:
                represented.add(part)
        check(represented, set(partitions), f"{requirement} representative coverage")


def words(alphabet, max_length):
    for length in range(max_length + 1):
        for chars in product(alphabet, repeat=length):
            yield "".join(chars)


def bounded_inputs():
    clamp_values = [
        oracles.INT32_MIN, oracles.INT32_MIN + 1, -2, -1, 0, 1, 2,
        oracles.INT32_MAX - 1, oracles.INT32_MAX,
    ]
    return {
        "R01": [None, *words(oracles.R01_ALPHABET, 2)],
        "R02": (list(triple) for triple in product(clamp_values, repeat=3)),
        "R03": (
            list(values)
            for length in range(6)
            for values in product([-1_000_000, -1, 0, 1, 1_000_000], repeat=length)
        ),
        "R04": words(".01x", 5),
        "R05": words("01.eE+- a\n", 4),
    }


def grammar_probes():
    core = "1.2.3"
    for position, char in product(range(len(core)), map(chr, range(128))):
        yield "R04", core[:position] + char + core[position + 1:], None
    yield "R04", "9" * 5000 + ".0.1", "Valid"
    yield "R04", "0" * 5000 + ".0.1", "Invalid"

    for sign, integer, fraction, exponent in product(
        ("", "-"),
        ("0", "1", "987"),
        ("", ".0", ".001"),
        ("", "e0", "E0", "e+01", "E-02", "e-0", "E+0"),
    ):
        yield "R05", sign + integer + fraction + exponent, "Valid"
    yield "R05", "-" + "9" * 5000, "Valid"
    yield "R05", "-1.0e+" + "9" * 5000, "Valid"
    yield "R05", "0." + "0" * 5000, "Valid"
    yield "R05", "0" + "9" * 5000, "Invalid"


def verify_oracles(cases, pwsh):
    counts = Counter()
    dotnet_requests = []
    dotnet_checks = []

    def compare(requirement, value, expected, context):
        if requirement in PYTHON_ORACLES:
            actual = PYTHON_ORACLES[requirement](value)
            check_outcome(requirement, actual, expected, context)
        else:
            dotnet_requests.append({"requirement": requirement, "input": value})
            dotnet_checks.append((requirement, expected, context))
        counts[requirement] += 1

    for requirement, group in cases.items():
        for case in group:
            if case["partition"] is not None:
                compare(requirement, case["input"], case["expected"], case["id"])

    for requirement, inputs in bounded_inputs().items():
        predicate, partitions = PREDICATES[requirement]
        for value in inputs:
            context = f"{requirement} bounded input {value!r}"
            part, expected = predicate(value)
            check(part in set(partitions), True, context + " partition")
            compare(requirement, value, expected, context)

    for number, (requirement, value, expected_status) in enumerate(grammar_probes(), 1):
        context = f"{requirement} grammar probe {number} (length {len(value)})"
        part, expected = PREDICATES[requirement][0](value)
        check(part is not None, True, context + " partition")
        if expected_status is not None:
            check(expected, {"value": expected_status}, context)
        compare(requirement, value, expected, context)

    if pwsh is None:
        return counts, "skipped", "skipped"
    process = subprocess.run(
        [pwsh, "-NoLogo", "-NoProfile", "-NonInteractive", "-File", str(HERE / "dotnet_oracles.ps1")],
        input=json.dumps(dotnet_requests, allow_nan=False),
        capture_output=True,
        encoding="utf-8",
        check=False,
    )
    if process.returncode:
        raise RuntimeError(f".NET oracle exited {process.returncode}\n{process.stderr}")
    output = json.loads(process.stdout)
    for (requirement, expected, context), actual in zip(
        dotnet_checks, output["results"], strict=True
    ):
        check_outcome(requirement, actual, expected, context)
    return counts, output["runtime"], output["powershell"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pwsh", default="pwsh", help="Path to the PowerShell 7.5+ executable")
    parser.add_argument("--skip-dotnet", action="store_true",
                        help="Check fixtures and the Python oracles only; R01 and R02 get no .NET comparison")
    args = parser.parse_args()
    dataset = json.loads(CASES.read_text(encoding="utf-8"))
    check(dataset["version"], "0.1", "Fixture version")
    check(dataset["contract_version"], "0.1", "Contract version")
    cases = dataset["requirements"]
    verify_fixtures(cases)
    counts, dotnet, powershell = verify_oracles(cases, None if args.skip_dotnet else args.pwsh)

    note = " (.NET comparison skipped: R01 and R02 were checked against their fixtures only)" if args.skip_dotnet else ""
    print(f"PASS | {platform.python_implementation()} {platform.python_version()} | "
          f"PowerShell {powershell} | .NET {dotnet}{note}")
    for requirement, group in cases.items():
        _, partitions = PREDICATES[requirement]
        excluded = sum(case["partition"] is None for case in group)
        compared = ("0 oracle comparisons (.NET skipped)" if args.skip_dotnet and requirement not in PYTHON_ORACLES
                    else f"{counts[requirement]} oracle comparisons")
        print(f"{requirement}: {len(partitions)} obligations, {len(group) - excluded} "
              f"in-domain fixtures, {excluded} scope guards, {compared}")
    total = sum(n for r, n in counts.items() if not (args.skip_dotnet and r not in PYTHON_ORACLES))
    print(f"Total oracle comparisons: {total}")
    print(f"Ground Truth status: {dataset['status']}")


if __name__ == "__main__":
    main()
