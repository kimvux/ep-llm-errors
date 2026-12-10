"""Blind the Main runs for annotation, and unblind the adjudicated annotations afterwards.

Usage (from the repository root):
  python Dataset/Evaluation/blind.py make --key "D:/somewhere/outside/the/repo/blinding_key_main.csv"
  python Dataset/Evaluation/blind.py add  --key ...   # blind Main runs finished after the first make
  python Dataset/Evaluation/blind.py status
  python Dataset/Evaluation/blind.py unblind --key ...

make  copies every finished Main run (Status ok, both responses present) of both models to
      Evaluation/main/blinded/<code>.md with a random code. The copy keeps the requirement, the
      contract and the two responses, and drops the header (model, interface, run ID, runner,
      times, token counts) and the notes. It also writes an empty annotation template per code
      for each annotator in Evaluation/main/<annotator>/<code>.json.
      The key (code -> run ID, model, source file) is written only to --key, which must be outside
      the repository; the manifest in the repository records the key's SHA-256.
unblind  checks the key against that hash, copies the key into the repository, and writes each
      adjudicated annotation (Evaluation/main/adjudicated/<code>.json) to
      Evaluation/main/final/<model>/<run_id>.json with the real run ID and source file, so that
      ep_metrics.py can report each model separately.
"""

import argparse
import csv
from datetime import date
import hashlib
import json
from pathlib import Path
import random
import re
import sys
import types

HERE = Path(__file__).resolve().parent
DATASET = HERE.parent
REPO = DATASET.parent
MAIN_RESULT = DATASET / "Result" / "Main"
OUT = HERE / "main"
BLINDED = OUT / "blinded"
MANIFEST = BLINDED / "manifest.json"
MODELS = ["sonnet", "qwen"]
ALPHABET = "ACDEFGHJKMNPQRTUVWXY34679"  # no look-alike characters
KEY_FIELDS = ["code", "run_id", "model", "source_file", "source_sha256"]

sys.path.insert(0, str(HERE))
import ep_metrics  # noqa: E402


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return sha256_bytes(Path(path).read_bytes())


def header(text):
    m = re.search(r"## Experiment Information\n(.*?)\n## ", text, re.S)
    return dict(re.findall(r"^- ([^:]+): ?(.*)$", m.group(1), re.M)) if m else {}


def responses(text):
    """Return (stage 1 response, stage 2 response) from a run file made by the run kit."""
    s1 = text.split("### LLM Response 1\n", 1)[1]
    s1 = s1.rsplit("\n---\n\n## Stage 2: Test Case Generation", 1)[0]
    s2 = text.split("### LLM Response 2\n", 1)[1]
    s2 = s2.rsplit("\n---\n\n## Notes", 1)[0]
    return s1.strip("\n"), s2.strip("\n")


def contract(text):
    m = re.search(r"## Requirement Specification\n\n```text\n(.*?)\n```", text, re.S)
    return m.group(1) if m else ""


def finished_runs():
    """Yield (model, path, header) for Main runs that can be annotated; report the others."""
    skipped = []
    for model in MODELS:
        for path in sorted((MAIN_RESULT / model).glob("R[0-9][0-9]_Run0[1-3].md")):
            text = path.read_text(encoding="utf-8")
            h = header(text)
            status = h.get("Status", "")
            if status.strip().lower() != "ok" or "[Dán nguyên văn" in text:
                skipped.append(f"{model}/{path.stem}")
                continue
            yield model, path, h
    if skipped:
        print(f"not finished or not ok, skipped: {len(skipped)} ({', '.join(skipped[:3])}{', ...' if len(skipped) > 3 else ''})")


def check_key_location(key):
    key = Path(key).resolve()
    try:
        key.relative_to(REPO)
    except ValueError:
        return key
    sys.exit("The key must be stored outside the repository, so that annotators cannot read it.")


