"""Build the AI draft annotations of the nine pilot runs (annotator 'claude-draft').

Inputs: extracted/<run>.json (verbatim table cells plus oracle results) and the
judgments recorded below. Every generated partition was read against the contract
and the v0.2 reference; the coverage maps name the correct generated partitions
whose union covers each reference obligation. This is a draft for independent
reviewers, not an independent annotation: its author also drafted the references.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "claude-draft"

P01_COVER = {
    "P01_R01": {"P01-A": ["EP-V01", "EP-V02"], "P01-B": ["EP-I01"],
                "P01-C": ["EP-I02", "EP-I03", "EP-I04", "EP-I05", "EP-I06"]},
    "P01_R02": {"P01-A": ["EP01", "EP02"], "P01-B": ["EP03"], "P01-C": ["EP04", "EP05", "EP06", "EP07"]},
    "P01_R03": {"P01-A": ["EP01", "EP02"], "P01-B": ["EP03"],
                "P01-C": ["EP04", "EP05", "EP06", "EP07", "EP08", "EP09"]},
}
P02_COVER = {
    "P02_R01": {"B1": ["V01", "V12"], "B2": ["V02", "V14"], "B3": ["V03"], "B4": ["V05"], "B5": ["V04"],
                "B6": ["V08", "V13"], "B7": ["V07"], "B8": ["V09"], "B9": ["V11"], "B10": ["V10"],
                "B11": ["V12"], "B12": ["I01", "I06"], "B13": ["I02"], "B14": ["I03", "I04", "I05"],
                "B15": ["I07"], "B16": ["I08"], "B17": ["I09"]},
    "P02_R02": {"B1": ["V01", "V02"], "B2": ["V09", "V10", "V11"], "B3": ["V12"], "B4": ["V13"], "B5": ["V14"],
                "B6": ["V04", "V08"], "B7": ["V03"], "B8": ["V05"], "B9": ["V07"], "B10": ["V06"],
                "B11": ["V02"], "B12": ["I01", "I05", "II03"], "B13": ["I02"], "B14": ["I03", "I04"],
                "B15": ["I06"], "B16": ["I07"], "B17": ["I08"]},
    "P02_R03": {"B1": ["V01", "V12"], "B2": ["V02", "VI01"], "B3": ["V03"], "B4": ["V04"], "B5": ["V05"],
                "B6": ["V07", "V13"], "B7": ["V08"], "B8": ["V09"], "B9": ["V11"], "B10": ["V10"],
                "B11": ["V12"], "B12": ["I01", "I08"], "B13": ["I02"], "B14": ["I03", "I04"],
                "B15": ["I05"], "B16": ["I06"], "B17": ["I07"]},
}

DEVIATIONS = {
    "P01": "Protocol deviation: the Stage 1 prompt contains the source URL (protocol says send the contract only).",
    "P01_R01": "Response cites docs.python.org with utm_source=chatgpt.com and shows a favicon: evidence of web tool use.",
    "P01_R02": "Response cites docs.python.org with utm_source=chatgpt.com: evidence of web tool use.",
    "P01_R03": "Stage 2 response is headed 'LLM Response 1'; the Stage 2 prompt is present and the response is complete.",
}

P02_EDGE = (
    "Edge for review (feature reading vs strict union): no generated region covers a closing quote followed by a "
    "nonprintable non-CRLF character with no later comma (e.g. '\"abc\"\\t'); this is treated as a combination of "
    "B14 with the nonprintable dimension and not counted under the non-Cartesian feature rule. A strict union "
    "reading would make B14 partial."
)
P02_B2_EDGE = (
    " Likewise no multi-field region claims records whose fields are all nonempty quoted (e.g. '\"a\",\"b\"'); "
    "treated as a field-type combination, B2 counted full. A strict union reading would make B2 partial."
)


def cover_map(run, requirement):
    if requirement == "P01":
        return P01_COVER[run]
    if requirement == "P02":
        return {f"P02-{k}": v for k, v in P02_COVER[run].items()}
    # P03: the generated partitions match C01-C16 one to one, in order.
    return None


def short(text, limit=220):
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[:limit] + "…"


def build(extracted):
    run, req = extracted["run"], extracted["requirement"]
    parts = extracted["partitions"]
    ids = [p["id"] for p in parts]
    cover = cover_map(run, req)
    if cover is None:
        cover = {f"P03-C{i:02d}": [pid] for i, pid in enumerate(ids, 1)}
    notes = [DEVIATIONS[k] for k in (req, run) if k in DEVIATIONS]
    if req == "P02":
        notes.append(P02_EDGE + (P02_B2_EDGE if run in ("P02_R01", "P02_R03") else ""))
    notes.append("All generated partitions judged correct against the contract; every test input lies in its "
                 "claimed region and its expected result equals the oracle for the actual input.")
    obligations = sorted(cover, key=lambda o: (o.split("-")[1][0], int(o.split("-")[1][1:] or 0)))
    annotation = {
        "schema_version": "0.1",
        "run_id": run,
        "requirement_id": req,
        "phase": "pilot",
        "annotator": "claude-draft",
        "source_file": extracted["source"],
        "eligibility": {"eligible": True, "reason": None, "stage1": "complete", "stage2": "complete"},
        "reference_coverage": [
            {"obligation": o, "coverage": "full", "covered_by": cover[o], "gap": "",
             "evidence": "Union of " + ", ".join(cover[o])}
            for o in obligations
        ],
        "generated_partitions": [
            {"id": p["id"], "duplicate_of": None, "assessment": "correct",
             "evidence": short(f"{p['condition']} -> {p['behavior']}"), "rationale": ""}
            for p in parts
        ],
        "tests": [],
        "notes": " ".join(notes),
    }
    for t in extracted["tests"]:
        assert t["partition"] in ids, (run, t["partition"])
        assert t["in_domain"] and t["expected_matches_oracle"], (run, t["partition"])
        ref = t["reference"]
        covers = [f"{req}-{r}" for r in ref] if isinstance(ref, list) else [f"{req}-{ref}"]
        annotation["tests"].append({
            "id": f"{t['partition']}-T", "duplicate_of": None, "linked_partition": t["partition"],
            "input": short(" | ".join(t["row"][1:-1])), "expected": short(t["row"][-1]),
            "oracle_result": json.dumps(t["oracle"], ensure_ascii=True),
            "input_assessment": "valid", "expected_assessment": "correct",
            "covers_obligations": covers, "evidence": "Input satisfies the claimed condition; oracle agrees.",
            "rationale": "",
        })
    return annotation


def main():
    OUT.mkdir(exist_ok=True)
    for path in sorted((HERE / "extracted").glob("P0*_R0*.json")):
        annotation = build(json.loads(path.read_text(encoding="utf-8")))
        (OUT / path.name).write_text(json.dumps(annotation, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print("wrote", OUT / path.name)


if __name__ == "__main__":
    main()
