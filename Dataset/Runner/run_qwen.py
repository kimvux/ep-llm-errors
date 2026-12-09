"""Run the two-stage prompts on qwen3.5:4b through the local Ollama API.

Usage (from the repository root, with Ollama running):
  python Dataset/Runner/run_qwen.py formatcheck --run-by M1
  python Dataset/Runner/run_qwen.py main --run-by M1                # all R01-R15 x 3
  python Dataset/Runner/run_qwen.py main --req R01 R02 --runs 1 --run-by M1
  python Dataset/Runner/run_qwen.py formatcheck --dry-run           # print prompts, send nothing

Each run is a new conversation: Stage 1 alone, then Stage 2 with Stage 1 and its answer.
Thinking is off and num_ctx is 16384; other sampling parameters are the model defaults.
A run that fails technically is repeated in a new conversation, up to three attempts.
Existing run files are never overwritten. Main runs need a gt-freeze-* tag.
"""

import argparse
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys
import time
import urllib.error
import urllib.request

import runkit as rk
import sync_run_log

HOST = "http://localhost:11434"
MODEL = "qwen3.5:4b"
DIGEST_PREFIX = "d8b0f5e9760c"
OLLAMA_VERSION = "0.40.21"
NUM_CTX = 16384
MAX_ATTEMPTS = 3
TIMEOUT = 1800  # seconds per stage


