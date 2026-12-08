"""Curated mutants: plausible misreadings of each contract (R01-R15).

Each mutant wraps the reference classifier and changes behavior only where the
misreading applies. ``mutation_test.py`` checks that some fixture kills each.
"""

from decimal import Decimal
import re

import oracles
from oracles_R06_R07 import r06, r07
from oracles_R08_R09 import r08, r09
from oracles_R10 import r10
from oracles_R11 import r11
from oracles_R12_R13 import r12, r13
from oracles_R14_R15 import r14, r15

VALID = {"value": "Valid"}
INVALID = {"value": "Invalid"}
MUTANTS = {}


def mutant(requirement, name):
    def register(function):
        MUTANTS.setdefault(requirement, {})[name] = function
        return function
    return register


def out(result):
    return result[1]


# ------------------------------------------------------------------ R01
WS = set(" \t\n\v\f\r ")


@mutant("R01", "U+2000 is not whitespace")
def _(v):
    if isinstance(v, str) and v and all(c in WS for c in v) and " " in v:
        return {"value": False}
    return out(oracles.r01(v))


@mutant("R01", "U+200B counts as whitespace")
def _(v):
    if isinstance(v, str) and v and all(c in WS or c == "​" for c in v):
        return {"value": True}
    return out(oracles.r01(v))


@mutant("R01", "empty string is false")
def _(v):
    return {"value": False} if v == "" else out(oracles.r01(v))


@mutant("R01", "VT and FF are not whitespace")
def _(v):
    if isinstance(v, str) and v and all(c in WS for c in v) and set(v) & {"\v", "\f"}:
        return {"value": False}
    return out(oracles.r01(v))


@mutant("R01", "ASCII 0x1C-0x1F count as whitespace (Python isspace)")
def _(v):
    if isinstance(v, str) and v and all(c in WS or "\x1c" <= c <= "\x1f" for c in v):
        return {"value": True}
    return out(oracles.r01(v))


# ------------------------------------------------------------------ R02
@mutant("R02", "equal bounds throw (lo >= hi)")
def _(v):
    if type(v) is list and len(v) == 3 and v[1] == v[2]:
        return {"exception": "ArgumentException"}
    return out(oracles.r02(v))


@mutant("R02", "reversed bounds are swapped instead of throwing")
def _(v):
    if type(v) is list and len(v) == 3 and v[1] > v[2]:
        return {"value": min(max(v[0], v[2]), v[1])}
    return out(oracles.r02(v))


@mutant("R02", "comparisons with v before the bound check")
def _(v):
    if type(v) is list and len(v) == 3 and v[1] > v[2]:
        if v[0] < v[1]:
            return {"value": v[1]}
        if v[0] > v[2]:
            return {"value": v[2]}
    return out(oracles.r02(v))


# ------------------------------------------------------------------ R03
def _r03_even(v, pick):
    part, result = oracles.r03(v)
    if part == "C":
        s = sorted(v)
        k = len(s) // 2
        return {"value": pick(s[k - 1], s[k])}
    return result


@mutant("R03", "even length returns lower middle")
def _(v):
    return _r03_even(v, lambda a, b: a)


@mutant("R03", "even length returns upper middle")
def _(v):
    return _r03_even(v, lambda a, b: b)


