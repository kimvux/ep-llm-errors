"""Draft calendar-date and strict IPv4 network predicates and oracle checks."""

from datetime import date
from ipaddress import AddressValueError, IPv4Address, IPv4Network, IPv6Address
from itertools import product
import re


VALID = {"value": "Valid"}
INVALID = {"value": "Invalid"}
OUT_OF_SCOPE = {"domain": "out_of_scope"}

THIRTY_DAY_MONTHS = {4, 6, 9, 11}
DOTTED_MASK_SHAPE = re.compile(r"[0-9]+(?:\.[0-9]+){3}")
CANONICAL_PREFIX = re.compile(r"(?:[0-9]|[12][0-9]|3[0-2])")


def r06(value):
    """Classify [year, month, day] by the scoped Gregorian rules."""
    if type(value) is not list or len(value) != 3 or any(type(n) is not int for n in value):
        return None, OUT_OF_SCOPE
    year, month, day = value
    if not 1 <= year <= 9999:
        return "A", INVALID
    if not 1 <= month <= 12:
        return "B", INVALID
    if day < 1:
        return "C", INVALID

    if month == 2:
        leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
        valid_region, last_day = ("G", 29) if leap else ("F", 28)
    elif month in THIRTY_DAY_MONTHS:
        valid_region, last_day = "E", 30
    else:
        valid_region, last_day = "D", 31
    if day > last_day:
        return "H", INVALID
    return valid_region, VALID


def r06_oracle(value):
    try:
        date(*value)
    except (ValueError, OverflowError):
        return INVALID
    return VALID


def r06_probes():
    # One complete Gregorian cycle and the year limits.
    years = (0, 1, *range(2000, 2400), 9999, 10000)
    for fields in product(years, range(14), range(33)):
        yield list(fields)
    yield [10**100, 1, 1]
    yield [2024, 10**100, 1]
    yield [2024, 1, 10**100]


def _is_ipv6(address):
    if address.startswith("[") and address.endswith("]"):
        address = address[1:-1]
    if ":" not in address:
        return False
    try:
        IPv6Address(address)
    except AddressValueError:
        return False
    return True


def _canonical_decimal(text):
    return text.isascii() and text.isdecimal() and (len(text) == 1 or text[0] != "0")


def r07(value):
    """Classify a text candidate for dotted-decimal IPv4 plus a prefix."""
    if type(value) is not str:
        return None, OUT_OF_SCOPE
    if "/" not in value:
        # Omitted prefix: an IPv6 address or four dot-separated digit groups.
        if _is_ipv6(value) or DOTTED_MASK_SHAPE.fullmatch(value):
            return None, OUT_OF_SCOPE
        return "B", INVALID
    address, _, prefix = value.partition("/")
    if _is_ipv6(address) or DOTTED_MASK_SHAPE.fullmatch(prefix):
        return None, OUT_OF_SCOPE

    octets = address.split(".")
    if "/" in prefix or len(octets) != 4:
        return "B", INVALID
    if any(not _canonical_decimal(octet) for octet in octets):
        return "C", INVALID
    if any(len(octet) > 3 or int(octet) > 255 for octet in octets):
        return "D", INVALID
    if not _canonical_decimal(prefix):
        return "E", INVALID
    if len(prefix) > 2 or int(prefix) > 32:
        return "F", INVALID

    network_address = int.from_bytes(bytes(map(int, octets)), "big")
    block_size = 1 << (32 - int(prefix))
    if network_address % block_size != 0:
        return "G", INVALID
    return "A", VALID


def r07_oracle(value):
    # The API accepts some broader prefix spellings. Restrict its syntax first.
    address, separator, prefix = value.partition("/")
    if not (separator and CANONICAL_PREFIX.fullmatch(prefix)):
        return INVALID
    try:
        IPv4Network(f"{address}/{prefix}", strict=True)
    except ValueError:
        return INVALID
    return VALID


def r07_probes():
    addresses = (0, 1, 0x12345678, 0xC0000281, 2**32 - 1)
    seen = set()
    for prefix, address in product(range(33), addresses):
        block_size = 1 << (32 - prefix)
        base = address - address % block_size
        for bits in (base, base + block_size - 1):
            candidate = f"{IPv4Address(bits)}/{prefix}"
            if candidate not in seen:
                seen.add(candidate)
                yield candidate

    for index, octet in product(
        range(4), ("", "0", "255", "256", "01", "+2", "-1", "x", "١", " 1", "9" * 5000)
    ):
        octets = ["0"] * 4
        octets[index] = octet
        yield f"{'.'.join(octets)}/32"

    for prefix in ("", "00", "01", "+24", "-1", "١", "24 ", "24\n", "33", "999", "9" * 5000, "24.0"):
        yield f"0.0.0.0/{prefix}"
    yield from ("/24", "192.0.2/24", "192.0.2.0.0/24", "192.0.2.0/24/32")
    yield from ("", "abc", "192.0.2", "192.0.2.0.0", "192.0.2.x", "192.0.2.0 24", "[192.0.2.0]")
