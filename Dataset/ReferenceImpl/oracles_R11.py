"""Draft R11 predicates and a separate recurrence-rule oracle."""

from datetime import datetime
from itertools import permutations, product
import re


VALID = {"value": "Valid"}
INVALID = {"value": "Invalid"}
OUT_OF_SCOPE = {"domain": "out_of_scope"}

KEYS = frozenset(("FREQ", "COUNT", "UNTIL", "INTERVAL", "BYMONTH", "BYMONTHDAY", "BYDAY"))
FREQUENCIES = ("DAILY", "WEEKLY", "MONTHLY", "YEARLY")
ORDINAL_FREQUENCIES = frozenset(("MONTHLY", "YEARLY"))
WEEKDAYS = ("MO", "TU", "WE", "TH", "FR", "SA", "SU")
MAX_INT32 = 2_147_483_647


def _pair_list(value):
    return isinstance(value, list) and all(
        isinstance(pair, list) and len(pair) == 2
        and all(isinstance(field, str) for field in pair)
        for pair in value
    )


def _digits(text):
    return text.isascii() and text.isdecimal()


def _positive_int32(text):
    if not _digits(text):
        return False
    number = 0
    for character in text:
        number = number * 10 + (ord(character) - ord("0"))
        if number > MAX_INT32:
            return False
    return number > 0


def _canonical_number(text, upper, allow_negative=False):
    digits = text[1:] if allow_negative and text.startswith("-") else text
    return (
        len(digits) <= len(str(upper)) and _digits(digits)
        and digits[0] != "0" and int(digits) <= upper
    )


def _until_shape(text):
    return (
        len(text) == 16 and text[8] == "T" and text[15] == "Z"
        and _digits(text[:8]) and _digits(text[9:15])
    )


