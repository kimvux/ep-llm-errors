"""Check readiness, record reviews, and freeze the ground truth.

Usage (from the repository root):
  python Dataset/Freeze/freeze.py check            # what is still missing; changes nothing
  python Dataset/Freeze/freeze.py mark-ai-reviewed # VERIFIED_BY_CODE -> REVIEWED_BY_AI for references with a current AI review record
  python Dataset/Freeze/freeze.py mark-reviewed    # VERIFIED_BY_CODE -> REVIEWED_BY_HUMAN for completed author forms
  python Dataset/Freeze/freeze.py freeze --tag gt-freeze-v1
  python Dataset/Freeze/freeze.py verify           # compare files with the hashes in FREEZE.md
  python Dataset/Freeze/freeze.py rehash R02       # after re-reviewing changed files, refresh the form hashes

freeze reruns every automated check, sets the reviewed references to FROZEN, and writes
GroundTruth/FREEZE.md with the SHA-256 of every locked file. It does not commit or tag;
it prints the git commands for that.
"""

import argparse
from datetime import date
import json
import re
import subprocess
import sys

import freezekit as fk

AGREE = {"đồng ý", "agree"}
DISAGREE = {"không đồng ý", "disagree"}
INFO = re.compile(r"^- ([^:]+): (.*)$", re.M)
INFO_FIELDS = ("Hình thức", "Người review", "Người soạn ground truth bài này có tham gia review",
               "Dùng AI", "Ngày review", "Kết luận")
