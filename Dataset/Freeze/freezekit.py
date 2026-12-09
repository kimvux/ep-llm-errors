"""Shared definitions for the ground truth freeze: frozen file set, hashes, registers."""

import hashlib
from pathlib import Path
import re

DATASET = Path(__file__).resolve().parents[1]
REPO = DATASET.parent
GT = DATASET / "GroundTruth"
REVIEW = GT / "Review"
REPORTS = DATASET / "Reports"
FREEZE_FILE = GT / "FREEZE.md"
AI_REVIEW = REPORTS / "ai_prereview"
AI_MANIFEST = AI_REVIEW / "reviewed_files.json"
AI_DECISIONS = AI_REVIEW / "decisions.md"

MAIN_IDS = [f"R{i:02d}" for i in range(1, 16)]
PILOT_IDS = ["P01", "P02", "P03"]

REGISTERS = {
    **{r: GT / "review_decisions.md" for r in MAIN_IDS[:5]},
    **{r: GT / "review_decisions_R06_R10.md" for r in MAIN_IDS[5:10]},
    **{r: GT / "review_decisions_R11_R15.md" for r in MAIN_IDS[10:]},
    **{r: GT / "review_decisions_pilot.md" for r in PILOT_IDS},
}

# Requirements whose contract cites Python 3.14 behavior; the code checks ran on another version.
CITES_PY314 = ["P01", "R03", "R06", "R07"]
# Requirements whose separate oracle is the .NET API, run by verify_R01_R05.py through PowerShell 7.
DOTNET = ["R01", "R02"]

# Files locked by the freeze, relative to Dataset/. Run outputs, annotations and notes are not locked.
FROZEN_PATTERNS = [
    "requirements.md",
    "protocol_v0.2.md",
    "GroundTruth/*.md",
    "GroundTruth/Main/*",
    "GroundTruth/Pilot/*",
    "GroundTruth/Review/*.md",
    "Reports/ai_prereview/*",
    "ReferenceImpl/*.py",
    "ReferenceImpl/*.ps1",
    "ReferenceImpl/*.md",
    "Evaluation/*.py",
    "Evaluation/*.md",
    "Evaluation/selftest/*",
    "Runner/runkit.py",
    "Runner/run_qwen.py",
    "Runner/make_sonnet_files.py",
]
EXCLUDED = {"GroundTruth/FREEZE.md"}  # earlier FREEZE_<tag>.md files are matched by GroundTruth/*.md and stay locked

# A reference is reviewed either by the authors on a form (REVIEWED_BY_HUMAN) or by an LLM-based
# assistant whose record is in Reports/ai_prereview (REVIEWED_BY_AI). Both can be frozen.
STATUSES = ["DRAFT", "VERIFIED_BY_CODE", "REVIEWED_BY_HUMAN", "REVIEWED_BY_AI", "FROZEN"]
REVIEWED = ("REVIEWED_BY_HUMAN", "REVIEWED_BY_AI")
ROW = re.compile(r"^\| \[([PR]\d\d)\]\(([^)]*)\) \| (\w+) \|(.*)\|\s*$")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def frozen_files():
    files = set()
    for pattern in FROZEN_PATTERNS:
        for p in DATASET.glob(pattern):
            rel = p.relative_to(DATASET).as_posix()
            if p.is_file() and "__pycache__" not in rel and rel not in EXCLUDED:
                files.add(rel)
    return sorted(files)


def register_rows():
    """Return {id: {"register": path, "doc": link, "status": str, "pending": text}}."""
    rows = {}
    for rid, path in REGISTERS.items():
        for line in path.read_text(encoding="utf-8").splitlines():
            m = ROW.match(line)
            if m and m.group(1) == rid:
                cells = [c.strip() for c in m.group(4).split(" | ")]
                rows[rid] = {"register": path, "doc": m.group(2), "status": m.group(3), "pending": cells[-1]}
    missing = [r for r in REGISTERS if r not in rows]
    if missing:
        raise SystemExit(f"register rows not found: {missing}")
    return rows


def set_status(rid, new):
    """Change the Status cell of one requirement in its register."""
    assert new in STATUSES
    path = REGISTERS[rid]
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(r"^(\| \[" + rid + r"\]\([^)]*\) \| )(\w+)( \|)", re.M)
    text, n = pattern.subn(lambda m: m.group(1) + new + m.group(3), text)
    if n != 1:
        raise SystemExit(f"{rid}: status cell not found in {path.name}")
    path.write_text(text, encoding="utf-8", newline="\n")


def next_version(path):
    """Next decision-log version after the last row, e.g. 0.2a -> 0.3."""
    versions = re.findall(r"^\| (\d+)\.(\d+)[a-z]? \| \d{4}-\d{2}-\d{2} \|", path.read_text(encoding="utf-8"), re.M)
    major, minor = max((int(a), int(b)) for a, b in versions)
    return f"{major}.{minor + 1}"


def append_log(path, date, affected, decision):
    """Append a row to the decision log, the last table of the register."""
    text = path.read_text(encoding="utf-8").rstrip("\n")
    header = [l for l in text.splitlines() if l.startswith("| Version | Date |")][-1]
    version = next_version(path)
    if header.count("|") == 4:  # Version | Date | Decision record
        row = f"| {version} | {date} | {affected}: {decision} |"
    else:  # Version | Date | Affected IDs | Decision
        row = f"| {version} | {date} | {affected} | {decision} |"
    path.write_text(text + "\n" + row + "\n", encoding="utf-8", newline="\n")
