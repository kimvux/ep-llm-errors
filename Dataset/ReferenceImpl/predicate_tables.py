"""The Ground Truth partition tables (R01-R15), re-encoded row by row.

Each row is written from the "Predicate within the domain" and "Required
behavior" columns of ``GroundTruth/Main/Rxx.md`` as an independent Boolean
function plus a behavior function. The encodings deliberately avoid the
if-chains of the reference classifiers. ``check_predicate_tables.py`` then
checks, on fixtures, probes and fuzz inputs, that exactly one row holds, that
the row's behavior equals the separate oracle, that the row ID equals the
classifier's ID, and that every row is reached.

``RAW_FAILURES`` holds, for first-failure tables, each failure condition on its
own (without "and no earlier failure"). Each must imply rejection by itself;
this checks that the priority order only assigns IDs and never hides a valid
input.
"""

import calendar
from decimal import Decimal
from fractions import Fraction
import re

VALID = {"value": "Valid"}
INVALID = {"value": "Invalid"}
CANON = re.compile(r"0|[1-9][0-9]*")  # [0-9] is ASCII-only in Python re


def const(outcome):
    return lambda x: outcome


def first_failure(failures, valid_letter="A", valid_outcome=VALID, fail_outcome=INVALID):
    """Rows for a table whose row k means F_k and no earlier F_j; A means no F."""
    rows = {}
    letters = list(failures)
    for k, letter in enumerate(letters):
        earlier = [failures[j] for j in letters[:k]]
        rows[letter] = (
            (lambda f, e: lambda x: f(x) and not any(g(x) for g in e))(failures[letter], earlier),
            const(fail_outcome),
        )
    rows[valid_letter] = (lambda x: not any(f(x) for f in failures.values()), const(valid_outcome))
    return rows


TABLES, RAW_FAILURES = {}, {}

# ------------------------------------------------------------------ R01
W = {chr(c) for c in (0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x20, 0x2000)}
TABLES["R01"] = {
    "A": (lambda s: s is None, const({"value": True})),
    "B": (lambda s: isinstance(s, str) and len(s) == 0, const({"value": True})),
    "C": (lambda s: isinstance(s, str) and len(s) > 0 and all(c in W for c in s), const({"value": True})),
    "D": (lambda s: isinstance(s, str) and len(s) > 0 and any(c not in W for c in s), const({"value": False})),
}

# ------------------------------------------------------------------ R02
TABLES["R02"] = {
    "A": (lambda t: t[1] > t[2], const({"exception": "ArgumentException"})),
    "B": (lambda t: t[1] <= t[2] and t[0] < t[1], lambda t: {"value": t[1]}),
    "C": (lambda t: t[1] <= t[0] <= t[2], lambda t: {"value": t[0]}),
    "D": (lambda t: t[1] <= t[2] and t[0] > t[2], lambda t: {"value": t[2]}),
}


# ------------------------------------------------------------------ R03
def _r03_even(a):
    s = sorted(a)
    k = len(s) // 2
    return {"value": Fraction(s[k - 1] + s[k], 2)}