HASH_ROW = re.compile(r"^\| \[[^\]]*\]\(\.\./\.\./([^)]+)\) \| `([0-9a-f]{64})` \|", re.M)


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def section(text, title_prefix):
    m = re.search(r"^## " + re.escape(title_prefix) + r".*?$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def table_rows(block):
    rows = [cells(l) for l in block.splitlines() if l.startswith("| ")]
    return [r for r in rows if r and r[0] not in ("#", "Mục", "Thành viên", "File") and not set(r[0]) <= set("-")]


def assess_form(path, protocol=False):
    """Return (state, problems, info). state: missing, incomplete, changed, needs-change, complete."""
    if not path.exists():
        return "missing", ["no form"], {}
    text = path.read_text(encoding="utf-8")
    info = dict(INFO.findall(text))
    problems = []
    if protocol:
        m = re.search(r"\[protocol_v0\.2\.md\]\(\.\./\.\./protocol_v0\.2\.md\), SHA-256 lúc tạo phiếu `([0-9a-f]{64})`", text)
        hashes = [("protocol_v0.2.md", m.group(1))] if m else []
        decided = table_rows(section(text, "A."))
        resolution = table_rows(section(text, "B."))
    else:
        hashes = HASH_ROW.findall(text)
        decided = table_rows(section(text, "A.")) + table_rows(section(text, "B."))
        resolution = table_rows(section(text, "C."))
        empty = [k for k in INFO_FIELDS if not fk_filled(info.get(k, ""))]
        if empty:
            problems.append(f"{len(empty)} info fields empty")
        draft = [l for l in section(text, "Bản nháp tự chia").splitlines()
                 if l.strip() and not l.startswith("Ghi các partition")]
        if not draft or not fk_filled(draft[0]):
            problems.append("own draft partitions not written")
    disagreements, undecided = [], []
    for r in decided:
        decision = r[2].lower() if len(r) > 2 else ""
        if decision in DISAGREE:
            disagreements.append(r[0])
        elif decision not in AGREE:
            undecided.append(r[0])
    if undecided:
        problems.append(f"{len(undecided)} items without decision ({undecided[0]}...)")
    resolved = {r[0] for r in resolution if len(r) > 2 and fk_filled(r[2])}
    for item in disagreements:
        if item not in resolved:
            problems.append(f"{item} disagreed but has no group decision")
    changed = [p for p, h in hashes if (fk.DATASET / p).exists() and fk.sha256(fk.DATASET / p) != h]
    if protocol:
        signers = [r for r in table_rows(section(text, "C.")) if len(r) > 2 and r[1].lower() == "có" and fk_filled(r[0])]
        info["signers"] = ", ".join(f"{r[0]} ({r[2]})" for r in signers)
        if not signers:
            problems.append("nobody has signed")
    if problems:
        return "incomplete", problems, info
    if changed:
        return "changed", [f"{p} changed after the form was made; review it again and update the hash" for p in changed], info
    if not protocol and info.get("Kết luận", "").upper() != "REVIEWED_BY_HUMAN":
        return "needs-change", [f"conclusion is {info.get('Kết luận')}"], info
    return "complete", [], info


def fk_filled(value):
    return bool(value.strip()) and not value.strip().startswith("[")


def ai_manifest():
    """The record of the AI review: reviewer, date, commit and the hashes of the files it covered."""
    if not fk.AI_MANIFEST.exists():
        return {}
    return json.loads(fk.AI_MANIFEST.read_text(encoding="utf-8"))


def assess_ai(rid, manifest):
    """Return (state, problems) for the AI review record of one reference: missing, changed or complete."""
    entry = manifest.get("references", {}).get(rid)
    if not entry:
        return "missing", ["no AI review record"]
    changed = [p for p, h in entry["files"].items()
               if not (fk.DATASET / p).exists() or fk.sha256(fk.DATASET / p) != h]
    if changed:
        return "changed", [f"{p} changed after the AI review; it must be reviewed again" for p in changed]
    return "complete", []


def assess_ai_decisions():
    """Problems in Reports/ai_prereview/decisions.md: every point the AI review raised needs a group decision."""
    if not fk.AI_DECISIONS.exists():
        return ["no decisions.md"]
    text = fk.AI_DECISIONS.read_text(encoding="utf-8")
    info = dict(INFO.findall(text))
    problems = [f"'{k}' empty" for k in ("Người quyết định", "Ngày") if not fk_filled(info.get(k, ""))]
    rows = table_rows(section(text, "Quyết định"))
    undecided = [r[0] for r in rows if len(r) < 5 or not fk_filled(r[3]) or not fk_filled(r[4])]
    if not rows:
        problems.append("no decision rows")
    if undecided:
        problems.append(f"{len(undecided)} points without a group decision ({', '.join(undecided)})")
    return problems


def reference_ready(status, form_state, ai_state):
    if status == "REVIEWED_BY_HUMAN":
        return form_state == "complete"
    if status == "REVIEWED_BY_AI":
        return ai_state == "complete"
    if status == "FROZEN":
        return form_state == "complete" or ai_state == "complete"
    return False


def readiness():
    rows = fk.register_rows()
    manifest = ai_manifest()
    report = {}
    for rid in fk.MAIN_IDS + fk.PILOT_IDS:
        state, problems, info = assess_form(fk.REVIEW / f"review_{rid}.md")
        ai_state, ai_problems = assess_ai(rid, manifest)
        report[rid] = (rows[rid]["status"], state, problems, info, ai_state, ai_problems)
    protocol = assess_form(fk.REVIEW / "review_protocol.md", protocol=True)
    return report, protocol


def cmd_check(_):
    report, (pstate, pproblems, _) = readiness()
    print(f"{'ID':4} {'status':18} {'author form':12} {'AI review':10} problems")
    for rid, (status, state, problems, _, ai_state, ai_problems) in report.items():
        if status == "REVIEWED_BY_AI" or (status == "FROZEN" and state != "complete"):
            shown = ai_problems
        elif status == "REVIEWED_BY_HUMAN" or ai_state != "complete":
            shown = problems + (ai_problems if status != "REVIEWED_BY_HUMAN" else [])
        else:
            shown = ["not marked yet: run mark-ai-reviewed (or complete the author form and run mark-reviewed)"]
        print(f"{rid:4} {status:18} {state:12} {ai_state:10} {'; '.join(shown)}")
    print(f"protocol form: {pstate} {'; '.join(pproblems)}")
    ready = all(reference_ready(report[r][0], report[r][1], report[r][4]) for r in fk.MAIN_IDS)
    ai_route = [r for r in report if report[r][0] == "REVIEWED_BY_AI"]
    dproblems = assess_ai_decisions()
    print(f"AI review points: {'decided' if not dproblems else '; '.join(dproblems)}")
    if ai_route and dproblems:
        ready = False
    ready = ready and pstate == "complete"
    print("READY to freeze R01-R15" if ready else "NOT READY to freeze R01-R15")
    return 0 if ready else 1


def cmd_mark_reviewed(_):
    report, _ = readiness()
    today = date.today().isoformat()
    done = {}
    for rid, (status, state, problems, info, _, _) in report.items():
        if state == "complete" and status == "VERIFIED_BY_CODE":
            fk.set_status(rid, "REVIEWED_BY_HUMAN")
            done.setdefault(fk.REGISTERS[rid], []).append(
                f"{rid} by {info['Người review']} ({info['Hình thức']}; AI: {info['Dùng AI']}) on {info['Ngày review']}")
        elif state == "complete" and status == "DRAFT":
            print(f"{rid}: form complete but status is DRAFT; run Freeze/run_checks.py --record first")
    for path, entries in done.items():
        fk.append_log(path, today, ", ".join(e.split(" ")[0] for e in entries),
                      "REVIEWED_BY_HUMAN: " + "; ".join(entries) + " (forms in [Review](Review/)).")
    print("moved to REVIEWED_BY_HUMAN:", ", ".join(e for v in done.values() for e in v) or "none")
    return 0


def cmd_mark_ai_reviewed(_):
    """Record that a reference was reviewed by an LLM-based assistant and not by an author."""
    report, _ = readiness()
    manifest = ai_manifest()
    today = date.today().isoformat()
    done = {}
    for rid, (status, state, _, _, ai_state, ai_problems) in report.items():
        if status != "VERIFIED_BY_CODE":
            continue
        if state == "complete":
            print(f"{rid}: the author form is complete; use mark-reviewed")
        elif ai_state == "complete":
            fk.set_status(rid, "REVIEWED_BY_AI")
            done.setdefault(fk.REGISTERS[rid], []).append(rid)
        else:
            print(f"{rid}: {'; '.join(ai_problems)}")
    for path, ids in done.items():
        fk.append_log(path, today, ", ".join(ids),
                      f"REVIEWED_BY_AI: reviewed by {manifest['reviewer']} on {manifest['date']} at commit "
                      f"`{manifest['commit']}` ([record](../Reports/ai_prereview/README.md)). "
                      "No author reviewed these references individually.")
    print("moved to REVIEWED_BY_AI:", ", ".join(r for v in done.values() for r in v) or "none")
    return 0


def cmd_freeze(args):
    if cmd_check(args):
        sys.exit("Freeze stopped: see the problems above.")
    if fk.FREEZE_FILE.exists():
        old = re.search(r"freeze `([^`]+)`", fk.FREEZE_FILE.read_text(encoding="utf-8")).group(1)
        if not args.supersede:
            sys.exit(f"FREEZE.md ({old}) already exists. A new freeze needs a decision log entry, "
                     "a new tag and --supersede.")
        if old == args.tag:
            sys.exit(f"tag {old} is already used")
        fk.FREEZE_FILE.rename(fk.GT / f"FREEZE_{old}.md")
    print("Rerunning all automated checks (a few minutes)...")
    cmd = [sys.executable, str(fk.DATASET / "Freeze" / "run_checks.py"), "--python", args.python]
    if args.pwsh:
        cmd += ["--pwsh", args.pwsh]
    p = subprocess.run(cmd, cwd=fk.REPO)
    if p.returncode:
        sys.exit("Freeze stopped: an automated check failed.")
    report, (_, _, pinfo) = readiness()
    today = date.today().isoformat()
    frozen = [r for r in fk.MAIN_IDS + fk.PILOT_IDS
              if report[r][0] in fk.REVIEWED and reference_ready(report[r][0], report[r][1], report[r][4])]
    route = {"REVIEWED_BY_HUMAN": "author review (form)", "REVIEWED_BY_AI": "AI review, no author review"}
    by_register = {}
    for rid in frozen:
        fk.set_status(rid, "FROZEN")
        by_register.setdefault(fk.REGISTERS[rid], []).append(rid)
    for path, ids in by_register.items():
        fk.append_log(path, today, ", ".join(ids),
                      f"FROZEN as `{args.tag}`; signed by {pinfo['signers']}; hashes in [FREEZE.md](FREEZE.md).")
    files = fk.frozen_files()
    lines = [
        f"# Ground truth freeze `{args.tag}`",
        "",
        f"Date: {today}. Written by `Freeze/freeze.py`. Signed by: {pinfo['signers']} "
        f"([protocol form](Review/review_protocol.md)).",
        "",
        "Main runs may start once this file is committed and the tag is pushed. Any later change to a file "
        "below needs a dated entry in the decision log of its register and a new freeze tag. "
        "Check the files with `python Dataset/Freeze/freeze.py verify`.",
        "",
        "## References",
        "",
        "| Reference | Status | Review before the freeze |",
        "|---|---|---|",
        *[f"| {r} | {'FROZEN' if r in frozen or report[r][0] == 'FROZEN' else report[r][0] + ' (not frozen)'} "
          f"| {route.get(report[r][0], 'see the earlier freeze') if r in frozen or report[r][0] == 'FROZEN' else ''} |"
          for r in fk.MAIN_IDS + fk.PILOT_IDS],
        "",
        f"## Locked files ({len(files)})",
        "",
        "Paths are relative to `Dataset/`.",
        "",
        "| File | SHA-256 |",
        "|---|---|",
        *[f"| `{f}` | `{fk.sha256(fk.DATASET / f)}` |" for f in files],
        "",
    ]
    fk.FREEZE_FILE.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"wrote {fk.FREEZE_FILE.relative_to(fk.REPO)}: {len(frozen)} references frozen, {len(files)} files locked")
    print("\nNext, after a last look at the diff:")
    print(f'  git add -A Dataset')
    print(f'  git commit -m "Freeze ground truth ({args.tag})"')
    print(f'  git tag -a {args.tag} -m "Ground truth freeze {today}"')
    print(f'  git push origin main {args.tag}')
    return 0


