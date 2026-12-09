"""Shared pieces for the Main and format-check runs.

Prompts are read from protocol_v0.2.md and contracts from requirements.md, so the text
that runners paste by hand and the text that run_qwen.py sends are the same.
"""

from pathlib import Path
import re

DATASET = Path(__file__).resolve().parents[1]
REPO = DATASET.parent
RESULT = DATASET / "Result"
PROTOCOL = DATASET / "protocol_v0.2.md"
REQUIREMENTS = DATASET / "requirements.md"
PROMPT_VERSION = "protocol v0.2"

PILOT_IDS = ["P01", "P02", "P03"]
MAIN_IDS = [f"R{i:02d}" for i in range(1, 16)]
RUNS = [1, 2, 3]

MODELS = {
    "sonnet": {
        "code": "S",
        "title": "Claude Sonnet 5.5",
        "interface": "claude.ai (web, Free plan)",
    },
    "qwen": {
        "code": "Q",
        "title": "qwen3.5:4b",
        "interface": "Ollama API (local)",
    },
}

PLACEHOLDER = "["  # header values and responses still to be filled start with "["
RESPONSE_PLACEHOLDER = "[Dán nguyên văn"


def _read(path):
    return path.read_text(encoding="utf-8")


def load_prompts():
    """Return (stage1_instruction, stage2_prompt) exactly as written in the protocol."""
    text = _read(PROTOCOL)
    blocks = {}
    for stage in ("Stage 1", "Stage 2"):
        m = re.search(r"\*\*" + stage + r"\*\*\s*```text\n(.*?)\n```", text, re.S)
        if not m:
            raise SystemExit(f"{stage} prompt block not found in {PROTOCOL.name}")
        blocks[stage] = m.group(1)
    lines = blocks["Stage 1"].split("\n")
    placeholder = [l for l in lines if l.startswith("[Append the exact requirement contract")]
    if len(placeholder) != 1 or lines[-1] != placeholder[0]:
        raise SystemExit("Stage 1 block must end with the contract placeholder line")
    return "\n".join(lines[:-1]), blocks["Stage 2"]


def load_contracts():
    """Return {id: (name, contract, version)}; the contract stops before its Source sentence."""
    text = _read(REQUIREMENTS)
    version = re.search(r"Requirement Dataset v(\d+\.\d+)", text).group(1)
    body = text.split("\n## Change log")[0]
    out = {}
    for m in re.finditer(r"^### ([PR]\d\d) — (.+?)\n(.+?)(?=\n\n|\n#|\Z)", body, re.M | re.S):
        rid, name, para = m.group(1), m.group(2).strip(), m.group(3).strip()
        if para.count("Source:") != 1:
            raise SystemExit(f"{rid}: expected exactly one Source sentence")
        contract = para[: para.index("Source:")].rstrip()
        out[rid] = (name, contract, version)
    missing = [r for r in PILOT_IDS + MAIN_IDS if r not in out]
    if missing:
        raise SystemExit(f"contracts not found: {missing}")
    return out


def stage1_prompt(instruction, contract):
    return instruction + "\n" + contract


def phase_of(req):
    return "main" if req.startswith("R") else "formatcheck"


def run_id(req, model, run):
    code = MODELS[model]["code"]
    return f"{req}-{code}-{run}" if phase_of(req) == "main" else f"{req}-{code}-F"


def result_path(req, model, run, root=RESULT):
    folder = "Main" if phase_of(req) == "main" else "FormatCheck"
    n = run if phase_of(req) == "main" else 1
    return root / folder / model / f"{req}_Run{n:02d}.md"


def fence(text):
    return "```text\n" + text + "\n```"


def render(header, req_name, contract, prompt1, response1, prompt2, response2, notes, title):
    """Build a run file. header and notes are lists of (key, value)."""
    parts = [
        f"# {title}",
        "",
        "## Experiment Information",
        "",
        *[f"- {k}: {v}" for k, v in header],
        "",
        "## Requirement Specification",
        "",
        fence(contract),
        "",
        "---",
        "",
        "## Stage 1: Equivalence Partition Identification",
        "",
        "### Prompt 1",
        "",
        fence(prompt1),
        "",
        "### LLM Response 1",
        "",
        response1.strip("\n"),
        "",
        "---",
        "",
        "## Stage 2: Test Case Generation",
        "",
        "### Prompt 2",
        "",
        fence(prompt2),
        "",
        "### LLM Response 2",
        "",
        response2.strip("\n"),
        "",
        "---",
        "",
        "## Notes",
        "",
        *[f"- {k}: {v}" for k, v in notes],
        "",
    ]
    return "\n".join(parts)


def parse_header(text):
    """Return the '- Key: value' pairs of the Experiment Information section."""
    m = re.search(r"## Experiment Information\n(.*?)\n## ", text, re.S)
    fields = {}
    if m:
        for line in m.group(1).splitlines():
            kv = re.match(r"- ([^:]+): ?(.*)$", line)
            if kv:
                fields[kv.group(1).strip()] = kv.group(2).strip()
    return fields


def responses_filled(text):
    return RESPONSE_PLACEHOLDER not in text


def filled(value):
    return bool(value) and not value.startswith(PLACEHOLDER)
