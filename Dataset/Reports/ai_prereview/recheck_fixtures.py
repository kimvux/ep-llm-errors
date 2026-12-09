"""AI pre-review: independent recomputation of every in-scope fixture.

Written by an AI assistant (Claude) from the contract text in requirements.md only.
It does not import the project's oracles or verifiers. It is NOT part of the human
review and does not change any review form or register status.

Run from the repository root:  python Dataset/Reports/ai_prereview/recheck_fixtures.py
"""
import json, math, re, sys
from fractions import Fraction
from pathlib import Path

DATASET = Path(__file__).resolve().parents[2]
GT = DATASET / "GroundTruth"
CANON = r"(?:0|[1-9][0-9]*)"


class Raw(str):
    """A JSON number kept as its literal text."""


def exact(text):
    """Exact value of a JSON-number literal: Fraction, or ('tiny'|'huge', sign) for extreme exponents."""
    m = re.fullmatch(r"(-?)([0-9]+)(?:\.([0-9]+))?(?:[eE]([+-]?[0-9]+))?", text)
    if not m:
        raise ValueError(text)
    sign = -1 if m.group(1) else 1
    digits = m.group(2) + (m.group(3) or "")
    mant = int(digits)
    exp = int(m.group(4) or 0) - len(m.group(3) or "")
    if mant == 0:
        return Fraction(0)
    if exp > 50:
        return ("huge", sign)
    if exp < -(len(digits) + 50):
        return ("tiny", sign)
    return sign * mant * Fraction(10) ** exp


def month_len(y, m):
    if m in (4, 6, 9, 11):
        return 30
    if m == 2:
        return 29 if (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)) else 28
    return 31


def r01(s):
    return s is None or all(c in " \t\n\x0b\x0c\r " for c in s)


def r02(a):
    v, lo, hi = a
    if lo > hi:
        raise Exc("ArgumentException")
    return lo if v < lo else hi if v > hi else v


class Exc(Exception):
    pass


