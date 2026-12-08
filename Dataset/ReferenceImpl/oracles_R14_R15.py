"""Draft classifiers and independent checks for single ranges and postal addresses."""

from decimal import Decimal
from itertools import product
import re
from string import ascii_uppercase, digits


_INVALID = {"value": "Invalid"}
_VALID = {"value": "Valid"}
_UNSATISFIABLE = {"value": "Unsatisfiable"}
_OUT_OF_SCOPE = {"domain": "out_of_scope"}

_NUMBER = r"(?:0|[1-9][0-9]*)"
_RANGE_PATTERN = re.compile(
    rf"(?:(?P<first>{_NUMBER})-(?P<last>{_NUMBER})?|-(?P<suffix>{_NUMBER}))"
)

_UNITED_STATES = "United States"
_CANADA = "Canada"
_POSTAL_PATTERNS = {
    _UNITED_STATES: re.compile(r"[0-9]{5}(?:-[0-9]{4})?"),
    _CANADA: re.compile(r"[A-Z][0-9][A-Z] [0-9][A-Z][0-9]"),
}


def _canonical_number(field):
    return bool(field) and all(character in digits for character in field) and (
        len(field) == 1 or field[0] != "0"
    )


def _parse_number(field):
    # Each int conversion sees at most nine decimal digits. The arithmetic
    # result is a Python integer, so long positions retain every digit.
    value = 0
    for offset in range(0, len(field), 9):
        chunk = field[offset:offset + 9]
        value = value * 10 ** len(chunk) + int(chunk)
    return value


def r14(value):
    if type(value) is not list or len(value) != 2:
        return None, _OUT_OF_SCOPE
    length, candidate = value
    if type(length) is not int or length < 0 or type(candidate) is not str:
        return None, _OUT_OF_SCOPE
    envelope = candidate.lstrip(" \t").lower()
    if "," in candidate or envelope.startswith(("bytes=", "range:")):
        return None, _OUT_OF_SCOPE

    first, separator, last = candidate.partition("-")
    if not separator or not (first or last) or any(
        field and not _canonical_number(field) for field in (first, last)
    ):
        return "A", _INVALID

    start = _parse_number(first) if first else None
    end = _parse_number(last) if last else None
    if start is not None and end is not None and end < start:
        return "B", _INVALID
    if length == 0:
        return "C", _UNSATISFIABLE
    if start is None:
        if end == 0:
            return "E", _UNSATISFIABLE
        if end < length:
            return "I", {"value": [length - end, length - 1]}
        return "J", {"value": [0, length - 1]}
    if start >= length:
        return "D", _UNSATISFIABLE
    if end is None:
        return "H", {"value": [start, length - 1]}
    if end >= length:
        return "G", {"value": [start, length - 1]}
    return "F", {"value": [start, end]}


def r14_oracle(value):
    length, candidate = value
    match = _RANGE_PATTERN.fullmatch(candidate)
    if match is None:
        return _INVALID
    first, last, suffix = match.groups()
    # Work in half-open intervals, intersect with [0, L), then convert
    # the result back to inclusive offsets. Decimal parses exactly here.
    if suffix is not None:
        start, stop = length - int(Decimal(suffix)), length
    else:
        start = int(Decimal(first))
        stop = length if last is None else int(Decimal(last)) + 1
        if last is not None and stop <= start:
            return _INVALID
    start, stop = max(0, start), min(length, stop)
    if start >= stop:
        return _UNSATISFIABLE
    return {"value": [start, stop - 1]}


def r14_probes():
    small_offsets = range(13)
    shapes = [f"{start}-{end}" for start, end in product(small_offsets, repeat=2)]
    shapes += [f"{number}-" for number in small_offsets]
    shapes += [f"-{number}" for number in small_offsets]
    shapes += ["", "-", "0", "00-1", "1-00", "-01", "5--1", "+1-2", "0-1\n", "١-٢", "1–2"]
    for length, candidate in product(range(11), shapes):
        yield [length, candidate]
    very_large = "9" * 5000
    large_length = 10 ** 5000
    yield [8, f"3-{very_large}"]
    yield [8, f"{very_large}-"]
    yield [8, f"-{very_large}"]
    yield [8, f"{very_large}-0"]
    yield [large_length, f"{very_large}-{very_large}"]
    yield [large_length, "-1"]


def _valid_us(code):
    parts = code.split("-")
    return tuple(map(len, parts)) in ((5,), (5, 4)) and all(
        character in digits for part in parts for character in part
    )


def _valid_ca(code):
    allowed_by_position = (ascii_uppercase, digits, ascii_uppercase, " ", digits, ascii_uppercase, digits)
    return len(code) == len(allowed_by_position) and all(
        character in allowed for character, allowed in zip(code, allowed_by_position)
    )


def r15(value):
    if type(value) is not dict:
        return "A", _INVALID
    if "postal_code" not in value:
        return "B", _INVALID
    postal_code = value["postal_code"]
    if type(postal_code) is not str:
        return "C", _INVALID
    if "country" not in value:
        return ("E", _VALID) if _valid_us(postal_code) else ("F", _INVALID)
    country = value["country"]
    if country == _UNITED_STATES:
        return ("G", _VALID) if _valid_us(postal_code) else ("H", _INVALID)
    if country == _CANADA:
        return ("I", _VALID) if _valid_ca(postal_code) else ("J", _INVALID)
    return "D", _INVALID


def r15_oracle(value):
    if type(value) is not dict:
        return _INVALID
    code = value.get("postal_code")
    country = value.get("country", _UNITED_STATES)
    if type(code) is not str or type(country) is not str:
        return _INVALID
    pattern = _POSTAL_PATTERNS.get(country)
    return _VALID if pattern is not None and pattern.fullmatch(code) else _INVALID


def r15_probes():
    yield from (None, False, True, 0, Decimal("1.5"), "12345", [], [{"postal_code": "12345"}])
    codes = (
        "", "00000", "12345", "12345-6789", "1234", "123456", "12345-678", "12345-67890",
        "12345\n", "12345–6789", "１２３４５", "A0A 0A0", "D0F 0Q0", "a0A 0A0", "A0A0A0",
        "A0A  0A0", "A0A\t0A0", "A𝟎A 0A0", "A0Α 0A0", "A0A 0A0\n", None, False, 12345, [], {},
    )
    country_fields = ({}, {"country": _UNITED_STATES}, {"country": _CANADA}, {"country": "canada"},
                      {"country": "United States of America"}, {"country": ""}, {"country": None},
                      {"country": False}, {"country": ["Canada"]}, {"country": {}})
    for code, country in product(codes, country_fields):
        yield {"postal_code": code, **country}
        yield {"postal_code": code, **country, "extra": {"country": "Other", "postal_code": 0}}
    for country in country_fields:
        yield {**country, "postalCode": "12345"}
