"""Draft SemVer comparison and a separate grammar-based oracle for R10."""

from decimal import Decimal
from itertools import product
import re
from string import ascii_letters, digits


IDENTIFIER_CHARS = frozenset(ascii_letters + digits + "-")
OUTSIDE_DOMAIN = {"domain": "out_of_scope"}

# SemVer's grammar gives numeric and mixed prerelease identifiers different
# productions. Numeric build identifiers may have leading zeros.
NUMBER = r"(?:0|[1-9][0-9]*)"
PRERELEASE_ID = rf"(?:{NUMBER}|[0-9]*[A-Za-z-][0-9A-Za-z-]*)"
BUILD_ID = r"[A-Za-z0-9-]+"
VERSION_GRAMMAR = re.compile(
    rf"({NUMBER})\.({NUMBER})\.({NUMBER})"
    rf"(?:-({PRERELEASE_ID}(?:\.{PRERELEASE_ID})*))?"
    rf"(?:\+{BUILD_ID}(?:\.{BUILD_ID})*)?"
)


def parse_version(value):
    if type(value) is not str or not value.isascii():
        return None
    base, has_build, build = value.partition("+")
    core, has_prerelease, prerelease = base.partition("-")
    core_parts = core.split(".")
    if len(core_parts) != 3 or any(
        not field.isdecimal() or (len(field) > 1 and field[0] == "0")
        for field in core_parts
    ):
        return None
    if has_build and not all(
        token and all(ch in IDENTIFIER_CHARS for ch in token)
        for token in build.split(".")
    ):
        return None
    prerelease_parts = prerelease.split(".") if has_prerelease else []
    if any(
        not token
        or any(ch not in IDENTIFIER_CHARS for ch in token)
        or (token.isdecimal() and len(token) > 1 and token[0] == "0")
        for token in prerelease_parts
    ):
        return None
    return core_parts, prerelease_parts


def compare(left, right):
    return (left > right) - (left < right)


def compare_digits(left, right):
    return compare(len(left), len(right)) or compare(left, right)


def r10(value):
    if type(value) is not list or len(value) != 2:
        return None, OUTSIDE_DOMAIN
    left = parse_version(value[0])
    right = parse_version(value[1])
    if left is None or right is None:
        return None, OUTSIDE_DOMAIN
    left_core, left_pre = left
    right_core, right_pre = right

    for partition, left_part, right_part in zip("ABC", left_core, right_core):
        if left_part != right_part:
            return partition, {"value": compare_digits(left_part, right_part)}

    if bool(left_pre) != bool(right_pre):
        return "D", {"value": -1 if left_pre else 1}
    for left_id, right_id in zip(left_pre, right_pre):
        if left_id == right_id:
            continue
        left_numeric = left_id.isdecimal()
        right_numeric = right_id.isdecimal()
        if left_numeric and right_numeric:
            return "E", {"value": compare_digits(left_id, right_id)}
        if left_numeric != right_numeric:
            return "F", {"value": -1 if left_numeric else 1}
        return "G", {"value": compare(left_id, right_id)}
    if len(left_pre) != len(right_pre):
        return "H", {"value": compare(len(left_pre), len(right_pre))}
    return "I", {"value": 0}


def precedence_key(version):
    match = VERSION_GRAMMAR.fullmatch(version)
    if match is None:
        raise ValueError(f"Outside the SemVer grammar: {version!r}")
    major, minor, patch, prerelease = match.groups()
    core = (Decimal(major), Decimal(minor), Decimal(patch))
    if prerelease is None:
        return core, 1, ()
    identifiers = tuple(
        (0, Decimal(token)) if token.isdecimal() else (1, token)
        for token in prerelease.split(".")
    )
    return core, 0, identifiers


def r10_oracle(value):
    left_key, right_key = map(precedence_key, value)
    return {"value": int(left_key > right_key) - int(left_key < right_key)}


def r10_probes():
    versions = [".".join(core) for core in product(("0", "2", "10"), repeat=3)]
    suffixes = (
        "-0", "-2", "-10", "---", "-0A", "-A", "-a", "-a.0", "-a.2",
        "-a.10", "-a.A", "-a.00A", "-a.a", "-a.a.x", "+001", "+build.a",
        "-a.0+001", "-a.0+build.a",
    )
    versions.extend(core + suffix for core, suffix in product(("0.0.0", "0.0.2"), suffixes))
    yield from (list(pair) for pair in product(versions, repeat=2))


def r10_fixed_probes():
    for sequence in (
        ("1.0.0", "2.0.0", "2.1.0", "2.1.1"),
        (
            "1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta",
            "1.0.0-beta.2", "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0",
        ),
    ):
        for (left_index, left), (right_index, right) in product(enumerate(sequence), repeat=2):
            sign = int(left_index > right_index) - int(left_index < right_index)
            yield [left, right], {"value": sign}

    longer = "1" + "0" * 4999
    shorter = "9" * 4999
    yield [longer + ".0.0", shorter + ".9.9"], {"value": 1}
    yield ["1.2.3-" + shorter, "1.2.3-" + longer], {"value": -1}
    yield ["1.2.3-" + longer + "+first", "1.2.3-" + longer + "+second"], {"value": 0}
