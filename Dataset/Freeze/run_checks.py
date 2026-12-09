"""Run every automated ground truth check and write a dated report (step VERIFIED_BY_CODE).

Usage (from the repository root):
  python Dataset/Freeze/run_checks.py                         # report only
  python Dataset/Freeze/run_checks.py --record                # also update the registers
  python Dataset/Freeze/run_checks.py --python "py -3.14" --pwsh "C:/Program Files/PowerShell/7/pwsh.exe" --record

--python runs the checks with another interpreter (P01, R03, R06 and R07 cite Python 3.14).
--pwsh is PowerShell 7.5+ for the .NET comparison of R01 and R02; without it that part is skipped.
--accept-runtime-difference records that the group accepted running the Python 3.14 checks on
another version. Use it only after the group has decided so.

With --record, a requirement moves from DRAFT to VERIFIED_BY_CODE when every check that covers it
passed and its runtime condition is met; the change is logged in its register.
"""

import argparse
from datetime import date
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import time

import freezekit as fk

CHECKS = [
    # name, script relative to Dataset/, requirements covered
    ("verify_R01_R05", "ReferenceImpl/verify_R01_R05.py", fk.MAIN_IDS[:5]),
    ("verify_R06_R10", "ReferenceImpl/verify_R06_R10.py", fk.MAIN_IDS[5:10]),
    ("verify_R11_R15", "ReferenceImpl/verify_R11_R15.py", fk.MAIN_IDS[10:]),
    ("verify_pilot", "ReferenceImpl/verify_pilot.py", fk.PILOT_IDS),
    ("check_predicate_tables", "ReferenceImpl/check_predicate_tables.py", fk.MAIN_IDS),
    ("mutation_test", "ReferenceImpl/mutation_test.py", fk.MAIN_IDS),
    ("metrics_selftest", "Evaluation/selftest/run_selftest.py", []),
]


def run(cmd):
    t0 = time.time()
    p = subprocess.run(cmd, cwd=fk.REPO, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout + p.stderr).strip(), time.time() - t0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--python", default=sys.executable, help="interpreter command for the checks")
    ap.add_argument("--pwsh", default=shutil.which("pwsh"), help="PowerShell 7.5+ executable")
    ap.add_argument("--record", action="store_true", help="update register statuses and logs")
    ap.add_argument("--accept-runtime-difference", action="store_true")
    args = ap.parse_args()

    py = shlex.split(args.python, posix=False)
    code, version, _ = run(py + ["-c", "import platform; print(platform.python_version())"])
    if code:
        sys.exit(f"cannot run {args.python}: {version}")
    py314 = version.startswith("3.14")
    today = date.today().isoformat()

    results = {}
    for name, script, _ in CHECKS:
        cmd = py + ["-B", f"Dataset/{script}"]
        if name == "verify_R01_R05":
            cmd += ["--pwsh", args.pwsh] if args.pwsh else ["--skip-dotnet"]
        code, out, secs = run(cmd)
        results[name] = (code, out, secs)
        print(f"{name:24} {'PASS' if code == 0 else 'FAIL'} ({secs:.0f} s)")

    dotnet_ran = bool(args.pwsh) and results["verify_R01_R05"][0] == 0
    rows = fk.register_rows()
    verdict = {}
    for rid in fk.PILOT_IDS + fk.MAIN_IDS:
        failed = [n for n, _, reqs in CHECKS if rid in reqs and results[n][0] != 0]
        open_items = []
        if rid in fk.CITES_PY314 and not py314 and not args.accept_runtime_difference:
            open_items.append(f"checked on Python {version}, contract cites 3.14")
        if rid in fk.DOTNET and not dotnet_ran:
            open_items.append(".NET comparison not run (PowerShell 7 missing)")
        verdict[rid] = (failed, open_items)

    report = fk.REPORTS / f"code_verification_{today}.md"
    n = 2
    while report.exists():  # keep earlier reports of the same day; registers link to them
        report = fk.REPORTS / f"code_verification_{today}_{n}.md"
        n += 1
    lines = [
        f"# Code verification {report.stem.removeprefix('code_verification_')}",
        "",
        "Written by `Freeze/run_checks.py`. This is the VERIFIED_BY_CODE step of the "
        "[status transitions](../GroundTruth/review_decisions.md#status-transitions-and-evidence).",
        "",
        f"- Python: {version}" + ("" if args.python == sys.executable else f" (`{args.python}`)"),
        f"- PowerShell for .NET oracles: {Path(args.pwsh).name if args.pwsh else 'not found; .NET comparison skipped'}",
        f"- Runtime difference for Python 3.14 contracts accepted by the group: "
        f"{'yes' if args.accept_runtime_difference else 'no'}",
        "",
        "## Checks",
        "",
        "| Check | Covers | Result | Time | Last output line |",
        "|---|---|---|---|---|",
    ]
    for name, script, reqs in CHECKS:
        code, out, secs = results[name]
        last = out.splitlines()[-1].replace("|", "\\|") if out else ""
        cover = f"{reqs[0]}–{reqs[-1]}" if reqs else "metrics"
        lines.append(f"| `{script}` | {cover} | {'PASS' if code == 0 else f'FAIL ({code})'} | {secs:.0f} s | {last} |")
    lines += ["", "## Per requirement", "", "| Requirement | Status before | Code checks | Open runtime items |", "|---|---|---|---|"]
    for rid, (failed, open_items) in verdict.items():
        lines.append(f"| {rid} | {rows[rid]['status']} | {'FAIL: ' + ', '.join(failed) if failed else 'pass'} | "
                     f"{'; '.join(open_items) or 'none'} |")
    lines += ["", "## Output", ""]
    for name, _, _ in CHECKS:
        lines += [f"### {name}", "", "```text", results[name][1], "```", ""]
    report.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"report: {report.relative_to(fk.REPO)}")

    if args.record:
        promoted = {}
        for rid, (failed, open_items) in verdict.items():
            if not failed and not open_items and rows[rid]["status"] == "DRAFT":
                fk.set_status(rid, "VERIFIED_BY_CODE")
                promoted.setdefault(fk.REGISTERS[rid], []).append(rid)
        for path, ids in promoted.items():
            fk.append_log(path, today, ", ".join(ids),
                          f"VERIFIED_BY_CODE: all automated checks passed on Python {version}"
                          f"{', .NET comparison included' if dotnet_ran and set(ids) & set(fk.DOTNET) else ''}"
                          f" ([report](../Reports/{report.name})).")
        print("moved to VERIFIED_BY_CODE:", ", ".join(r for ids in promoted.values() for r in ids) or "none")
    still = [r for r, (f, o) in verdict.items() if f or o]
    if still:
        print("not verified yet:", ", ".join(f"{r} ({'; '.join(verdict[r][1]) or 'check failed'})" for r in still))
    sys.exit(1 if any(results[n][0] for n in results) else 0)


if __name__ == "__main__":
    main()