def _until_calendar(text):
    year, month, day = int(text[:4]), int(text[4:6]), int(text[6:8])
    hour, minute, second = int(text[9:11]), int(text[11:13]), int(text[13:15])
    if year == 0 or not 1 <= month <= 12:
        return False
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    month_lengths = (31, 28 + leap, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    return 1 <= day <= month_lengths[month - 1] and hour < 24 and minute < 60 and second < 60


def r11(value):
    if not _pair_list(value):
        return None, OUT_OF_SCOPE
    keys = [key for key, _ in value]
    if any(key not in KEYS for key in keys):
        return "B", INVALID
    if len(set(keys)) != len(keys):
        return "C", INVALID

    rule = dict(value)
    if "FREQ" not in rule:
        return "D", INVALID
    frequency = rule["FREQ"]
    if frequency not in FREQUENCIES:
        return "E", INVALID
    if "COUNT" in rule and "UNTIL" in rule:
        return "F", INVALID
    if "COUNT" in rule and not _positive_int32(rule["COUNT"]):
        return "G", INVALID
    if "INTERVAL" in rule and not _positive_int32(rule["INTERVAL"]):
        return "H", INVALID
    if "UNTIL" in rule:
        until = rule["UNTIL"]
        if not _until_shape(until):
            return "I", INVALID
        if not _until_calendar(until):
            return "J", INVALID

    if "BYMONTH" in rule and any(
        not _canonical_number(item, 12) for item in rule["BYMONTH"].split(",")
    ):
        return "K", INVALID
    if "BYMONTHDAY" in rule:
        if any(not _canonical_number(item, 31, True) for item in rule["BYMONTHDAY"].split(",")):
            return "L", INVALID
        if frequency == "WEEKLY":
            return "M", INVALID
    if "BYDAY" in rule:
        items = rule["BYDAY"].split(",")
        if any(
            item[-2:] not in WEEKDAYS
            or (item[:-2] and not _canonical_number(item[:-2], 53, True))
            for item in items
        ):
            return "N", INVALID
        if any(len(item) > 2 for item in items) and frequency not in ORDINAL_FREQUENCIES:
            return "O", INVALID
    return "A", VALID


POSITIVE_DIGITS = re.compile(r"0*([1-9][0-9]*)")
UTC_TEXT = re.compile(r"[0-9]{8}T[0-9]{6}Z")
MONTH_TEXT = {str(month) for month in range(1, 13)}
MONTH_DAY_TEXT = {str(day) for day in range(-31, 32) if day != 0}
ORDINAL_DAY_TEXT = set(WEEKDAYS) | {
    f"{ordinal}{day}"
    for ordinal, day in product(range(-53, 54), WEEKDAYS)
    if ordinal != 0
}


def _oracle_int32(text):
    match = POSITIVE_DIGITS.fullmatch(text)
    if match is None:
        return False
    digits = match[1]
    ceiling = str(MAX_INT32)
    return (len(digits), digits) <= (len(ceiling), ceiling)


def _oracle_utc(text):
    if UTC_TEXT.fullmatch(text) is None:
        return False
    try:
        datetime.strptime(text, "%Y%m%dT%H%M%SZ")
    except ValueError:
        return False
    return True


def _all_members(text, allowed):
    return all(item in allowed for item in text.split(","))


def r11_oracle(value):
    fields = dict(value)
    frequency = fields.get("FREQ")
    if (
        len(fields) != len(value) or fields.keys() - KEYS
        or frequency not in FREQUENCIES or {"COUNT", "UNTIL"} <= fields.keys()
    ):
        return INVALID

    allowed_days = ORDINAL_DAY_TEXT if frequency in ORDINAL_FREQUENCIES else WEEKDAYS
    field_checks = {
        "COUNT": _oracle_int32,
        "INTERVAL": _oracle_int32,
        "UNTIL": _oracle_utc,
        "BYMONTH": lambda text: _all_members(text, MONTH_TEXT),
        "BYMONTHDAY": lambda text: frequency != "WEEKLY" and _all_members(text, MONTH_DAY_TEXT),
        "BYDAY": lambda text: _all_members(text, allowed_days),
    }
    accepted = all(check(fields[key]) for key, check in field_checks.items() if key in fields)
    return VALID if accepted else INVALID


def r11_probes():
    yield [["FREQ", "DAILY"], ["BYWEEKNO", "1"]]
    yield [["FREQ", "DAILY"], ["FREQ", "WEEKLY"]]
    yield [["FREQ", "MONTHLY"], ["COUNT", "3"], ["COUNT", "3"]]

    fields = (
        ("FREQ", (*FREQUENCIES, None, "HOURLY")),
        ("COUNT", (None, "1", "0", "2147483648")),
        ("UNTIL", (None, "20000229T235959Z", "20010229T000000Z", "2000-02-29T00:00:00Z")),
        ("INTERVAL", (None, "01", "+2")),
        ("BYMONTH", (None, "1,12", "13")),
        ("BYMONTHDAY", (None, "-31,31", "0,2")),
        ("BYDAY", (None, "MO,SU", "MO,-53FR", "54FR")),
    )
    for selection in product(*(choices for _, choices in fields)):
        yield [[key, field] for (key, _), field in zip(fields, selection) if field is not None]

    for key, spellings in (
        ("COUNT", ("0" * 5000, "0" * 5000 + "2147483647", "9" * 5000, "", "١", "1\n")),
        ("INTERVAL", ("2147483647", "2147483648", "0", "-1", "1.0", " 2")),
        ("BYMONTH", ("", "01", "+1", "-1", "1,,12", "1,", "1, 2", "1,1")),
        ("BYMONTHDAY", ("", "-0", "+1", "-01", "-32", "31,", "-31,31")),
        ("BYDAY", ("", "0MO", "+1MO", "01MO", "-54SU", "MO,", "Mo", "MO,MO")),
    ):
        for frequency, spelling in product(FREQUENCIES, spellings):
            yield [["FREQ", frequency], [key, spelling]]

    calendar_cases = product(
        (0, 1, 1582, 1899, 1900, 1999, 2000, 2004, 2100, 2400, 9999),
        range(14),
        (0, 1, 27, 28, 29, 30, 31, 32),
    )
    for year, month, day in calendar_cases:
        yield [["FREQ", "YEARLY"], ["UNTIL", f"{year:04}{month:02}{day:02}T000000Z"]]
    for clock in ("000000", "235959", "240000", "236000", "235960"):
        yield [["FREQ", "WEEKLY"], ["UNTIL", f"20000229T{clock}Z"]]

    full_valid_rule = [
        ["FREQ", "MONTHLY"],
        ["COUNT", "03"],
        ["INTERVAL", "2"],
        ["BYMONTH", "1,2,12"],
        ["BYMONTHDAY", "-31,31"],
        ["BYDAY", "MO,-53FR"],
    ]
    for ordering in permutations(full_valid_rule):
        yield list(ordering)
