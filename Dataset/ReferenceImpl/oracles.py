"""Draft contract predicates and outcomes for requirements R01–R05."""

from fractions import Fraction
from json import JSONDecodeError, JSONDecoder
import re
import statistics


STUDY_WHITESPACE = frozenset(" \t\n\v\f\r\u2000")
R01_ALPHABET = "".join(map(chr, range(128))) + "\u2000\u200b"
INT32_MIN, INT32_MAX = -(2**31), 2**31 - 1
DIGITS = frozenset("0123456789")
OUTSIDE_DOMAIN = {"domain": "out_of_scope"}

CORE_COMPONENT = r"(?:0|[1-9][0-9]*)"
CORE_PATTERN = re.compile(rf"{CORE_COMPONENT}\.{CORE_COMPONENT}\.{CORE_COMPONENT}")

# Use a unique marker so strings, booleans and nonstandard constants cannot
# pass as numbers. The numeric hooks prevent arbitrary-length conversion.
NUMBER_MARKER = object()
NUMBER_DECODER = JSONDecoder(
    parse_int=lambda _: NUMBER_MARKER,
    parse_float=lambda _: NUMBER_MARKER,
    parse_constant=lambda _: None,
)


def r01(value):
    if value is None:
        return "A", {"value": True}
    if type(value) is not str or any(ch not in R01_ALPHABET for ch in value):
        return None, OUTSIDE_DOMAIN
    if value == "":
        return "B", {"value": True}
    if all(ch in STUDY_WHITESPACE for ch in value):
        return "C", {"value": True}
    return "D", {"value": False}


def r02(value):
    if (
        type(value) is not list
        or len(value) != 3
        or any(type(n) is not int or not INT32_MIN <= n <= INT32_MAX for n in value)
    ):
        return None, OUTSIDE_DOMAIN
    v, lo, hi = value
    if lo > hi:
        return "A", {"exception": "ArgumentException"}
    if v < lo:
        return "B", {"value": lo}
    if v > hi:
        return "D", {"value": hi}
    return "C", {"value": v}


def r03(value):
    if type(value) is not list or any(
        type(n) is not int or abs(n) > 1_000_000 for n in value
    ):
        return None, OUTSIDE_DOMAIN
    if not value:
        return "A", {"exception": "StatisticsError"}
    ordered = sorted(value)
    middle, parity = divmod(len(ordered), 2)
    if parity:
        return "B", {"value": ordered[middle]}
    return "C", {"value": Fraction(ordered[middle - 1] + ordered[middle], 2)}


def r04(value):
    if type(value) is not str or not value.isascii():
        return None, OUTSIDE_DOMAIN
    components = value.split(".")
    if len(components) != 3 or not all(components):
        return "B", {"value": "Invalid"}
    if any(not component.isdecimal() for component in components):
        return "C", {"value": "Invalid"}
    if any(len(component) > 1 and component.startswith("0") for component in components):
        return "D", {"value": "Invalid"}
    return "A", {"value": "Valid"}


def r05(value):
    if type(value) is not str or not value.isascii():
        return None, OUTSIDE_DOMAIN

    def at(offset):
        return value[offset] if offset < len(value) else None

    def consume_digits(offset):
        while at(offset) in DIGITS:
            offset += 1
        return offset

    offset = int(value.startswith("-"))
    first = at(offset)
    if first not in DIGITS:
        return "B", {"value": "Invalid"}
    if first == "0":
        offset += 1
        if at(offset) in DIGITS:
            return "C", {"value": "Invalid"}
    else:
        offset = consume_digits(offset)
    if at(offset) == ".":
        start = offset + 1
        offset = consume_digits(start)
        if offset == start:
            return "D", {"value": "Invalid"}
    if at(offset) in ("e", "E"):
        start = offset + 1
        if at(start) in ("+", "-"):
            start += 1
        offset = consume_digits(start)
        if offset == start:
            return "E", {"value": "Invalid"}
    if offset != len(value):
        return "F", {"value": "Invalid"}
    return "A", {"value": "Valid"}


def median_api(value):
    try:
        return {"value": statistics.median(value)}
    except statistics.StatisticsError as error:
        return {"exception": type(error).__name__}


def semver_core_grammar(value):
    return {"value": "Valid" if CORE_PATTERN.fullmatch(value) else "Invalid"}


def json_number_decoder(value):
    if not value or (value[0] not in DIGITS and value[0] != "-"):
        return {"value": "Invalid"}
    try:
        decoded, end = NUMBER_DECODER.raw_decode(value)
    except JSONDecodeError:
        return {"value": "Invalid"}
    return {"value": "Valid" if decoded is NUMBER_MARKER and end == len(value) else "Invalid"}