def cmd_rehash(args):
    """After a re-review of changed files, write their current hashes into the form."""
    name = "review_protocol.md" if args.form.lower() == "protocol" else f"review_{args.form.upper()}.md"
    path = fk.REVIEW / name
    if not path.exists():
        sys.exit(f"no form {name}")
    text = path.read_text(encoding="utf-8")
    updated = []

    def repl(m):
        current = fk.sha256(fk.DATASET / m.group(2))
        if current != m.group(3):
            updated.append(m.group(2))
        return m.group(1) + current + m.group(4)

    text = re.sub(r"(\]\(\.\./\.\./([^)#]+)\)[^`\n]*`)([0-9a-f]{64})(`)", repl, text)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"{name}: updated {', '.join(updated) if updated else 'nothing (hashes already current)'}")
    return 0


def cmd_verify(_):
    if not fk.FREEZE_FILE.exists():
        sys.exit("No FREEZE.md yet.")
    recorded = dict(re.findall(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|", fk.FREEZE_FILE.read_text(encoding="utf-8"), re.M))
    changed = [f for f, h in recorded.items() if not (fk.DATASET / f).exists() or fk.sha256(fk.DATASET / f) != h]
    added = [f for f in fk.frozen_files() if f not in recorded]
    for f in changed:
        print("CHANGED", f)
    for f in added:
        print("NEW (not in the freeze)", f)
    print("OK: all locked files match FREEZE.md" if not changed else f"{len(changed)} locked files differ from FREEZE.md")
    return 1 if changed else 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sub.add_parser("mark-reviewed")
    sub.add_parser("mark-ai-reviewed")
    f = sub.add_parser("freeze")
    f.add_argument("--tag", required=True, help="for example gt-freeze-v1")
    f.add_argument("--python", default=sys.executable, help="interpreter for the final checks, e.g. \"py -3.14\"")
    f.add_argument("--pwsh", default=None, help="PowerShell 7 for the .NET comparison of R01 and R02")
    f.add_argument("--supersede", action="store_true", help="replace an earlier freeze (keeps it as FREEZE_<tag>.md)")
    sub.add_parser("verify")
    r = sub.add_parser("rehash", help="update the hashes in one form after re-review")
    r.add_argument("form", help="R01 ... R15, P01 ... P03 or protocol")
    args = ap.parse_args()
    handler = {"check": cmd_check, "mark-reviewed": cmd_mark_reviewed,
               "mark-ai-reviewed": cmd_mark_ai_reviewed, "freeze": cmd_freeze, "verify": cmd_verify, "rehash": cmd_rehash}
    sys.exit(handler[args.cmd](args))


if __name__ == "__main__":
    main()
