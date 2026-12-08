"""Draft pilot classifiers (P01-P03) and separately written oracles.

Each classifier returns (reference_id_or_features, outcome) or (None, OUT_OF_SCOPE).
P02 returns a frozenset of feature IDs because its obligations overlap.
"""

from itertools import product
import math
import re

OUT_OF_SCOPE = {"domain": "out_of_scope"}
INVALID = {"value": "Invalid"}


# ------------------------------------------------------------------ P01
def p01(value):
    """Factorial contract: int (not bool), float, str or None."""
    if type(value) is int:
        return ("A", {"value": math.prod(range(1, value + 1))}) if value >= 0 else \
               ("B", {"exception": "ValueError"})
    if type(value) in (float, str) or value is None:
        return "C", {"exception": "TypeError"}
    return None, OUT_OF_SCOPE


def p01_oracle(value):
    # Python 3.10+ math.factorial rejects every float with TypeError.
    try:
        return {"value": math.factorial(value)}
    except (TypeError, ValueError) as error:
        return {"exception": type(error).__name__}


def p01_probes():
    yield from range(-5, 26)
    yield from (100, -(10**20))
    yield from (0.0, -0.0, 1.0, 5.0, 2.5, -3.0, 1e300, math.inf, -math.inf, math.nan)
    yield from ("", "0", "5", "-1", "abc", " 5", "5.0")
    yield None


# ------------------------------------------------------------------ P02
PRINTABLE = {chr(c) for c in range(0x20, 0x7F)}
B_IDS = tuple(f"B{i}" for i in range(1, 18))


def p02_in_domain(value):
    if type(value) is not str or not value or not value.isascii():
        return False
    for i, ch in enumerate(value):
        if ch == "\r" and value[i + 1:i + 2] != "\n":
            return False  # standalone CR is outside the contract
        if ch == "\n" and value[i - 1:i] != "\r":
            return False  # standalone LF is outside the contract
    # The contract excludes a terminal record separator: a final CRLF outside
    # any quotation, counting every double quote as opening or closing one.
    return not (value.endswith("\r\n") and value[:-2].count('"') % 2 == 0)


def _scan(text):
    """Lenient field scanner. Returns (fields, defects).

    Each field is (kind, raw, decoded) with kind 'unquoted' or 'quoted'.
    Defects are feature IDs B12-B17. The scan records a defect and recovers,
    so a string can show several defects; it is valid iff no defect is found.
    """
    fields, defects = [], set()
    i, n = 0, len(text)
    while True:
        if i < n and text[i] == '"':
            raw_start, i, out = i, i + 1, []
            closed = False
            while i < n:
                if text[i] == '"':
                    if text[i + 1:i + 2] == '"':
                        out.append('"')
                        i += 2
                        continue
                    closed, i = True, i + 1
                    break
                if text.startswith("\r\n", i):
                    out.append("\r\n")
                    i += 2
                    continue
                if text[i] not in PRINTABLE:
                    defects.add("B17")
                out.append(text[i])
                i += 1
            if not closed:
                defects.add("B13")
            trailing = []
            while i < n and text[i] != ",":
                defects.add("B14")
                trailing.append(text[i])
                i += 1
            fields.append(("quoted", text[raw_start:i], "".join(out) + "".join(trailing)))
        else:
            raw_start, out = i, []
            while i < n and text[i] != ",":
                if text.startswith("\r\n", i):
                    defects.add("B15")
                    out.append("\r\n")
                    i += 2
                    continue
                if text[i] == '"':
                    defects.add("B12")
                elif text[i] not in PRINTABLE:
                    defects.add("B16")
                out.append(text[i])
                i += 1
            fields.append(("unquoted", text[raw_start:i], "".join(out)))
        if i >= n:
            return fields, defects
        i += 1  # consume the comma; a final comma yields an empty last field
        if i == n:
            fields.append(("unquoted", "", ""))
            return fields, defects


def p02_features(text):
    """Feature IDs (B1-B17) that hold for an in-domain string."""
    fields, defects = _scan(text)
    if defects:
        return frozenset(defects)
    kinds = [kind for kind, _, _ in fields]
    raws = [raw for _, raw, _ in fields]
    found = set()
    if any(k == "unquoted" and r for k, r in zip(kinds, raws)):
        found.add("B1")
    if len(fields) >= 2:
        found.add("B2")
        if kinds[0] == "unquoted" and raws[0] == "":
            found.add("B3")
        if kinds[-1] == "unquoted" and raws[-1] == "":
            found.add("B5")
    if any(k == "unquoted" and r == "" for k, r in zip(kinds[1:-1], raws[1:-1])):
        found.add("B4")
    for kind, raw, decoded in fields:
        if kind != "quoted":
            continue
        body = raw[1:-1]
        if body == "":
            found.add("B7")
        elif "," not in body and "\r\n" not in body and '""' not in body:
            found.add("B6")
        if "," in body:
            found.add("B8")
        if "\r\n" in body:
            found.add("B9")
        if '""' in body:
            found.add("B10")
    if any(k == "unquoted" and r and (r[0] == " " or r[-1] == " ") for k, r in zip(kinds, raws)):
        found.add("B11")
    return frozenset(found)