TABLES["R03"] = {
    "A": (lambda a: len(a) == 0, const({"exception": "StatisticsError"})),
    "B": (lambda a: len(a) % 2 == 1, lambda a: {"value": sorted(a)[len(a) // 2]}),
    "C": (lambda a: len(a) >= 2 and len(a) % 2 == 0, _r03_even),
}


# ------------------------------------------------------------------ R04
def _r04_s(x):
    parts = x.split(".")
    return len(parts) == 3 and all(parts)


def _r04_d(x):
    return all(c in "0123456789" for c in x.replace(".", ""))


def _r04_z(x):
    return any(len(p) > 1 and p[0] == "0" for p in x.split("."))


TABLES["R04"] = {
    "A": (lambda x: _r04_s(x) and _r04_d(x) and not _r04_z(x), const(VALID)),
    "B": (lambda x: not _r04_s(x), const(INVALID)),
    "C": (lambda x: _r04_s(x) and not _r04_d(x), const(INVALID)),
    "D": (lambda x: _r04_s(x) and _r04_d(x) and _r04_z(x), const(INVALID)),
}
RAW_FAILURES["R04"] = {"B": lambda x: not _r04_s(x), "C": lambda x: not _r04_d(x),
                       "D": lambda x: _r04_s(x) and _r04_z(x)}

# ------------------------------------------------------------------ R05
# A is the full grammar; B-F follow the scan described in R05.md.
R05_GRAMMAR = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
DIG = "0123456789"


def _r05_scan(x):
    """Return the first failing step ('B'..'F') per the documented scan, or None."""
    i = 1 if x.startswith("-") else 0
    if i >= len(x) or x[i] not in DIG:
        return "B"
    if x[i] == "0" and i + 1 < len(x) and x[i + 1] in DIG:
        return "C"
    m = re.compile(r"0|[1-9][0-9]*").match(x, i)
    i = m.end()
    if x[i:i + 1] == ".":
        m = re.compile(r"[0-9]+").match(x, i + 1)
        if not m:
            return "D"
        i = m.end()
    if x[i:i + 1] in ("e", "E"):
        j = i + 1 + (x[i + 1:i + 2] in ("+", "-"))
        m = re.compile(r"[0-9]+").match(x, j)
        if not m:
            return "E"
        i = m.end()
    return "F" if i != len(x) else None


TABLES["R05"] = {"A": (lambda x: R05_GRAMMAR.fullmatch(x) is not None, const(VALID))}
for _letter in "BCDEF":
    TABLES["R05"][_letter] = ((lambda L: lambda x: _r05_scan(x) == L)(_letter), const(INVALID))


# ------------------------------------------------------------------ R06
def _r06_ym(t):
    return 1 <= t[0] <= 9999 and 1 <= t[1] <= 12


def _r06_len(t):
    return calendar.monthrange(t[0], t[1])[1]


TABLES["R06"] = {
    "A": (lambda t: not 1 <= t[0] <= 9999, const(INVALID)),
    "B": (lambda t: 1 <= t[0] <= 9999 and not 1 <= t[1] <= 12, const(INVALID)),
    "C": (lambda t: _r06_ym(t) and t[2] < 1, const(INVALID)),
    "D": (lambda t: _r06_ym(t) and _r06_len(t) == 31 and 1 <= t[2] <= 31, const(VALID)),
    "E": (lambda t: _r06_ym(t) and _r06_len(t) == 30 and 1 <= t[2] <= 30, const(VALID)),
    "F": (lambda t: _r06_ym(t) and t[1] == 2 and not calendar.isleap(t[0]) and 1 <= t[2] <= 28, const(VALID)),
    "G": (lambda t: _r06_ym(t) and t[1] == 2 and calendar.isleap(t[0]) and 1 <= t[2] <= 29, const(VALID)),
    "H": (lambda t: _r06_ym(t) and t[2] > _r06_len(t), const(INVALID)),
}


# ------------------------------------------------------------------ R07
def _r07_parts(x):
    address, _, prefix = x.partition("/")
    return address.split("."), prefix


def _r07_shape(x):
    return x.count("/") == 1 and len(_r07_parts(x)[0]) == 4


def _r07_octets_canon(x):
    return all(CANON.fullmatch(o) for o in _r07_parts(x)[0])


def _r07_octets_range(x):
    return all(int(o) <= 255 for o in _r07_parts(x)[0])


def _r07_prefix_canon(x):
    return CANON.fullmatch(_r07_parts(x)[1]) is not None


def _r07_ok(x):
    return (_r07_shape(x) and _r07_octets_canon(x) and _r07_octets_range(x)
            and _r07_prefix_canon(x) and int(_r07_parts(x)[1]) <= 32)


def _r07_host_bits_zero(x):
    octets, prefix = _r07_parts(x)
    n = 0
    for o in octets:
        n = (n << 8) | int(o)
    host_mask = (1 << (32 - int(prefix))) - 1
    return n & host_mask == 0


TABLES["R07"] = {
    "A": (lambda x: _r07_ok(x) and _r07_host_bits_zero(x), const(VALID)),
    "B": (lambda x: not _r07_shape(x), const(INVALID)),
    "C": (lambda x: _r07_shape(x) and not _r07_octets_canon(x), const(INVALID)),
    "D": (lambda x: _r07_shape(x) and _r07_octets_canon(x) and not _r07_octets_range(x), const(INVALID)),
    "E": (lambda x: _r07_shape(x) and _r07_octets_canon(x) and _r07_octets_range(x)
          and not _r07_prefix_canon(x), const(INVALID)),
    "F": (lambda x: _r07_shape(x) and _r07_octets_canon(x) and _r07_octets_range(x)
          and _r07_prefix_canon(x) and int(_r07_parts(x)[1]) > 32, const(INVALID)),
    "G": (lambda x: _r07_ok(x) and not _r07_host_bits_zero(x), const(INVALID)),
}
RAW_FAILURES["R07"] = {
    "B": lambda x: x.count("/") != 1 or len(_r07_parts(x)[0]) != 4,
    "C": lambda x: x.count("/") == 1 and any(not CANON.fullmatch(o) for o in _r07_parts(x)[0]),
    "D": lambda x: x.count("/") == 1 and any(CANON.fullmatch(o) and int(o) > 255 for o in _r07_parts(x)[0]),
    "E": lambda x: x.count("/") == 1 and not _r07_prefix_canon(x),
    "F": lambda x: x.count("/") == 1 and _r07_prefix_canon(x) and int(_r07_parts(x)[1]) > 32,
}


# ------------------------------------------------------------------ R08
def _r08_n(x):
    return type(x) in (int, Decimal)


def _r08_m(x):
    # Exact rational arithmetic: Fraction(Decimal) is lossless at any length.
    return (Fraction(x) / Fraction(5, 2)).denominator == 1


TABLES["R08"] = {
    "A": (lambda x: _r08_n(x) and 0 <= x < 100 and _r08_m(x), const(VALID)),
    "B": (lambda x: not _r08_n(x), const(INVALID)),
    "C": (lambda x: _r08_n(x) and x < 0, const(INVALID)),
    "D": (lambda x: _r08_n(x) and x >= 100, const(INVALID)),
    "E": (lambda x: _r08_n(x) and 0 <= x < 100 and not _r08_m(x), const(INVALID)),
}

# ------------------------------------------------------------------ R09
R09_TEXT = re.compile(r"(-?)([0-9]+)(?:\.([0-9]+))?(?:[eE]([+-]?[0-9]+))?")


def _r09_value(x):
    """Exact value as Fraction, or a ('huge'|'tiny', sign) marker beyond |exp| 10**4."""
    sign, whole, frac, exp = R09_TEXT.fullmatch(x["value"]).groups()
    digits = int(whole + (frac or ""))
    exponent = int(exp or 0) - len(frac or "")
    if digits == 0:
        return Fraction(0)
    if exponent > 10**4:
        return ("huge", sign)
    if exponent < -10**4:
        return ("tiny", sign)
    value = Fraction(digits) * Fraction(10) ** exponent
    return -value if sign else value


def _r09_cmp(x, test):
    v = _r09_value(x)
    if isinstance(v, tuple):
        kind, sign = v
        # huge: |x| > 100; tiny: 0 < |x| < 1 (never a multiple of 10).
        stand_in = {"huge": Fraction(1000), "tiny": Fraction(1, 1000)}[kind]
        return test(-stand_in if sign else stand_in)
    return test(v)


def _r09_num(x):
    return x.get("state") == "numeric"


TABLES["R09"] = {
    "A": (lambda x: _r09_num(x) and _r09_cmp(x, lambda v: 0 <= v <= 100 and v % 10 == 0), const(VALID)),
    "B": (lambda x: x.get("state") == "empty", const(INVALID)),
    "C": (lambda x: x.get("state") == "badInput", const(INVALID)),
    "D": (lambda x: _r09_num(x) and _r09_cmp(x, lambda v: v < 0), const(INVALID)),
    "E": (lambda x: _r09_num(x) and _r09_cmp(x, lambda v: v > 100), const(INVALID)),
    "F": (lambda x: _r09_num(x) and _r09_cmp(x, lambda v: 0 <= v <= 100 and v % 10 != 0), const(INVALID)),
}


# ------------------------------------------------------------------ R10
def _r10_parse(s):
    s = s.split("+", 1)[0]
    core, _, pre = s.partition("-")
    return [int(c) for c in core.split(".")], (pre.split(".") if pre else None)


def _sgn(a, b):
    return (a > b) - (a < b)


def _r10_first_diff(pair):
    (ca, pa), (cb, pb) = map(_r10_parse, pair)
    if pa is None or pb is None:
        return None
    for a, b in zip(pa, pb):
        if a != b:
            return a, b
    return None


def _num(i):
    return i.isdigit()


def _r10_cores(pair):
    return [_r10_parse(v)[0] for v in pair]


def _r10_pres(pair):
    return [_r10_parse(v)[1] for v in pair]


def _r10_core_diff(pair, k):
    a, b = _r10_cores(pair)
    return a[:k] == b[:k] and a[k] != b[k]


def _r10_both_pre_diff(pair, kind):
    if _r10_cores(pair)[0] != _r10_cores(pair)[1]:
        return False
    d = _r10_first_diff(pair)
    if d is None:
        return False
    a, b = d
    return {"num": _num(a) and _num(b), "mixed": _num(a) != _num(b),
            "alpha": not _num(a) and not _num(b)}[kind]


def _r10_e(pair):
    a, b = _r10_first_diff(pair)
    return {"value": _sgn(int(a), int(b))}


def _r10_g(pair):
    a, b = _r10_first_diff(pair)
    return {"value": _sgn(a.encode("ascii"), b.encode("ascii"))}


def _r10_h_pred(pair):
    a, b = _r10_pres(pair)
    return (_r10_cores(pair)[0] == _r10_cores(pair)[1] and a is not None and b is not None
            and _r10_first_diff(pair) is None and len(a) != len(b))


def _r10_i_pred(pair):
    a, b = _r10_pres(pair)
    return _r10_cores(pair)[0] == _r10_cores(pair)[1] and a == b


TABLES["R10"] = {
    "A": (lambda p: _r10_core_diff(p, 0), lambda p: {"value": _sgn(*(c[0] for c in _r10_cores(p)))}),
    "B": (lambda p: _r10_core_diff(p, 1), lambda p: {"value": _sgn(*(c[1] for c in _r10_cores(p)))}),
    "C": (lambda p: _r10_core_diff(p, 2), lambda p: {"value": _sgn(*(c[2] for c in _r10_cores(p)))}),
    "D": (lambda p: _r10_cores(p)[0] == _r10_cores(p)[1]
          and (_r10_pres(p)[0] is None) != (_r10_pres(p)[1] is None),
          lambda p: {"value": -1 if _r10_pres(p)[0] is not None else 1}),
    "E": (lambda p: _r10_both_pre_diff(p, "num"), _r10_e),
    "F": (lambda p: _r10_both_pre_diff(p, "mixed"),
          lambda p: {"value": -1 if _num(_r10_first_diff(p)[0]) else 1}),
    "G": (lambda p: _r10_both_pre_diff(p, "alpha"), _r10_g),
    "H": (_r10_h_pred, lambda p: {"value": _sgn(*(len(x) for x in _r10_pres(p)))}),
    "I": (_r10_i_pred, const({"value": 0})),
}

# ------------------------------------------------------------------ R11
R11_KEYS = {"FREQ", "COUNT", "UNTIL", "INTERVAL", "BYMONTH", "BYMONTHDAY", "BYDAY"}
R11_FREQ = {"DAILY", "WEEKLY", "MONTHLY", "YEARLY"}
R11_DAY = re.compile(r"(?:(-?)([1-9][0-9]*))?(MO|TU|WE|TH|FR|SA|SU)")


def _vals(rule, key):
    return [v for k, v in rule if k == key]


def _has(rule, key):
    return any(k == key for k, _ in rule)


def _freq(rule):
    values = _vals(rule, "FREQ")
    return values[0] if values else None


def _pos32(text):
    return re.fullmatch(r"[0-9]+", text) is not None and 1 <= int(text) <= 2**31 - 1


def _until_date_ok(text):
    y, mo, d = int(text[0:4]), int(text[4:6]), int(text[6:8])
    hh, mi, ss = int(text[9:11]), int(text[11:13]), int(text[13:15])
    return (1 <= y <= 9999 and 1 <= mo <= 12 and 1 <= d <= calendar.monthrange(y, mo)[1]
            and hh <= 23 and mi <= 59 and ss <= 59)


def _list_ok(text, pattern, lo, hi):
    items = text.split(",")
    return all(re.fullmatch(pattern, i) and lo <= int(i) <= hi for i in items)


def _byday_ok(text):
    for item in text.split(","):
        m = R11_DAY.fullmatch(item)
        if not m or (m.group(2) and int(m.group(2)) > 53):
            return False
    return True


R11_F = {
    "B": lambda r: any(k not in R11_KEYS for k, _ in r),
    "C": lambda r: len({k for k, _ in r}) != len(r),
    "D": lambda r: not _has(r, "FREQ"),
    "E": lambda r: any(v not in R11_FREQ for v in _vals(r, "FREQ")),
    "F": lambda r: _has(r, "COUNT") and _has(r, "UNTIL"),
    "G": lambda r: any(not _pos32(v) for v in _vals(r, "COUNT")),
    "H": lambda r: any(not _pos32(v) for v in _vals(r, "INTERVAL")),
    "I": lambda r: any(re.fullmatch(r"[0-9]{8}T[0-9]{6}Z", v) is None for v in _vals(r, "UNTIL")),
    "J": lambda r: any(re.fullmatch(r"[0-9]{8}T[0-9]{6}Z", v) and not _until_date_ok(v)
                       for v in _vals(r, "UNTIL")),
    "K": lambda r: any(not _list_ok(v, r"[1-9][0-9]*", 1, 12) for v in _vals(r, "BYMONTH")),
    "L": lambda r: any(not _list_ok(v, r"-?[1-9][0-9]*", -31, 31) for v in _vals(r, "BYMONTHDAY")),
    "M": lambda r: _freq(r) == "WEEKLY" and any(_list_ok(v, r"-?[1-9][0-9]*", -31, 31)
                                                for v in _vals(r, "BYMONTHDAY")),
    "N": lambda r: any(not _byday_ok(v) for v in _vals(r, "BYDAY")),
    "O": lambda r: _freq(r) in ("DAILY", "WEEKLY") and any(
        _byday_ok(v) and any(R11_DAY.fullmatch(i).group(2) for i in v.split(","))
        for v in _vals(r, "BYDAY")),
}
TABLES["R11"] = first_failure(R11_F)
RAW_FAILURES["R11"] = R11_F


# ------------------------------------------------------------------ R12
def _t(x):
    c, r = x["cookie"], x["request"]
    return not c["persistent"] or c["expiry"] > r["now"]


def _h(x):
    c, r = x["cookie"], x["request"]
    return r["host"] == c["domain"] or (not c["host_only"] and r["host"].endswith("." + c["domain"]))


def _p(x):
    cp, rp = x["cookie"]["path"], x["request"]["path"]
    return cp == rp or (len(cp) < len(rp) and rp.startswith(cp) and (cp.endswith("/") or rp[len(cp)] == "/"))


def _s(x):
    return not x["cookie"]["secure"] or x["request"]["scheme"] == "HTTPS"


DNS = {"value": "DoNotSend"}
TABLES["R12"] = {
    "A": (lambda x: not _t(x), const(DNS)),
    "B": (lambda x: _t(x) and not _h(x), const(DNS)),
    "C": (lambda x: _t(x) and _h(x) and not _p(x), const(DNS)),
    "D": (lambda x: _t(x) and _h(x) and _p(x) and not _s(x), const(DNS)),
    "E": (lambda x: _t(x) and _h(x) and _p(x) and _s(x), const({"value": "Send"})),
}
RAW_FAILURES["R12"] = {"A": lambda x: not _t(x), "B": lambda x: not _h(x),
                       "C": lambda x: not _p(x), "D": lambda x: not _s(x)}


# ------------------------------------------------------------------ R13
def _strong_hit(header, etag):
    return header == "*" or any(not t.startswith("W/") and t == etag for t in header)


def _weak_hit(header, etag):
    return header == "*" or any(t.removeprefix("W/") == etag.removeprefix("W/") for t in header)


def _m(x):
    return "if_match" in x and not _strong_hit(x["if_match"], x["etag"])


def _u(x):
    return ("if_match" not in x and "if_unmodified_since" in x
            and x["last_modified"] > x["if_unmodified_since"])


def _n(x):
    return "if_none_match" in x and _weak_hit(x["if_none_match"], x["etag"])


def _r(x):
    return x["method"] in ("GET", "HEAD")


def _i(x):
    return ("if_none_match" not in x and _r(x) and "if_modified_since" in x
            and x["last_modified"] <= x["if_modified_since"])


TABLES["R13"] = {
    "A": (_m, const({"value": 412})),
    "B": (lambda x: not _m(x) and _u(x), const({"value": 412})),
    "C": (lambda x: not _m(x) and not _u(x) and _n(x) and _r(x), const({"value": 304})),
    "D": (lambda x: not _m(x) and not _u(x) and _n(x) and not _r(x), const({"value": 412})),
    "E": (lambda x: not _m(x) and not _u(x) and not _n(x) and _i(x), const({"value": 304})),
    "F": (lambda x: not _m(x) and not _u(x) and not _n(x) and not _i(x), const({"value": "Proceed"})),
}

# ------------------------------------------------------------------ R14
N = r"(0|[1-9][0-9]*)"
R14_CLOSED, R14_OPEN, R14_SUFFIX = (re.compile(N + "-" + N), re.compile(N + "-"), re.compile("-" + N))


def _r14(x):
    """(shape, start, end/suffix) or None when not well formed."""
    L, c = x
    for shape, pattern in (("closed", R14_CLOSED), ("open", R14_OPEN), ("suffix", R14_SUFFIX)):
        m = pattern.fullmatch(c)
        if m:
            nums = [int(g) for g in m.groups()]
            return (shape, *nums)
    return None


def _valid_token(x):
    t = _r14(x)
    return t is not None and not (t[0] == "closed" and t[2] < t[1])


def _shape(x, *shapes):
    t = _r14(x)
    return t is not None and t[0] in shapes and _valid_token(x)


UNS = {"value": "Unsatisfiable"}
TABLES["R14"] = {
    "A": (lambda x: _r14(x) is None, const(INVALID)),
    "B": (lambda x: _r14(x) is not None and _r14(x)[0] == "closed" and _r14(x)[2] < _r14(x)[1], const(INVALID)),
    "C": (lambda x: _valid_token(x) and x[0] == 0, const(UNS)),
    "D": (lambda x: _shape(x, "closed", "open") and x[0] > 0 and _r14(x)[1] >= x[0], const(UNS)),
    "E": (lambda x: _shape(x, "suffix") and x[0] > 0 and _r14(x)[1] == 0, const(UNS)),
    "F": (lambda x: _shape(x, "closed") and x[0] > 0 and _r14(x)[1] <= _r14(x)[2] < x[0],
          lambda x: {"value": [_r14(x)[1], _r14(x)[2]]}),
    "G": (lambda x: _shape(x, "closed") and x[0] > 0 and _r14(x)[1] < x[0] <= _r14(x)[2],
          lambda x: {"value": [_r14(x)[1], x[0] - 1]}),
    "H": (lambda x: _shape(x, "open") and x[0] > 0 and _r14(x)[1] < x[0],
          lambda x: {"value": [_r14(x)[1], x[0] - 1]}),
    "I": (lambda x: _shape(x, "suffix") and x[0] > 0 and 0 < _r14(x)[1] < x[0],
          lambda x: {"value": [x[0] - _r14(x)[1], x[0] - 1]}),
    "J": (lambda x: _shape(x, "suffix") and x[0] > 0 and _r14(x)[1] >= x[0],
          lambda x: {"value": [0, x[0] - 1]}),
}

# ------------------------------------------------------------------ R15
US = re.compile(r"[0-9]{5}(?:-[0-9]{4})?")
CA = re.compile(r"[A-Z][0-9][A-Z] [0-9][A-Z][0-9]")


def _obj_code(x):
    return type(x) is dict and type(x.get("postal_code", None)) is str and "postal_code" in x


def _route(x, country):
    if not _obj_code(x):
        return False
    if country is None:
        return "country" not in x
    return "country" in x and x["country"] == country and type(x["country"]) is str


TABLES["R15"] = {
    "A": (lambda x: type(x) is not dict, const(INVALID)),
    "B": (lambda x: type(x) is dict and "postal_code" not in x, const(INVALID)),
    "C": (lambda x: type(x) is dict and "postal_code" in x and type(x["postal_code"]) is not str, const(INVALID)),
    "D": (lambda x: _obj_code(x) and "country" in x
          and not (type(x["country"]) is str and x["country"] in ("United States", "Canada")), const(INVALID)),
    "E": (lambda x: _route(x, None) and US.fullmatch(x["postal_code"]) is not None, const(VALID)),
    "F": (lambda x: _route(x, None) and US.fullmatch(x["postal_code"]) is None, const(INVALID)),
    "G": (lambda x: _route(x, "United States") and US.fullmatch(x["postal_code"]) is not None, const(VALID)),
    "H": (lambda x: _route(x, "United States") and US.fullmatch(x["postal_code"]) is None, const(INVALID)),
    "I": (lambda x: _route(x, "Canada") and CA.fullmatch(x["postal_code"]) is not None, const(VALID)),
    "J": (lambda x: _route(x, "Canada") and CA.fullmatch(x["postal_code"]) is None, const(INVALID)),
}