def api(path, body=None):
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(HOST + path, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


def preflight():
    try:
        version = api("/api/version")["version"]
    except (urllib.error.URLError, OSError) as e:
        sys.exit(f"Ollama is not reachable at {HOST}: {e}. Open the Ollama app first.")
    if version != OLLAMA_VERSION:
        sys.exit(f"Ollama is {version}, model_setup.md records {OLLAMA_VERSION}. "
                 "Record the change in model_setup.md and update OLLAMA_VERSION before running.")
    models = {m["name"]: m for m in api("/api/tags")["models"]}
    if MODEL not in models:
        sys.exit(f"{MODEL} is not installed")
    digest = models[MODEL]["digest"]
    if not digest.startswith(DIGEST_PREFIX):
        sys.exit(f"{MODEL} digest {digest[:12]} differs from {DIGEST_PREFIX} in model_setup.md")
    return version, models[MODEL]["details"].get("quantization_level", "")


def freeze_tags():
    out = subprocess.run(["git", "-C", str(rk.REPO), "tag", "-l", "gt-freeze-*"],
                         capture_output=True, text=True)
    return out.stdout.split()


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def chat(messages):
    body = {"model": MODEL, "messages": messages, "stream": False, "think": False,
            "options": {"num_ctx": NUM_CTX}}
    return body, api("/api/chat", body)


def check(resp):
    """Return a failure reason, or None when the stage is complete."""
    content = resp.get("message", {}).get("content", "")
    if not content.strip():
        return "empty response"
    if resp.get("done_reason") != "stop":
        return f"done_reason = {resp.get('done_reason')}"
    return None


def attempt_run(prompt1, prompt2):
    """One conversation. Returns (record, failure reason or None)."""
    record = {"started_at": now(), "stages": []}
    messages = [{"role": "user", "content": prompt1}]
    for i, prompt in enumerate((prompt1, prompt2), start=1):
        if i == 2:
            messages = messages + [{"role": "assistant", "content": record["stages"][0]["response"]["message"]["content"]},
                                   {"role": "user", "content": prompt2}]
        try:
            body, resp = chat(messages)
        except (urllib.error.URLError, OSError, ValueError) as e:
            record["finished_at"] = now()
            return record, f"stage {i}: {type(e).__name__}: {e}"
        record["stages"].append({"request": body, "response": resp})
        reason = check(resp)
        if reason:
            record["finished_at"] = now()
            return record, f"stage {i}: {reason}"
    record["finished_at"] = now()
    return record, None


def stage_text(record, i):
    stages = record["stages"]
    if len(stages) < i:
        return "[no response: the attempt failed before this stage]"
    return stages[i - 1]["response"].get("message", {}).get("content", "")


def usage(record):
    parts = []
    for i, s in enumerate(record["stages"], start=1):
        r = s["response"]
        secs = r.get("total_duration", 0) / 1e9
        parts.append(f"stage {i}: prompt {r.get('prompt_eval_count', '?')} tokens, "
                     f"output {r.get('eval_count', '?')} tokens, {secs:.1f} s, done_reason {r.get('done_reason')}")
    return "; ".join(parts) or "none"


def do_run(req, run, contracts, prompts, root, run_by, version, quant):
    path = rk.result_path(req, "qwen", run, root)
    if path.exists():
        print(f"skip {path.relative_to(root.parent)} (exists)")
        return
    name, contract, cversion = contracts[req]
    instruction, prompt2 = prompts
    prompt1 = rk.stage1_prompt(instruction, contract)
    raw_dir = path.parent / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    failures = []
    for attempt in range(1, MAX_ATTEMPTS + 1):
        t0 = time.time()
        record, reason = attempt_run(prompt1, prompt2)
        raw = raw_dir / f"{path.stem}_a{attempt}.json"
        raw.write_text(json.dumps({"run_id": rk.run_id(req, "qwen", run), "attempt": attempt,
                                   "failure": reason, **record}, ensure_ascii=False, indent=2),
                       encoding="utf-8", newline="\n")
        print(f"{rk.run_id(req, 'qwen', run)} attempt {attempt}: {reason or 'ok'} ({time.time() - t0:.0f} s)")
        if reason is None:
            break
        failures.append(f"attempt {attempt} failed ({reason}), raw/{raw.name}")
    status = "ok" if reason is None else f"failed: {reason}"
    thinking_seen = any(s["response"].get("message", {}).get("thinking") for s in record["stages"])
    kind = "Main Run" if rk.phase_of(req) == "main" else "Format Check"
    header = [
        ("Requirement ID", req),
        ("Requirement Name", name),
        ("Run ID", rk.run_id(req, "qwen", run)),
        ("Phase", rk.phase_of(req)),
        ("Model", MODEL),
        ("Interface", f"Ollama API {version} (local), script Runner/run_qwen.py"),
        ("Model build", f"{DIGEST_PREFIX}, {quant}"),
        ("Thinking", "off" + (" (WARNING: thinking text returned)" if thinking_seen else "")),
        ("Web search", "n/a"),
        ("Memory", "n/a"),
        ("Options", f"num_ctx={NUM_CTX}, think=false, stream=false; other sampling parameters are the model defaults"),
        ("Contract version", cversion),
        ("Prompt version", rk.PROMPT_VERSION),
        ("Started at", record["started_at"]),
        ("Finished at", record["finished_at"]),
        ("Attempt", str(attempt)),
        ("Status", status),
        ("Run by", run_by),
        ("Token usage", usage(record)),
        ("Raw API record", f"raw/{path.stem}_a{attempt}.json"),
    ]
    notes = [
        ("New conversation", "Yes (new message list for each attempt)"),
        ("Ground truth provided to LLM", "No"),
        ("Manual corrections", "None"),
        ("Incidents", "; ".join(failures) or "None"),
    ]
    text = rk.render(header, name, contract, prompt1, stage_text(record, 1), prompt2, stage_text(record, 2),
                     notes, f"{kind} - {req} - Run {run:02d} - {MODEL}")
    path.write_text(text, encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("phase", choices=["formatcheck", "main"])
    ap.add_argument("--req", nargs="+", help="requirement IDs; default: all of the phase")
    ap.add_argument("--runs", nargs="+", type=int, default=rk.RUNS, help="Main repetitions (default 1 2 3)")
    ap.add_argument("--run-by", default="", help="code of the person running the script")
    ap.add_argument("--out-root", type=Path, default=rk.RESULT, help="for testing only; default Dataset/Result")
    ap.add_argument("--dry-run", action="store_true", help="print the prompts and send nothing")
    args = ap.parse_args()

    allowed = rk.MAIN_IDS if args.phase == "main" else rk.PILOT_IDS
    reqs = args.req or allowed
    bad = [r for r in reqs if r not in allowed]
    if bad:
        sys.exit(f"{bad} do not belong to phase {args.phase}")
    if any(r not in rk.RUNS for r in args.runs):
        sys.exit("runs must be 1, 2 or 3")
    runs = args.runs if args.phase == "main" else [1]

    contracts = rk.load_contracts()
    prompts = rk.load_prompts()
    if args.dry_run:
        for req in reqs:
            print(f"===== {req} Stage 1 =====\n{rk.stage1_prompt(prompts[0], contracts[req][1])}\n")
        print(f"===== Stage 2 =====\n{prompts[1]}")
        return
    if args.phase == "main":
        if not freeze_tags():
            sys.exit("No gt-freeze-* tag: Main runs start only after the ground truth is frozen.")
        check = subprocess.run([sys.executable, str(rk.DATASET / "Freeze" / "freeze.py"), "verify"])
        if check.returncode:
            sys.exit("Locked files differ from GroundTruth/FREEZE.md; Main runs are stopped.")
    if not args.run_by:
        sys.exit("--run-by is required (for example --run-by M1)")
    version, quant = preflight()
    print(f"Ollama {version}, {MODEL} {DIGEST_PREFIX} {quant}, num_ctx {NUM_CTX}, thinking off")
    for req in reqs:
        for run in runs:
            do_run(req, run, contracts, prompts, args.out_root.resolve(), args.run_by, version, quant)
    if args.out_root.resolve() == rk.RESULT.resolve():
        sync_run_log.main()


if __name__ == "__main__":
    main()