def r03(a):
    if not a:
        raise Exc("StatisticsError")
    s = sorted(a)
    n = len(s)
    return Fraction(s[n // 2]) if n % 2 else Fraction(s[n // 2 - 1] + s[n // 2], 2)


def vi(ok):
    return "Valid" if ok else "Invalid"


def r04(s):
    return vi(re.fullmatch(rf"{CANON}\.{CANON}\.{CANON}", s) is not None)


def r05(s):
    return vi(re.fullmatch(rf"-?{CANON}(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?", s) is not None)


def r06(a):
    y, m, d = a
    return vi(1 <= y <= 9999 and 1 <= m <= 12 and 1 <= d <= month_len(y, m))


def r07(s):
    parts = s.split("/")
    if len(parts) != 2:
        return "Invalid"
    octs = parts[0].split(".")
    if len(octs) != 4 or not all(re.fullmatch(CANON, o) for o in octs):
        return "Invalid"
    if any(int(o) > 255 for o in octs) or not re.fullmatch(CANON, parts[1]) or int(parts[1]) > 32:
        return "Invalid"
    n = 0
    for o in octs:
        n = n * 256 + int(o)
    return vi(n % (2 ** (32 - int(parts[1]))) == 0)


def r08(x):
    if not isinstance(x, Raw):
        return "Invalid"
    v = exact(x)
    if isinstance(v, tuple):
        return "Invalid"  # tiny nonzero (negative, or not a multiple) or huge
    return vi(0 <= v < 100 and (v / Fraction(5, 2)).denominator == 1)


def r09(x):
    if x["state"] != "numeric":
        return "Invalid"
    v = exact(x["value"])
    if isinstance(v, tuple):
        return "Invalid"
    return vi(0 <= v <= 100 and (v / 10).denominator == 1)


def r10(a):
    def key(s):
        s = s.split("+", 1)[0]
        core, _, pre = s.partition("-")
        return [int(c) for c in core.split(".")], (pre.split(".") if pre else None)

    def cmp(x, y):
        return (x > y) - (x < y)

    (ca, pa), (cb, pb) = key(a[0]), key(a[1])
    if ca != cb:
        return cmp(ca, cb)
    if pa is None or pb is None:
        return cmp(pa is None, pb is None)
    for x, y in zip(pa, pb):
        if x == y:
            continue
        nx, ny = x.isdigit(), y.isdigit()
        if nx and ny:
            return cmp(int(x), int(y))
        if nx != ny:
            return -1 if nx else 1
        return cmp(x, y)
    return cmp(len(pa), len(pb))


def r11(pairs):
    keys = [k for k, _ in pairs]
    allowed = {"FREQ", "COUNT", "UNTIL", "INTERVAL", "BYMONTH", "BYMONTHDAY", "BYDAY"}
    if any(k not in allowed for k in keys) or len(set(keys)) != len(keys):
        return "Invalid"
    d = dict(pairs)
    if d.get("FREQ") not in ("DAILY", "WEEKLY", "MONTHLY", "YEARLY"):
        return "Invalid"
    if "COUNT" in d and "UNTIL" in d:
        return "Invalid"
    for k in ("COUNT", "INTERVAL"):
        if k in d and not (re.fullmatch("[0-9]+", d[k]) and 1 <= int(d[k]) <= 2147483647):
            return "Invalid"
    if "UNTIL" in d:
        m = re.fullmatch("([0-9]{4})([0-9]{2})([0-9]{2})T([0-9]{2})([0-9]{2})([0-9]{2})Z", d["UNTIL"])
        if not m:
            return "Invalid"
        y, mo, da, h, mi, se = map(int, m.groups())
        if not (1 <= y <= 9999 and 1 <= mo <= 12 and 1 <= da <= month_len(y, mo) and h <= 23 and mi <= 59 and se <= 59):
            return "Invalid"
    if "BYMONTH" in d:
        for e in d["BYMONTH"].split(","):
            if not (re.fullmatch(CANON, e) and 1 <= int(e) <= 12):
                return "Invalid"
    if "BYMONTHDAY" in d:
        for e in d["BYMONTHDAY"].split(","):
            if not (re.fullmatch("-?[1-9][0-9]*", e) and abs(int(e)) <= 31):
                return "Invalid"
        if d["FREQ"] == "WEEKLY":
            return "Invalid"
    if "BYDAY" in d:
        for e in d["BYDAY"].split(","):
            m = re.fullmatch("(-?[1-9][0-9]*)?(?:MO|TU|WE|TH|FR|SA|SU)", e)
            if not m:
                return "Invalid"
            if m.group(1):
                if abs(int(m.group(1))) > 53 or d["FREQ"] not in ("MONTHLY", "YEARLY"):
                    return "Invalid"
    return "Valid"


def r12(x):
    c, r = x["cookie"], x["request"]
    if c["persistent"] and c["expiry"] <= r["now"]:
        return "DoNotSend"
    if not (r["host"] == c["domain"] or (not c["host_only"] and r["host"].endswith("." + c["domain"]))):
        return "DoNotSend"
    cp, rp = c["path"], r["path"]
    if not (cp == rp or (rp.startswith(cp) and (cp.endswith("/") or rp[len(cp)] == "/"))):
        return "DoNotSend"
    if c["secure"] and r["scheme"] != "HTTPS":
        return "DoNotSend"
    return "Send"


def r13(x):
    def split(t):
        return (True, t[2:]) if t.startswith("W/") else (False, t)

    etag, lm, safe = x["etag"], x["last_modified"], x["method"] in ("GET", "HEAD")
    if "if_match" in x:
        im = x["if_match"]
        if not (im == "*" or any(split(t) == (False, etag) for t in im)):
            return 412
    elif "if_unmodified_since" in x and lm > x["if_unmodified_since"]:
        return 412
    if "if_none_match" in x:
        inm = x["if_none_match"]
        if inm == "*" or any(split(t)[1] == etag for t in inm):
            return 304 if safe else 412
    elif safe and "if_modified_since" in x and lm <= x["if_modified_since"]:
        return 304
    return "Proceed"


def r14(a):
    L, c = a
    m = re.fullmatch(rf"({CANON})?-({CANON})?", c)
    if not m or (m.group(1) is None and m.group(2) is None):
        return "Invalid"
    start, end = m.group(1), m.group(2)
    if start is not None and end is not None and int(end) < int(start):
        return "Invalid"
    if L == 0:
        return "Unsatisfiable"
    if start is None:
        s = int(end)
        return "Unsatisfiable" if s == 0 else [max(0, L - s), L - 1]
    if int(start) >= L:
        return "Unsatisfiable"
    return [int(start), L - 1 if end is None else min(int(end), L - 1)]


def r15(x):
    if not isinstance(x, dict) or not isinstance(x.get("postal_code"), str):
        return "Invalid"
    country = x.get("country", "United States") if "country" in x else "United States"
    pc = x["postal_code"]
    if country == "United States":
        return vi(re.fullmatch("[0-9]{5}(?:-[0-9]{4})?", pc) is not None)
    if country == "Canada":
        return vi(re.fullmatch("[A-Z][0-9][A-Z] [0-9][A-Z][0-9]", pc) is not None)
    return "Invalid"


def p01(x):
    if isinstance(x, int) and not isinstance(x, bool):
        if x < 0:
            raise Exc("ValueError")
        return math.factorial(x)
    raise Exc("TypeError")


def p02(s):
    def printable(c):
        return " " <= c <= "~"

    i, n, out = 0, len(s), []
    while True:
        if s[i:i + 1] == '"':
            i += 1
            buf = ""
            while True:
                if i >= n:
                    return "Invalid"
                if s[i] == '"':
                    if s[i + 1:i + 2] == '"':
                        buf += '"'
                        i += 2
                        continue
                    i += 1
                    break
                if s[i:i + 2] == "\r\n":
                    buf += "\r\n"
                    i += 2
                elif printable(s[i]):
                    buf += s[i]
                    i += 1
                else:
                    return "Invalid"
        else:
            buf = ""
            while i < n and s[i] != ",":
                if s[i] == '"' or not printable(s[i]):
                    return "Invalid"
                buf += s[i]
                i += 1
        out.append(buf)
        if i == n:
            return out
        if s[i] != ",":
            return "Invalid"
        i += 1


def p03(a):
    item, s, q = a
    if item == "Sulfuras":
        return [s, q]
    if item == "Normal":
        q -= 1 if s > 0 else 2
    elif item == "Brie":
        q += 1 if s > 0 else 2
    else:
        q = 0 if s <= 0 else q + (1 if s > 10 else 2 if s >= 6 else 3)
    return [s - 1, max(0, min(50, q))]


IMPL = dict(R01=r01, R02=r02, R03=r03, R04=r04, R05=r05, R06=r06, R07=r07, R08=r08, R09=r09, R10=r10,
            R11=r11, R12=r12, R13=r13, R14=r14, R15=r15, P01=p01, P02=p02, P03=p03)
FILES = {"Main/cases_R01_R05.json": "Main", "Main/cases_R06_R10.json": "Main",
         "Main/cases_R11_R15.json": "Main", "Pilot/cases_P01_P03.json": "Pilot"}


def md_rows(path):
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| ([RP]\d\d-T\d+) \| (.+?) \| `(.*)` \| `(.*)` \|\s*$", line)
        if m:
            rows[m.group(1)] = (m.group(2), m.group(3), m.group(4))
    return rows


def main():
    bad = 0
    print(f"{'ID':4} {'fixtures':>8} {'in-scope':>8} {'recomputed OK':>13} {'out_of_scope':>12} {'md=json':>8}")
    for rel, sub in FILES.items():
        text = (GT / rel).read_text(encoding="utf-8")
        data = json.loads(text)["requirements"]
        raw = json.loads(text, parse_float=Raw, parse_int=Raw)["requirements"]
        for rid, cases in data.items():
            rows = md_rows(GT / sub / f"{rid}.md")
            ok = oos = same = 0
            for case, rawcase in zip(cases, raw[rid]):
                cid, exp = case["id"], case["expected"]
                part = case.get("partition", case.get("features"))
                part_txt = ", ".join(part) if isinstance(part, list) else ("out_of_scope" if part is None else str(part))
                row = rows.get(cid)
                if row and json.loads(row[1]) == case["input"] and json.loads(row[2]) == exp and \
                        row[0].replace("Out of scope", "out_of_scope").lower() == part_txt.lower():
                    same += 1
                else:
                    print(f"  md/json differ: {cid}: md={row} json partition={part_txt}")
                    bad += 1
                if exp.get("domain") == "out_of_scope":
                    oos += 1
                    continue
                arg = rawcase["input"] if rid == "R08" else case["input"]
                try:
                    got = {"value": IMPL[rid](arg)}
                except Exc as e:
                    got = {"exception": str(e)}
                want = exp
                if rid == "R03" and "value" in exp:
                    want = {"value": Fraction(str(exp["value"]))}
                if got == want:
                    ok += 1
                else:
                    print(f"  MISMATCH {cid}: recomputed {got}, fixture expects {exp}")
                    bad += 1
            print(f"{rid:4} {len(cases):8} {len(cases) - oos:8} {ok:13} {oos:12} {same:8}")
    print("ALL MATCH" if not bad else f"{bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
