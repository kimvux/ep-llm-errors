"""Copy the header of every Main and format-check run file into run_log.csv.

Usage: python Dataset/Runner/sync_run_log.py
The run files are the source; runners do not edit run_log.csv by hand. Annotation
columns (E1_flag ... overall_error) and notes are left as they are.
"""

import csv
from collections import Counter

import runkit as rk

LOG = rk.DATASET / "run_log.csv"
NEW_COLUMNS = ["interface", "model_build", "thinking", "web_search", "memory",
               "started_at", "finished_at", "attempt", "status", "run_by"]
HEADER_TO_COLUMN = {
    "Model": "model", "Contract version": "requirement_version", "Interface": "interface",
    "Model build": "model_build", "Thinking": "thinking", "Web search": "web_search",
    "Memory": "memory", "Started at": "started_at", "Finished at": "finished_at",
    "Attempt": "attempt", "Status": "status", "Run by": "run_by",
}


def expected_runs():
    for model in rk.MODELS:
        for req in rk.PILOT_IDS:
            yield req, model, 1
    for model in rk.MODELS:
        for req in rk.MAIN_IDS:
            for run in rk.RUNS:
                yield req, model, run


def read_log():
    with open(LOG, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = list(reader.fieldnames)
        rows = list(reader)
    for c in NEW_COLUMNS:
        if c not in columns:
            columns.append(c)
    return columns, rows


def write_log(columns, rows):
    with open(LOG, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, lineterminator="\r\n")
        w.writeheader()
        for row in rows:
            w.writerow({c: row.get(c, "") for c in columns})


def main():
    columns, rows = read_log()
    by_id = {r["run_id"]: r for r in rows}
    for req, model, run in expected_runs():
        rid = rk.run_id(req, model, run)
        if rid not in by_id:
            row = {c: "" for c in columns}
            row.update(run_id=rid, requirement_id=req, phase=rk.phase_of(req))
            rows.append(row)
            by_id[rid] = row

    status = Counter()
    warnings = []
    for req, model, run in expected_runs():
        rid = rk.run_id(req, model, run)
        row = by_id[rid]
        path = rk.result_path(req, model, run)
        row["output_path"] = path.relative_to(rk.DATASET).as_posix() if path.exists() else ""
        if not path.exists():
            status[(model, rk.phase_of(req), "no file")] += 1
            continue
        text = path.read_text(encoding="utf-8")
        head = rk.parse_header(text)
        if head.get("Run ID") != rid:
            warnings.append(f"{path.name} ({model}): Run ID is {head.get('Run ID')!r}, expected {rid}")
        for key, col in HEADER_TO_COLUMN.items():
            value = head.get(key, "")
            row[col] = value if rk.filled(value) else ""
        started = row["started_at"]
        row["date"] = started[:10] if started else ""
        state = row["status"].split(":")[0].strip().lower() if row["status"] else "pending"
        if state == "ok" and not rk.responses_filled(text):
            warnings.append(f"{rid}: status ok but a response placeholder is still in the file")
        for col, bad in (("thinking", "on"), ("web_search", "on")):
            if row[col].lower() == bad:
                warnings.append(f"{rid}: {col} is on")
        status[(model, rk.phase_of(req), state)] += 1

    write_log(columns, rows)
    for (model, phase, state), n in sorted(status.items()):
        print(f"{model:7} {phase:12} {state:8} {n}")
    for w in warnings:
        print("WARNING", w)


if __name__ == "__main__":
    main()
