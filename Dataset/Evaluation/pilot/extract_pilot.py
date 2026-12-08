"""Extract Stage 1 partitions and Stage 2 tests from the raw pilot records.

Writes Evaluation/pilot/extracted/<run>.json with the verbatim table cells, the
parsed test input, the model's expected result, and the oracle result for the
actual input. Raw files under Result/Pilot are read only.
"""

import ast
import json
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
DATASET = HERE.parents[1]
sys.path.insert(0, str(DATASET / "ReferenceImpl"))
import oracles_pilot as o  # noqa: E402

RAW = DATASET / "Result" / "Pilot"
OUT = HERE / "extracted"
CLASSIFIERS = {"P01": (o.p01, o.p01_oracle), "P02": (o.p02, o.p02_oracle), "P03": (o.p03, o.p03_oracle)}


def split_stages(text):
    stage2 = text.index("## Stage 2")
    s1 = text[text.index("### LLM Response 1"):stage2]
    rest = text[stage2:]
    # P01_Run03 labels its Stage 2 response "LLM Response 1"; take the response after the prompt.
    m = re.search(r"### LLM Response \d", rest)
    return s1, rest[m.start():]


def tables(section):
    """Yield (header, rows) for each Markdown table; cells stripped."""
    lines = section.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            header = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            rows, i = [], i + 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            yield header, rows
        else:
            i += 1


def unticked(cell):
    m = re.fullmatch(r"`(.*)`", cell.strip())
    return m.group(1) if m else cell.strip()


def parse_input(req, cell):
    text = unticked(cell)
    if req == "P01":
        m = re.fullmatch(r"float\('(-?inf|nan)'\)", text)
        if m:
            return float(m.group(1))
        return ast.literal_eval(text)
    if req == "P02":
        return ast.literal_eval(text)
    return text  # P03 inputs are parsed from the row cells by parse_p03


def parse_expected(req, cell):
    text = cell.strip()
    if req == "P01":
        if "ValueError" in text:
            return {"exception": "ValueError"}
        if "TypeError" in text:
            return {"exception": "TypeError"}
        m = re.search(r"`(-?\d+)`", text)
        return {"value": int(m.group(1))} if m else {"unparsed": text}
    if req == "P02":
        if "Invalid" in text:
            return {"value": "Invalid"}
        return {"value": ast.literal_eval(unticked(text))}
    return {"unparsed": text}


ITEM_WORDS = {"normal": "Normal", "brie": "Brie", "aged brie": "Brie", "backstage": "Backstage",
              "backstage pass": "Backstage", "backstage passes": "Backstage", "sulfuras": "Sulfuras"}


def parse_p03(header, row):
    """Return (input [item, s, q], expected {'value': [s', q']}) from a P03 test row."""
    cells = dict(zip([h.lower() for h in header], row))
    joined = " | ".join(row[1:])
    item = None
    for word, label in sorted(ITEM_WORDS.items(), key=lambda kv: -len(kv[0])):
        if re.search(rf"\b{word}\b", joined, re.I):
            item = label
            break
    nums = [int(n) for n in re.findall(r"-?\d+", joined)]
    return item, nums, cells


def extract(path):
    req = path.stem[:3]
    text = path.read_text(encoding="utf-8")
    s1, s2 = split_stages(text)
    partitions, tests = [], []
    for header, rows in tables(s1):
        if not re.fullmatch(r"partition\s*id", header[0].lower().strip("* ")):
            continue
        cond_col = next(i for i, h in enumerate(header) if "condition" in h.lower())
        beh_col = next(i for i, h in enumerate(header) if "behavior" in h.lower() or "behaviour" in h.lower())
        for row in rows:
            partitions.append({"id": row[0].strip("*` "), "condition": row[cond_col], "behavior": row[beh_col],
                               "row": row})
    classifier, oracle = CLASSIFIERS[req]
    for header, rows in tables(s2):
        if not re.fullmatch(r"partition\s*id", header[0].lower().strip("* ")):
            continue
        for row in rows:
            record = {"partition": row[0].strip("*` "), "row": row, "header": header}
            if req in ("P01", "P02"):
                value = parse_input(req, row[1])
                record["input"] = value
                record["expected"] = parse_expected(req, row[-1])
            else:
                item, nums, _ = parse_p03(header, [c.replace("−", "-") for c in row])
                record["input"] = [item, nums[0], nums[1]] if item and len(nums) == 4 else None
                record["expected"] = {"value": nums[2:4]} if len(nums) == 4 else {"unparsed": row}
            tests.append(record)
    return req, partitions, tests


def jsonable(value):
    if isinstance(value, float) and not math.isfinite(value):
        return {"float": repr(value)}
    return value


def main():
    OUT.mkdir(exist_ok=True)
    for path in sorted(RAW.glob("P0[1-3]_Run0[1-3].md")):
        req, partitions, tests = extract(path)
        classifier, oracle = CLASSIFIERS[req]
        for t in tests:
            if "input" in t:
                part, _ = classifier(t["input"])
                t["in_domain"] = part is not None
                t["reference"] = sorted(part) if isinstance(part, frozenset) else part
                t["oracle"] = oracle(t["input"]) if part is not None else None
                t["expected_matches_oracle"] = t["oracle"] == t["expected"] if part is not None else None
                t["input"] = jsonable(t["input"])
        run = path.stem.replace("_Run", "_R")
        (OUT / f"{run}.json").write_text(json.dumps(
            {"run": run, "source": f"Dataset/Result/Pilot/{path.name}", "requirement": req,
             "partitions": partitions, "tests": tests}, indent=1, ensure_ascii=True), encoding="utf-8")
        mism = [t["partition"] for t in tests if t.get("expected_matches_oracle") is False]
        print(f"{run}: {len(partitions)} partitions, {len(tests)} tests, expected!=oracle: {mism}")


if __name__ == "__main__":
    main()