def read_key(key):
    with open(key, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_key(key, rows):
    with open(key, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=KEY_FIELDS)
        w.writeheader()
        w.writerows(rows)


def blinded_text(code, req, name, contract_text, r1, r2):
    return "\n".join([
        f"# Blinded run {code}",
        "",
        f"- Code: {code}",
        f"- Requirement: {req} — {name}",
        f"- Reference: [GroundTruth/Main/{req}.md](../../../GroundTruth/Main/{req}.md)",
        "",
        "The prompts are the same for every run (protocol v0.2, Stage 1 and Stage 2). "
        "The model, run ID and settings are hidden.",
        "",
        "## Contract",
        "",
        "```text",
        contract_text,
        "```",
        "",
        "## Stage 1 response",
        "",
        r1,
        "",
        "## Stage 2 response",
        "",
        r2,
        "",
    ])


def blind(runs, existing_codes, annotators):
    rng = random.SystemRandom()
    runs = list(runs)
    rng.shuffle(runs)
    rows, entries = [], []
    for model, path, h in runs:
        code = None
        while code is None or code in existing_codes:
            code = "".join(rng.choice(ALPHABET) for _ in range(4))
        existing_codes.add(code)
        text = path.read_text(encoding="utf-8")
        req = h["Requirement ID"]
        r1, r2 = responses(text)
        out = BLINDED / f"{code}.md"
        out.write_text(blinded_text(code, req, h.get("Requirement Name", ""), contract(text), r1, r2),
                       encoding="utf-8", newline="\n")
        rows.append({"code": code, "run_id": h["Run ID"], "model": model,
                     "source_file": path.relative_to(REPO).as_posix(), "source_sha256": sha256_file(path)})
        entries.append({"code": code, "requirement_id": req, "blinded_sha256": sha256_file(out)})
        for annotator in annotators:
            template = OUT / annotator / f"{code}.json"
            if not template.exists():
                args = types.SimpleNamespace(requirement=req, run=code, phase="main", annotator=annotator,
                                             source=out.relative_to(REPO).as_posix(), out=str(template), force=False)
                ep_metrics.cmd_init(args, ep_metrics.load_registry())
    return rows, entries


def write_manifest(entries, key):
    entries = sorted(entries, key=lambda e: e["code"])
    MANIFEST.write_text(json.dumps({
        "updated": date.today().isoformat(),
        "runs": len(entries),
        "key_sha256": sha256_file(key),
        "note": "The key is kept outside the repository by a researcher who does not annotate.",
        "blinded": entries,
    }, indent=2) + "\n", encoding="utf-8", newline="\n")


def load_manifest():
    if not MANIFEST.exists():
        sys.exit("No blinded set yet; run `make` first.")
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def verify_key(key, manifest):
    if not Path(key).exists():
        sys.exit(f"key not found: {key}")
    if sha256_file(key) != manifest["key_sha256"]:
        sys.exit("The key does not match the SHA-256 recorded in the manifest.")


def cmd_make(args):
    key = check_key_location(args.key)
    if MANIFEST.exists() or key.exists():
        sys.exit("A blinded set or key already exists; use `add` for new runs.")
    BLINDED.mkdir(parents=True, exist_ok=True)
    rows, entries = blind(finished_runs(), set(), args.annotators)
    key.parent.mkdir(parents=True, exist_ok=True)
    write_key(key, rows)
    write_manifest(entries, key)
    print(f"blinded {len(rows)} runs into {BLINDED.relative_to(REPO)}; key written to {key}")
    print("Keep the key away from the annotators. Commit Evaluation/main/ (not the key).")


def cmd_add(args):
    key = check_key_location(args.key)
    manifest = load_manifest()
    verify_key(key, manifest)
    old = read_key(key)
    done = {r["run_id"] for r in old}
    new = [(m, p, h) for m, p, h in finished_runs() if h["Run ID"] not in done]
    if not new:
        print("no new finished Main runs")
        return
    rows, entries = blind(new, {r["code"] for r in old}, args.annotators)
    write_key(key, old + rows)
    write_manifest(manifest["blinded"] + entries, key)
    print(f"added {len(rows)} runs; {len(old) + len(rows)} blinded in total")


def cmd_status(_):
    manifest = load_manifest()
    by_req = {}
    for e in manifest["blinded"]:
        by_req[e["requirement_id"]] = by_req.get(e["requirement_id"], 0) + 1
    print(f"{manifest['runs']} blinded runs (updated {manifest['updated']})")
    print(", ".join(f"{r}: {n}" for r, n in sorted(by_req.items())))
    for folder in sorted(p for p in OUT.iterdir() if p.is_dir() and p.name not in ("blinded", "final", "adjudicated")):
        files = list(folder.glob("*.json"))
        valid = sum(1 for f, a in ep_metrics.load_annotations([folder])
                    if not ep_metrics.validate(a, ep_metrics.load_registry()))
        print(f"annotator {folder.name}: {valid}/{len(files)} annotations validate")


def cmd_unblind(args):
    manifest = load_manifest()
    verify_key(args.key, manifest)
    rows = {r["code"]: r for r in read_key(args.key)}
    adjudicated = OUT / "adjudicated"
    files = sorted(adjudicated.glob("*.json"))
    if not files:
        sys.exit("No adjudicated annotations in Evaluation/main/adjudicated/.")
    count = 0
    for f in files:
        a = json.loads(f.read_text(encoding="utf-8"))
        row = rows.get(a["run_id"])
        if row is None:
            sys.exit(f"{f.name}: code {a['run_id']} is not in the key")
        a["blinded_code"] = a["run_id"]
        a["run_id"] = row["run_id"]
        a["source_file"] = row["source_file"]
        out = OUT / "final" / row["model"] / f"{row['run_id']}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(a, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        count += 1
    (OUT / "blinding_key.csv").write_bytes(Path(args.key).read_bytes())
    print(f"unblinded {count} annotations into {(OUT / 'final').relative_to(REPO)}; key copied to Evaluation/main/blinding_key.csv")
    for model in MODELS:
        print(f"  python Dataset/Evaluation/ep_metrics.py metrics Dataset/Evaluation/main/final/{model} --bootstrap 2000 "
              f"--out Dataset/Reports/main_metrics_{model}.md --json Dataset/Reports/main_metrics_{model}.json")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("make", "add"):
        p = sub.add_parser(name)
        p.add_argument("--key", required=True, help="CSV key path outside the repository")
        p.add_argument("--annotators", nargs="+", default=["A1", "A2"])
    sub.add_parser("status")
    u = sub.add_parser("unblind")
    u.add_argument("--key", required=True)
    args = ap.parse_args()
    {"make": cmd_make, "add": cmd_add, "status": cmd_status, "unblind": cmd_unblind}[args.cmd](args)


if __name__ == "__main__":
    main()