def p02(value):
    if not p02_in_domain(value):
        return None, OUT_OF_SCOPE
    fields, defects = _scan(value)
    features = p02_features(value)
    if defects:
        return features, INVALID
    return features, {"value": [decoded for _, _, decoded in fields]}


# Separate oracle: RFC 4180 single-record grammar with the study's restrictions.
_UNQUOTED = r'[\x20\x21\x23-\x2b\x2d-\x7e]*'
_QUOTED = r'"(?:[\x20\x21\x23-\x7e]|\r\n|"")*"'
_FIELD = re.compile(rf'{_QUOTED}|{_UNQUOTED}')
_RECORD = re.compile(rf'(?:{_QUOTED}|{_UNQUOTED})(?:,(?:{_QUOTED}|{_UNQUOTED}))*')


def p02_oracle(value):
    if _RECORD.fullmatch(value) is None:
        return INVALID
    fields, pos = [], 0
    while True:
        match = _FIELD.match(value, pos)
        token = match.group(0)
        fields.append(token[1:-1].replace('""', '"') if token.startswith('"') else token)
        pos = match.end()
        if pos == len(value):
            return {"value": fields}
        pos += 1  # comma
        if pos == len(value):
            fields.append("")
            return {"value": fields}


def p02_probes():
    tokens = ("a", " ", ",", '"', "\t", "\r\n", "\x7f", "~")
    for length in range(1, 6):
        for parts in product(tokens, repeat=length):
            text = "".join(parts)
            if p02_in_domain(text):
                yield text


# ------------------------------------------------------------------ P03
ITEMS = ("Normal", "Brie", "Backstage", "Sulfuras")


def _clamp(q):
    return max(0, min(50, q))


def p03(value):
    """Decision table C01-C16 over (item, s, q)."""
    if type(value) is not list or len(value) != 3:
        return None, OUT_OF_SCOPE
    item, s, q = value
    if item not in ITEMS or type(s) is not int or type(q) is not int:
        return None, OUT_OF_SCOPE
    if item == "Sulfuras":
        return ("C16", {"value": [s, q]}) if q == 80 else (None, OUT_OF_SCOPE)
    if not 0 <= q <= 50:
        return None, OUT_OF_SCOPE
    if item == "Normal":
        if s > 0:
            part = "C01" if q == 0 else "C02"
            return part, {"value": [s - 1, _clamp(q - 1)]}
        part = "C03" if q < 2 else "C04"
        return part, {"value": [s - 1, _clamp(q - 2)]}
    if item == "Brie":
        if s > 0:
            return ("C05" if q < 50 else "C06"), {"value": [s - 1, _clamp(q + 1)]}
        return ("C07" if q <= 48 else "C08"), {"value": [s - 1, _clamp(q + 2)]}
    if s > 10:
        return ("C09" if q < 50 else "C10"), {"value": [s - 1, _clamp(q + 1)]}
    if 6 <= s <= 10:
        return ("C11" if q <= 48 else "C12"), {"value": [s - 1, _clamp(q + 2)]}
    if 1 <= s <= 5:
        return ("C13" if q <= 47 else "C14"), {"value": [s - 1, _clamp(q + 3)]}
    return "C15", {"value": [s - 1, 0]}


_NAMES = {
    "Normal": "+5 Dexterity Vest",
    "Brie": "Aged Brie",
    "Backstage": "Backstage passes to a TAFKAL80ETC concert",
    "Sulfuras": "Sulfuras, Hand of Ragnaros",
}


def p03_oracle(value):
    """Transcription of the kata's starter update_quality for one item."""
    item, sell_in, quality = value
    name = _NAMES[item]
    if name != "Aged Brie" and name != "Backstage passes to a TAFKAL80ETC concert":
        if quality > 0:
            if name != "Sulfuras, Hand of Ragnaros":
                quality = quality - 1
    else:
        if quality < 50:
            quality = quality + 1
            if name == "Backstage passes to a TAFKAL80ETC concert":
                if sell_in < 11:
                    if quality < 50:
                        quality = quality + 1
                if sell_in < 6:
                    if quality < 50:
                        quality = quality + 1
    if name != "Sulfuras, Hand of Ragnaros":
        sell_in = sell_in - 1
    if sell_in < 0:
        if name != "Aged Brie":
            if name != "Backstage passes to a TAFKAL80ETC concert":
                if quality > 0:
                    if name != "Sulfuras, Hand of Ragnaros":
                        quality = quality - 1
            else:
                quality = quality - quality
        else:
            if quality < 50:
                quality = quality + 1
    return {"value": [sell_in, quality]}


def p03_probes():
    for item, s in product(("Normal", "Brie", "Backstage"), range(-3, 14)):
        for q in range(0, 51):
            yield [item, s, q]
    for s in (-(10**12), -1, 0, 1, 10**12):
        yield ["Sulfuras", s, 80]
    for item in ("Normal", "Brie", "Backstage"):
        yield [item, 10**12, 25]
        yield [item, -(10**12), 25]