@mutant("R03", "even length uses floor division")
def _(v):
    return _r03_even(v, lambda a, b: (a + b) // 2)


@mutant("R03", "list is not sorted")
def _(v):
    part, result = oracles.r03(v)
    if part == "B":
        return {"value": v[len(v) // 2]}
    if part == "C":
        k = len(v) // 2
        return {"value": (v[k - 1] + v[k]) / 2}
    return result


@mutant("R03", "empty list returns 0")
def _(v):
    return {"value": 0} if v == [] else out(oracles.r03(v))


# ------------------------------------------------------------------ R04/R05 regex variants
def _regex_mutant(requirement, classifier, pattern):
    compiled = re.compile(pattern)

    def function(v):
        part, result = classifier(v)
        if part is None:
            return result
        return VALID if compiled.fullmatch(v) else INVALID
    return function


N = r"(?:0|[1-9][0-9]*)"
R04_VARIANTS = {
    "leading zeros allowed": r"[0-9]+\.[0-9]+\.[0-9]+",
    "v prefix accepted": rf"v?{N}\.{N}\.{N}",
    "prerelease/build suffix accepted": rf"{N}\.{N}\.{N}(?:[-+][0-9A-Za-z.-]+)?",
    "two or three components accepted": rf"{N}\.{N}(?:\.{N})?",
    "surrounding spaces trimmed": rf"\s*{N}\.{N}\.{N}\s*",
    "zero component rejected": r"[1-9][0-9]*\.[1-9][0-9]*\.[1-9][0-9]*",
}
for _name, _pattern in R04_VARIANTS.items():
    mutant("R04", _name)(_regex_mutant("R04", oracles.r04, _pattern))

FRAC, EXP = r"(?:\.[0-9]+)?", r"(?:[eE][+-]?[0-9]+)?"
R05_VARIANTS = {
    "leading zeros allowed": rf"-?[0-9]+{FRAC}{EXP}",
    "plus sign allowed": rf"[+-]?{N}{FRAC}{EXP}",
    "trailing decimal point allowed": rf"-?{N}(?:\.[0-9]*)?{EXP}",
    "leading decimal point allowed": rf"-?(?:{N}{FRAC}|{N}?\.[0-9]+){EXP}",
    "surrounding whitespace trimmed": rf"\s*-?{N}{FRAC}{EXP}\s*",
    "exponent digits optional": rf"-?{N}{FRAC}(?:[eE][+-]?[0-9]*)?",
    "uppercase E rejected": rf"-?{N}{FRAC}(?:e[+-]?[0-9]+)?",
    "exponent leading zeros rejected": rf"-?{N}{FRAC}(?:[eE][+-]?{N})?",
    "NaN and Infinity accepted": rf"-?{N}{FRAC}{EXP}|NaN|-?Infinity",
    "fraction digits optional after exponent": rf"-?{N}(?:\.[0-9]*)?(?:[eE][+-]?[0-9]+)?",
}
for _name, _pattern in R05_VARIANTS.items():
    mutant("R05", _name)(_regex_mutant("R05", oracles.r05, _pattern))


# ------------------------------------------------------------------ R06
def _r06_with(days_in_month, year_range=(1, 9999), min_day=1):
    def function(v):
        part, result = r06(v)
        if part is None:
            return result
        y, m, d = v
        if not year_range[0] <= y <= year_range[1] or not 1 <= m <= 12:
            return INVALID
        return VALID if min_day <= d <= days_in_month(y, m) else INVALID
    return function


def _days(leap_rule, thirty=(4, 6, 9, 11), feb=None):
    def days(y, m):
        if m == 2:
            return feb if feb else (29 if leap_rule(y) else 28)
        return 30 if m in thirty else 31
    return days


GREGORIAN = lambda y: y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)  # noqa: E731
mutant("R06", "leap year = divisible by 4")(_r06_with(_days(lambda y: y % 4 == 0)))
mutant("R06", "leap year ignores the 400 rule")(_r06_with(_days(lambda y: y % 4 == 0 and y % 100 != 0)))
mutant("R06", "February always has 29 days")(_r06_with(_days(GREGORIAN, feb=29)))
mutant("R06", "September has 31 days")(_r06_with(_days(GREGORIAN, thirty=(4, 6, 11))))
mutant("R06", "August has 30 days")(_r06_with(_days(GREGORIAN, thirty=(4, 6, 8, 9, 11))))
mutant("R06", "year 0 accepted")(_r06_with(_days(GREGORIAN), year_range=(0, 9999)))
mutant("R06", "year 10000 accepted")(_r06_with(_days(GREGORIAN), year_range=(1, 10000)))
mutant("R06", "day 0 accepted")(_r06_with(_days(GREGORIAN), min_day=0))


# ------------------------------------------------------------------ R07
def _r07_fix(v, transform):
    """Re-run the reference after rewriting the candidate text."""
    part, result = r07(v)
    if part is None:
        return result
    return transform(v, part, result)


@mutant("R07", "host bits ignored (strict=False)")
def _(v):
    return _r07_fix(v, lambda v, p, r: VALID if p == "G" else r)


def _strip_zeros(text):
    return str(int(text)) if text.isascii() and text.isdigit() else text


@mutant("R07", "leading zeros in octets accepted")
def _(v):
    def t(v, p, r):
        if p != "C":
            return r
        address, _, prefix = v.partition("/")
        return r07(".".join(map(_strip_zeros, address.split("."))) + "/" + prefix)[1]
    return _r07_fix(v, t)


@mutant("R07", "leading zeros in prefix accepted (Python int())")
def _(v):
    def t(v, p, r):
        address, _, prefix = v.partition("/")
        return r07(address + "/" + _strip_zeros(prefix))[1] if p == "E" else r
    return _r07_fix(v, t)


@mutant("R07", "prefix /0 always rejected")
def _(v):
    return _r07_fix(v, lambda v, p, r: INVALID if v.endswith("/0") else r)


@mutant("R07", "octet 255 rejected")
def _(v):
    return _r07_fix(v, lambda v, p, r: INVALID if "255" in v.partition("/")[0].split(".") else r)


@mutant("R07", "slashless strings out of scope (contract v0.1 reading)")
def _(v):
    if isinstance(v, str) and "/" not in v:
        return {"domain": "out_of_scope"}
    return r07(v)[1]


@mutant("R07", "Unicode decimal digits accepted")
def _(v):
    def t(v, p, r):
        if p not in ("C", "E"):
            return r
        normalized = "".join(str(int(c)) if c.isdecimal() else c for c in v)
        return r07(normalized)[1]
    return _r07_fix(v, t)


# ------------------------------------------------------------------ R08
def _r08_number(v):
    return type(v) in (int, Decimal)


@mutant("R08", "maximum 100 inclusive")
def _(v):
    return VALID if _r08_number(v) and v == 100 else r08(v)[1]


@mutant("R08", "minimum 0 exclusive")
def _(v):
    return INVALID if _r08_number(v) and v == 0 else r08(v)[1]


@mutant("R08", "booleans treated as numbers")
def _(v):
    return r08(int(v))[1] if type(v) is bool else r08(v)[1]


@mutant("R08", "numeric strings coerced")
def _(v):
    if type(v) is str:
        try:
            return r08(Decimal(v))[1]
        except Exception:  # noqa: BLE001
            return INVALID
    return r08(v)[1]


@mutant("R08", "binary float arithmetic")
def _(v):
    part, result = r08(v)
    if part is None or not _r08_number(v):
        return result
    x = float(v)
    return VALID if 0 <= x < 100 and x % 2.5 == 0 else INVALID


@mutant("R08", "multipleOf applied before range (multiples always valid)")
def _(v):
    part, result = r08(v)
    if part in ("C", "D") and (Decimal(v) / Decimal("2.5")) % 1 == 0:
        return VALID
    return result


# ------------------------------------------------------------------ R09
def _r09_num(v):
    return type(v) is dict and v.get("state") == "numeric"


@mutant("R09", "maximum 100 exclusive")
def _(v):
    part, result = r09(v)
    return INVALID if part == "A" and Decimal(v["value"]) == 100 else result


@mutant("R09", "empty control is valid (required ignored)")
def _(v):
    part, result = r09(v)
    return VALID if part == "B" else result


@mutant("R09", "bad input treated as valid empty")
def _(v):
    part, result = r09(v)
    return VALID if part == "C" else result


@mutant("R09", "binary float arithmetic")
def _(v):
    part, result = r09(v)
    if part not in ("A", "D", "E", "F"):
        return result
    try:
        x = float(v["value"])
    except OverflowError:
        return result
    return VALID if 0 <= x <= 100 and x % 10 == 0 else INVALID


@mutant("R09", "any integer in range valid (step ignored)")
def _(v):
    part, result = r09(v)
    if part == "F":
        try:
            x = Decimal(v["value"])
            return VALID if x == x.to_integral_value() else result
        except Exception:  # noqa: BLE001
            return result
    return result


# ------------------------------------------------------------------ R10
def _semver_key(text, numeric_lexical=False, numeric_above=False, release_low=False,
                longer_low=False, casefold=False, build=False, core_lexical=False):
    base, _, meta = text.partition("+")
    core, _, pre = base.partition("-")
    core_key = tuple(core.split(".")) if core_lexical else tuple(int(x) for x in core.split("."))
    ids = pre.split(".") if pre else []

    def ident(i):
        if i.isdigit() and not numeric_lexical:
            return (1 if numeric_above else 0, int(i), "")
        return (0 if numeric_above else 1, 0, i.lower() if casefold else i)
    items = [ident(i) for i in ids]
    if longer_low:
        items = items + [(9, 0, "")] * (64 - len(items))
    pre_key = (1 if not release_low else -1, ()) if not ids else (0, tuple(items))
    return (core_key, pre_key, meta if build else "")


def _r10_variant(**flags):
    def function(v):
        part, result = r10(v)
        if part is None:
            return result
        a, b = (_semver_key(x, **flags) for x in v)
        return {"value": (a > b) - (a < b)}
    return function


mutant("R10", "build metadata affects precedence")(_r10_variant(build=True))
mutant("R10", "numeric identifiers compared lexically")(_r10_variant(numeric_lexical=True))
mutant("R10", "numeric identifiers rank above alphanumeric")(_r10_variant(numeric_above=True))
mutant("R10", "release ranks below prerelease")(_r10_variant(release_low=True))
mutant("R10", "longer prerelease ranks lower")(_r10_variant(longer_low=True))
mutant("R10", "case-insensitive identifier comparison")(_r10_variant(casefold=True))
mutant("R10", "core compared as strings")(_r10_variant(core_lexical=True))


# ------------------------------------------------------------------ R11
def _without(rule, key):
    return [p for p in rule if p[0] != key]


def _replace(rule, key, value):
    return [[k, value if k == key else v] for k, v in rule]


def _get(rule, key):
    return next((v for k, v in rule if k == key), None)


@mutant("R11", "COUNT and UNTIL may coexist")
def _(v):
    part, result = r11(v)
    if part == "F":
        ok = r11(_without(v, "COUNT"))[0] == "A" and r11(_without(v, "UNTIL"))[0] == "A"
        return VALID if ok else INVALID
    return result


@mutant("R11", "BYDAY ordinals allowed with DAILY/WEEKLY")
def _(v):
    part, result = r11(v)
    return VALID if part == "O" else result


@mutant("R11", "BYMONTHDAY allowed with WEEKLY")
def _(v):
    part, result = r11(v)
    if part == "M":
        return VALID if r11(_without(v, "BYMONTHDAY"))[0] == "A" else INVALID
    return result


@mutant("R11", "keys and values case-insensitive")
def _(v):
    part, result = r11(v)
    if part is None:
        return result
    return r11([[k.upper(), x.upper()] for k, x in v])[1]


@mutant("R11", "unknown keys ignored")
def _(v):
    part, result = r11(v)
    if part is None:
        return result
    known = {"FREQ", "COUNT", "UNTIL", "INTERVAL", "BYMONTH", "BYMONTHDAY", "BYDAY"}
    return r11([p for p in v if p[0] in known])[1]


@mutant("R11", "duplicate keys allowed (last wins)")
def _(v):
    part, result = r11(v)
    if part != "C":
        return result
    last = {}
    for k, x in v:
        last[k] = x
    return r11([[k, x] for k, x in last.items()])[1]


@mutant("R11", "COUNT/INTERVAL leading zeros rejected")
def _(v):
    part, result = r11(v)
    if part == "A" and any(k in ("COUNT", "INTERVAL") and len(x) > 1 and x[0] == "0" for k, x in v):
        return INVALID
    return result


@mutant("R11", "INTERVAL 0 allowed")
def _(v):
    part, result = r11(v)
    interval = _get(v, "INTERVAL") if part == "H" else None
    if interval is not None and interval.isascii() and interval.isdigit() and int(interval) == 0:
        return r11(_replace(v, "INTERVAL", "1"))[1]
    return result


@mutant("R11", "UNTIL second 60 allowed")
def _(v):
    part, result = r11(v)
    until = _get(v, "UNTIL") if part == "J" else None
    if until is not None and until[13:15] == "60":
        return r11(_replace(v, "UNTIL", until[:13] + "59Z"))[1]
    return result


@mutant("R11", "UNTIL year 0000 allowed")
def _(v):
    part, result = r11(v)
    until = _get(v, "UNTIL") if part == "J" else None
    if until is not None and until.startswith("0000"):
        return r11(_replace(v, "UNTIL", "2000" + until[4:]))[1]
    return result


@mutant("R11", "MONTHLY ordinals limited to -5..5 (feasibility)")
def _(v):
    part, result = r11(v)
    if part == "A" and _get(v, "FREQ") == "MONTHLY" and _get(v, "BYDAY"):
        for item in _get(v, "BYDAY").split(","):
            if item[:-2] and abs(int(item[:-2])) > 5:
                return INVALID
    return result


# ------------------------------------------------------------------ R12
def _r12_rule(expiry_ok=None, host_ok=None, path_ok=None, secure_ok=None):
    def function(v):
        part, result = r12(v)
        if part is None:
            return result
        c, r = v["cookie"], v["request"]
        t = expiry_ok(c, r) if expiry_ok else part != "A"
        if not t:
            return {"value": "DoNotSend"}
        h = host_ok(c, r) if host_ok else _host(c, r)
        p = path_ok(c, r) if path_ok else _path(c["path"], r["path"])
        s = secure_ok(c, r) if secure_ok else (not c["secure"] or r["scheme"] == "HTTPS")
        return {"value": "Send" if h and p and s else "DoNotSend"}
    return function


def _host(c, r):
    return r["host"] == c["domain"] or (not c["host_only"] and r["host"].endswith("." + c["domain"]))


def _path(cp, rp):
    return cp == rp or (rp.startswith(cp) and (cp.endswith("/") or rp[len(cp)] == "/"))


def _alive(c, r):
    return not c["persistent"] or c["expiry"] > r["now"]


mutant("R12", "expiry equal to now still valid")(
    _r12_rule(expiry_ok=lambda c, r: not c["persistent"] or c["expiry"] >= r["now"]))
mutant("R12", "host-only flag ignored")(
    _r12_rule(expiry_ok=_alive, host_ok=lambda c, r: r["host"] == c["domain"] or r["host"].endswith("." + c["domain"])))
mutant("R12", "domain suffix without dot boundary")(
    _r12_rule(expiry_ok=_alive, host_ok=lambda c, r: r["host"] == c["domain"] or (not c["host_only"] and r["host"].endswith(c["domain"]))))
mutant("R12", "parent host receives subdomain cookie")(
    _r12_rule(expiry_ok=_alive, host_ok=lambda c, r: _host(c, r) or (not c["host_only"] and c["domain"].endswith("." + r["host"]))))
mutant("R12", "path prefix without slash boundary")(
    _r12_rule(expiry_ok=_alive, path_ok=lambda c, r: r["path"].startswith(c["path"])))
mutant("R12", "trailing slash in cookie path ignored")(
    _r12_rule(expiry_ok=_alive, path_ok=lambda c, r: _path(c["path"], r["path"]) or c["path"].rstrip("/") == r["path"]))
mutant("R12", "secure flag ignored")(
    _r12_rule(expiry_ok=_alive, secure_ok=lambda c, r: True))


# ------------------------------------------------------------------ R13
def _r13_rule(strong_if_match=True, ius_masked=True, ims_masked=True, put_304=False,
              ims_strict=False, ius_inclusive=False, weak_inm=True, quoted_star=False, ims_put=False):
    def function(v):
        part, result = r13(v)
        if part is None:
            return result
        etag, lm = v["etag"], v["last_modified"]

        def matches(header, weak):
            if header == "*":
                return True
            for tag in header:
                if quoted_star and tag == '"*"':
                    return True
                if (tag.removeprefix("W/") if weak else tag) == etag:
                    return True
            return False
        if "if_match" in v and not matches(v["if_match"], not strong_if_match):
            return {"value": 412}
        if ("if_match" not in v or not ius_masked) and "if_unmodified_since" in v:
            ius = v["if_unmodified_since"]
            if lm > ius or (ius_inclusive and lm == ius):
                return {"value": 412}
        read = v["method"] in ("GET", "HEAD")
        if "if_none_match" in v and matches(v["if_none_match"], weak_inm):
            return {"value": 304 if read or put_304 else 412}
        if ("if_none_match" not in v or not ims_masked) and (read or ims_put) and "if_modified_since" in v:
            ims = v["if_modified_since"]
            if lm < ims or (not ims_strict and lm == ims):
                return {"value": 304}
        return {"value": "Proceed"}
    return function


mutant("R13", "If-Match uses weak comparison")(_r13_rule(strong_if_match=False))
mutant("R13", "If-Unmodified-Since checked even with If-Match")(_r13_rule(ius_masked=False))
mutant("R13", "If-Modified-Since checked when If-None-Match misses")(_r13_rule(ims_masked=False))
mutant("R13", "PUT with matching If-None-Match returns 304")(_r13_rule(put_304=True))
mutant("R13", "If-Modified-Since equality not a hit")(_r13_rule(ims_strict=True))
mutant("R13", "If-Unmodified-Since fails at equality")(_r13_rule(ius_inclusive=True))
mutant("R13", "If-None-Match uses strong comparison")(_r13_rule(weak_inm=False))
mutant("R13", 'quoted "*" tag treated as wildcard')(_r13_rule(quoted_star=True))
mutant("R13", "If-Modified-Since applied to PUT")(_r13_rule(ims_put=True))


# ------------------------------------------------------------------ R14
def _r14_after(change):
    def function(v):
        part, result = r14(v)
        if part is None:
            return result
        replaced = change(v, part, result)
        return result if replaced is None else replaced
    return function


UNSAT = {"value": "Unsatisfiable"}
mutant("R14", "end beyond length is unsatisfiable (no clipping)")(
    _r14_after(lambda v, p, r: UNSAT if p == "G" else None))
mutant("R14", "suffix at least length is unsatisfiable")(
    _r14_after(lambda v, p, r: UNSAT if p == "J" else None))
mutant("R14", "suffix zero is invalid")(
    _r14_after(lambda v, p, r: INVALID if p == "E" else None))
mutant("R14", "reversed range unsatisfiable when L=0")(
    _r14_after(lambda v, p, r: UNSAT if p == "B" and v[0] == 0 else None))
mutant("R14", "start equal to length satisfiable")(
    _r14_after(lambda v, p, r: {"value": [v[0], v[0]]} if p == "D" and v[1].split("-")[0] == str(v[0]) else None))
mutant("R14", "open range rejected")(
    _r14_after(lambda v, p, r: INVALID if p == "H" else None))
mutant("R14", "suffix range off by one")(
    _r14_after(lambda v, p, r: {"value": [r["value"][0] + 1, r["value"][1]]} if p == "I" else None))


def _r14_leading_zeros(v, p, r):
    if p != "A":
        return None
    m = re.fullmatch(r"([0-9]*)-([0-9]*)", v[1])
    if not m or not (m[1] or m[2]):
        return None
    canon = "-".join(str(int(x)) if x else "" for x in m.groups())
    return r14([v[0], canon])[1]


mutant("R14", "leading zeros accepted (RFC 1*DIGIT)")(_r14_after(_r14_leading_zeros))
mutant("R14", "L=0 follows RFC suffix rule (positive suffix satisfiable)")(
    _r14_after(lambda v, p, r: INVALID if p == "C" and v[1].startswith("-") and v[1] != "-0" else None))


# ------------------------------------------------------------------ R15
def _r15_rule(code_ok_us=None, code_ok_ca=None, default=True, country_norm=None,
              null_absent=False, extra_forbidden=False, coerce=False):
    us = code_ok_us or (lambda c: re.fullmatch(r"[0-9]{5}(?:-[0-9]{4})?", c) is not None)
    ca = code_ok_ca or (lambda c: re.fullmatch(r"[A-Z][0-9][A-Z] [0-9][A-Z][0-9]", c) is not None)

    def function(v):
        if type(v) is not dict or "postal_code" not in v:
            return INVALID
        code = v["postal_code"]
        if coerce and type(code) in (int, float):
            code = str(code)
        if type(code) is not str:
            return INVALID
        if extra_forbidden and set(v) - {"postal_code", "country"}:
            return INVALID
        country = v.get("country", "United States" if default else None)
        if null_absent and country is None:
            country = "United States"
        if country_norm and type(country) is str:
            country = country_norm(country)
        if country is None and not default:
            return VALID if us(code) or ca(code) else INVALID
        if country == "United States":
            return VALID if us(code) else INVALID
        if country == "Canada":
            return VALID if ca(code) else INVALID
        return INVALID
    return function


mutant("R15", "absent country accepts either format")(_r15_rule(default=False))
mutant("R15", "country names case-insensitive")(
    _r15_rule(country_norm=lambda c: {"united states": "United States", "canada": "Canada"}.get(c.lower(), c)))
mutant("R15", "Canadian letters case-insensitive")(
    _r15_rule(code_ok_ca=lambda c: re.fullmatch(r"[A-Za-z][0-9][A-Za-z] [0-9][A-Za-z][0-9]", c) is not None))
mutant("R15", "Canadian space optional")(
    _r15_rule(code_ok_ca=lambda c: re.fullmatch(r"[A-Z][0-9][A-Z] ?[0-9][A-Z][0-9]", c) is not None))
mutant("R15", "ZIP+4 hyphen optional")(
    _r15_rule(code_ok_us=lambda c: re.fullmatch(r"[0-9]{5}(?:-?[0-9]{4})?", c) is not None))
mutant("R15", "Unicode digits accepted in ZIP")(
    _r15_rule(code_ok_us=lambda c: re.fullmatch(r"\d{5}(?:-\d{4})?", c) is not None))
mutant("R15", "null country treated as absent")(_r15_rule(null_absent=True))
mutant("R15", "extra properties rejected")(_r15_rule(extra_forbidden=True))
mutant("R15", "numeric postal code coerced to string")(_r15_rule(coerce=True))
mutant("R15", "trailing newline tolerated ($ semantics)")(
    _r15_rule(code_ok_us=lambda c: re.match(r"^[0-9]{5}(?:-[0-9]{4})?$", c) is not None,
              code_ok_ca=lambda c: re.match(r"^[A-Z][0-9][A-Z] [0-9][A-Z][0-9]$", c) is not None))
