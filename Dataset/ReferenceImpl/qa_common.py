"""Shared registry, fixtures, probes and fuzz inputs for the Ground Truth QA checks.

Used by ``mutation_test.py`` and ``check_predicate_tables.py``. Nothing here
changes the reference behavior; it only collects inputs and reference outcomes.
"""

from decimal import Decimal
import json
from pathlib import Path
import random
import sys

import oracles
from verify_R01_R05 import bounded_inputs, grammar_probes
from verify_R06_R10 import REQUIREMENTS as MEDIUM, read_json
from verify_R11_R15 import REQUIREMENTS as COMPLEX
from oracles_R10 import r10_fixed_probes

# R10 and R14 probes contain 5,000-digit numbers.
sys.set_int_max_str_digits(0)

MAIN = Path(__file__).resolve().parents[1] / "GroundTruth" / "Main"
OUT_OF_SCOPE = {"domain": "out_of_scope"}
FUZZ_PER_REQUIREMENT = 20_000
FUZZ_SEED = 20261126


# ---------------------------------------------------------------- oracles
# R01 and R02 are verified against .NET by verify_R01_R05.py (needs pwsh 7).
# These Python oracles are written from the .NET documentation so that the
# QA checks also run without .NET.

_R01_WHITESPACE = frozenset(map(chr, (0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x20, 0x2000)))


def r01_python_oracle(value):
    return {"value": value is None or all(ch in _R01_WHITESPACE for ch in value)}


def r02_python_oracle(value):
    v, lo, hi = value
    if lo > hi:
        return {"exception": "ArgumentException"}
    return {"value": min(max(v, lo), hi)}


def _simple_probes(requirement):
    def probes():
        yield from bounded_inputs()[requirement]
        for name, value, _ in grammar_probes():
            if name == requirement:
                yield value
    return probes


def _r10_probes():
    yield from MEDIUM["R10"][3]()
    for value, _ in r10_fixed_probes():
        yield value


SIMPLE = {
    "R01": ("ABCD", oracles.r01, r01_python_oracle),
    "R02": ("ABCD", oracles.r02, r02_python_oracle),
    "R03": ("ABC", oracles.r03, oracles.median_api),
    "R04": ("ABCD", oracles.r04, oracles.semver_core_grammar),
    "R05": ("ABCDEF", oracles.r05, oracles.json_number_decoder),
}

REGISTRY = {}
for _req, (_letters, _classifier, _oracle) in SIMPLE.items():
    REGISTRY[_req] = {
        "letters": _letters, "classifier": _classifier, "oracle": _oracle,
        "probes": _simple_probes(_req), "fixture_file": "cases_R01_R05.json",
    }
for _req, (_letters, _classifier, _oracle, _probes) in MEDIUM.items():
    REGISTRY[_req] = {
        "letters": _letters, "classifier": _classifier, "oracle": _oracle,
        "probes": _r10_probes if _req == "R10" else _probes,
        "fixture_file": "cases_R06_R10.json",
    }
for _req, (_letters, _classifier, _oracle, _probes) in COMPLEX.items():
    REGISTRY[_req] = {
        "letters": _letters, "classifier": _classifier, "oracle": _oracle,
        "probes": _probes, "fixture_file": "cases_R11_R15.json",
    }


# ---------------------------------------------------------------- fixtures

_FIXTURE_CACHE = {}


def fixtures(requirement):
    """Return the fixture records of one requirement, decoded like its verifier."""
    name = REGISTRY[requirement]["fixture_file"]
    if name not in _FIXTURE_CACHE:
        text = (MAIN / name).read_text(encoding="utf-8")
        # R01-R05 fixtures are read with plain JSON, the later batches with Decimal.
        _FIXTURE_CACHE[name] = json.loads(text) if name == "cases_R01_R05.json" else read_json(text)
    return _FIXTURE_CACHE[name]["requirements"][requirement]


def same_outcome(left, right):
    """Outcome equality that also distinguishes True from 1 and 1 from 1.0 types where relevant."""
    if type(left) is not dict or type(right) is not dict or left.keys() != right.keys():
        return False
    for key in left:
        a, b = left[key], right[key]
        if isinstance(a, bool) != isinstance(b, bool):
            return False
        if a != b:
            return False
    return True


# ---------------------------------------------------------------- fuzzing

_EXTRA_CHARS = " -.0129aAeEzZ+,/:\n\t\" ​١"


class _Pools:
    def __init__(self, seeds):
        self.atoms, self.strings, self.chars = [], [], set(_EXTRA_CHARS)
        self.key_values, self.elements = {}, []
        for seed in seeds:
            self._walk(seed)
        self.chars = sorted(self.chars)

    def _walk(self, value):
        if isinstance(value, dict):
            for key, item in value.items():
                self.key_values.setdefault(key, []).append(item)
                self._walk(item)
        elif isinstance(value, list):
            for item in value:
                self.elements.append(item)
                self._walk(item)
        else:
            self.atoms.append(value)
            if type(value) is str and len(value) < 200:
                self.strings.append(value)
                self.chars.update(value)


