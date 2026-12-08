"""Draft exact-value predicates and verification oracles for R08 and R09."""

from decimal import Decimal, InvalidOperation, localcontext
import re


VALID = {"value": "Valid"}
INVALID = {"value": "Invalid"}
OUTSIDE_DOMAIN = {"domain": "out_of_scope"}

DECIMAL_TEXT = re.compile(
    r"(?P<significand>-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?)"
    r"(?:[eE](?P<sign>[+-]?)(?P<exponent>[0-9]+))?"
)

# The oracles enumerate the accepted values from the bounds and the increment.
R08_GRID = tuple(
    Decimal(f"{5 * index // 2}.{5 if index % 2 else 0}") for index in range(40)
)
R09_GRID = tuple(range(0, 101, 10))


def r08(value):
    if type(value) is Decimal and not value.is_finite():
        return None, OUTSIDE_DOMAIN
    if type(value) not in (int, Decimal):
        if value is None or type(value) in (bool, str, list, dict):
            return "B", INVALID
        return None, OUTSIDE_DOMAIN
    if value < 0:
        return "C", INVALID
    if value >= 100:
        return "D", INVALID
    # Within the bounded interval an integral multiple ends in 0 or 5.
    # A fractional multiple ends in 2.5 or 7.5 in each group of ten.
    whole = int(value)
    if value == whole:
        on_grid = whole % 5 == 0
    else:
        on_grid = whole % 5 == 2 and value == Decimal(f"{whole}.5")
    return ("A", VALID) if on_grid else ("E", INVALID)


def _decode_decimal(text):
    """Decode the R09 fixture syntax into a value suitable for comparison."""
    match = DECIMAL_TEXT.fullmatch(text)
    if match is None:
        return None
    significand = match["significand"]
    exponent = (match["exponent"] or "").lstrip("0")
    if not exponent:
        return Decimal(significand)
    # A nonzero significand with L characters has magnitude between 10^-L
    # and 10^L. An exponent exceeding L+3 therefore places it outside the
    # relevant positive grid or below its first positive member. Use a
    # representative with the same result, without expanding the exponent.
    limit = str(len(significand) + 3)
    if (len(exponent), exponent) > (len(limit), limit):
        if all(char in "0.-" for char in significand):
            return Decimal(significand)
        if significand.startswith("-"):
            return Decimal(-1)
        return Decimal("0.1") if match["sign"] == "-" else Decimal(101)
    return Decimal(f"{significand}e{match['sign']}{exponent}")


def r09(value):
    if type(value) is not dict:
        return None, OUTSIDE_DOMAIN
    state = value.get("state")
    if state in ("empty", "badInput") and value.keys() == {"state"}:
        return ("B" if state == "empty" else "C"), INVALID
    if (
        state != "numeric"
        or value.keys() != {"state", "value"}
        or type(value["value"]) is not str
    ):
        return None, OUTSIDE_DOMAIN
    number = _decode_decimal(value["value"])
    if number is None:
        return None, OUTSIDE_DOMAIN
    if number < 0:
        return "D", INVALID
    if number > 100:
        return "E", INVALID
    whole = int(number)
    return ("A", VALID) if number == whole and whole % 10 == 0 else ("F", INVALID)


def r08_oracle(value):
    return (
        VALID
        if type(value) in (int, Decimal) and value in R08_GRID
        else INVALID
    )


def _r09_exponent_matches_grid(text):
    # Compare the exponent spelling to the exponent required to make a grid
    # value. The positive grid values reduce to d × 10, for d from 1 to 9,
    # or 1 × 100. Neither the lexeme's exponent nor its value must be expanded.
    significand, _, exponent = text.lower().partition("e")
    integer, _, fraction = significand.lstrip("-").partition(".")
    digits = (integer + fraction).lstrip("0")
    if not digits:
        return True
    coefficient = digits.rstrip("0")
    if significand.startswith("-") or len(coefficient) != 1:
        return False
    scale = len(digits) - len(coefficient) - len(fraction)
    exponent_digits = exponent.lstrip("+-").lstrip("0")
    exponent_sign = "-" if exponent.startswith("-") else ""
    exponent_text = exponent_sign + exponent_digits if exponent_digits else "0"
    return exponent_text == str(1 - scale) or (
        coefficient == "1" and exponent_text == str(2 - scale)
    )


def r09_oracle(value):
    if value["state"] != "numeric":
        return INVALID
    text = value["value"]
    try:
        with localcontext() as context:
            context.traps[InvalidOperation] = True
            on_grid = Decimal(text) in R09_GRID
    except InvalidOperation:
        on_grid = _r09_exponent_matches_grid(text)
    return VALID if on_grid else INVALID


def _hundredth_texts():
    for units in range(-500, 10501):
        sign = "-" if units < 0 else ""
        whole, fraction = divmod(abs(units), 100)
        yield f"{sign}{whole}.{fraction:02d}"


def r08_probes():
    yield from (None, True, False, "0", "", [], [0], {}, {"value": 0})
    yield from range(-5, 106)
    yield from map(Decimal, _hundredth_texts())
    yield from map(
        Decimal,
        (
            "2.50",
            "25e-1",
            "-0e1000000",
            "1e-1000000",
            "-1e-1000000",
            "1e1000000",
            "2.5" + "0" * 5000 + "1",
            "2.4" + "9" * 5000,
            "2.5" + "0" * 5000,
        ),
    )


def r09_probes():
    yield {"state": "empty"}
    yield {"state": "badInput"}
    for text in _hundredth_texts():
        yield {"state": "numeric", "value": text}
    for text in (
        "1e1",
        "100.0",
        "10.00000000000000000000001",
        "10.0" + "0" * 5000 + "1",
        "10.0" + "0" * 5000,
        "1e+" + "0" * 5000 + "1",
        "-0e" + "9" * 5000,
        "1e-" + "9" * 5000,
        "-1e-" + "9" * 5000,
        "1e" + "9" * 5000,
    ):
        yield {"state": "numeric", "value": text}