def _mutate_str(text, rng, pools):
    for _ in range(rng.randint(1, 3)):
        op = rng.randrange(6)
        pos = rng.randint(0, len(text))
        if op == 0:
            text = text[:pos] + rng.choice(pools.chars) + text[pos:]
        elif op == 1 and text:
            pos = min(pos, len(text) - 1)
            text = text[:pos] + text[pos + 1:]
        elif op == 2 and text:
            pos = min(pos, len(text) - 1)
            text = text[:pos] + rng.choice(pools.chars) + text[pos + 1:]
        elif op == 3 and text:
            a, b = sorted((rng.randint(0, len(text)), rng.randint(0, len(text))))
            text = text[:b] + text[a:b] + text[b:]
        elif op == 4 and pools.strings:
            other = rng.choice(pools.strings)
            text = text[:pos] + other[rng.randint(0, len(other)):]
        else:
            text = text[:pos]
    return text


def _mutate_number(value, rng, pools):
    if type(value) is int:
        op = rng.randrange(5)
        if op == 0:
            return value + rng.randint(-3, 3)
        if op == 1:
            return value * rng.choice((-1, 2, 10))
        if op == 2:
            return rng.choice((0, 1, -1, 2**31 - 1, -(2**31), 2**31, 10**6, 10**6 + 1))
        if op == 3:
            return value // rng.choice((2, 10)) if value else 1
        return rng.choice([a for a in pools.atoms if type(a) is int] or [0])
    step = rng.choice((Decimal("0.01"), Decimal("0.1"), Decimal("1"), Decimal("2.5"),
                       Decimal("1e-20"), Decimal("10")))
    op = rng.randrange(4)
    if op == 0:
        return value + step
    if op == 1:
        return value - step
    if op == 2:
        return -value
    return value * rng.choice((Decimal(2), Decimal(10), Decimal("0.5")))


def _mutate(value, rng, pools, depth=0):
    if rng.random() < 0.04 and pools.atoms:
        return rng.choice(pools.atoms)
    if type(value) is str:
        return _mutate_str(value, rng, pools)
    if type(value) in (int, Decimal):
        try:
            return _mutate_number(value, rng, pools)
        except ArithmeticError:  # Decimal overflow at extreme exponents
            return value
    if type(value) is list:
        items = list(value)
        op = rng.randrange(5)
        if op == 0 and items:
            i = rng.randrange(len(items))
            items[i] = _mutate(items[i], rng, pools, depth + 1)
        elif op == 1 and items:
            del items[rng.randrange(len(items))]
        elif op == 2 and items:
            items.insert(rng.randint(0, len(items)), rng.choice(items))
        elif op == 3 and len(items) > 1:
            i, j = rng.sample(range(len(items)), 2)
            items[i], items[j] = items[j], items[i]
        elif pools.elements:
            items.insert(rng.randint(0, len(items)), rng.choice(pools.elements))
        return items
    if type(value) is dict:
        result = dict(value)
        op = rng.randrange(3)
        if op == 0 and result:
            key = rng.choice(list(result))
            result[key] = _mutate(result[key], rng, pools, depth + 1)
        elif op == 1 and result:
            del result[rng.choice(list(result))]
        elif pools.key_values:
            key = rng.choice(list(pools.key_values))
            result[key] = rng.choice(pools.key_values[key])
        return result
    return rng.choice(pools.atoms) if pools.atoms else value


def classify(requirement, value):
    """Return (part, outcome) or ('<crash>', repr(error))."""
    try:
        return REGISTRY[requirement]["classifier"](value)
    except Exception as error:  # noqa: BLE001 - a crash is itself a finding
        return "<crash>", f"{type(error).__name__}: {error}"


def fuzz_inputs(requirement, count=FUZZ_PER_REQUIREMENT, seed=FUZZ_SEED):
    """Deterministic mutation-based fuzz inputs. Returns (in_domain, crashes)."""
    rng = random.Random(f"{seed}-{requirement}")
    seeds = [case["input"] for case in fixtures(requirement)]
    probe_list = list(REGISTRY[requirement]["probes"]())
    seeds += rng.sample(probe_list, min(2000, len(probe_list)))
    pools = _Pools(seeds)
    in_domain, crashes, seen = [], [], set()
    attempts = 0
    while len(in_domain) < count and attempts < count * 20:
        attempts += 1
        value = rng.choice(seeds)
        for _ in range(rng.randint(1, 3)):
            value = _mutate(value, rng, pools)
        key = repr(value)
        if key in seen:
            continue
        seen.add(key)
        part, _ = classify(requirement, value)
        if part == "<crash>":
            crashes.append(value)
        elif part is not None:
            in_domain.append(value)
    return in_domain, crashes


def short(value, limit=160):
    text = json.dumps(value, ensure_ascii=True, default=str) if not isinstance(value, Decimal) else str(value)
    return text if len(text) <= limit else text[:limit] + f"... ({len(text)} chars)"
