"""Self-test for ep_metrics.py.

1. The two hypothetical runs of the IEEE draft must reproduce the figures the
   draft states: C(1..5) = 1, 1, 1, 1, 3; F(1..5) = 50, 50, 50, 50, 100 %; F(any) = 100 %.
2. Broken annotations must be rejected by the validator.
3. Agreement of an annotator with itself must be perfect, and one flipped label must lower it.
4. A duplicate test and an ineligible run must be handled as the protocol says.
"""

import copy
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import ep_metrics as m  # noqa: E402

registry = m.load_registry(HERE / "registry.json")
runs = {a["run_id"]: a for _, a in m.load_annotations([HERE / "annotations"])}
failures = []


def expect(condition, message):
    if not condition:
        failures.append(message)


# 1. Paper figures
for run in runs.values():
    expect(m.validate(run, registry) == [], f"{run['run_id']} should validate: {m.validate(run, registry)}")
derived = [("HYP", *m.derive(run, registry)) for run in runs.values()]
summary = m.summarize(derived)
expect([summary["types"][k]["C"] for k in m.TYPES] == [1, 1, 1, 1, 3], f"C(k) {summary['types']}")
expect([summary["types"][k]["F"] for k in m.TYPES] == [50.0, 50.0, 50.0, 50.0, 100.0], "F(k)")
expect(summary["F_any"] == 100.0, "F(any)")
expect(sum(summary["types"][k]["F"] for k in m.TYPES) == 300.0, "sum of F(k) is 300 %")
expect([summary["types"][k]["D"] for k in m.TYPES] == [6, 6, 5, 5, 5], f"D(k) {[summary['types'][k]['D'] for k in m.TYPES]}")
units_a = m.derive(runs["HYP_RunA"], registry)[0]
expect(units_a["E1"] == {"HYP-P1": 0, "HYP-P2": 0, "HYP-P3": 1}, "run A: E1 only on P3")
expect(units_a["E3"] == {"G1": 1, "G2": 0}, "run A: E3 on G1, not on the missing P3")
expect(summary["cooccurrence"]["E4+E5"] == 1, "E4 and E5 co-occur in one run")

# 2. Validator rejects broken annotations
base = runs["HYP_RunA"]
broken = []
b = copy.deepcopy(base); b["reference_coverage"].pop(); broken.append(("missing obligation", b))
b = copy.deepcopy(base); b["reference_coverage"][0]["covered_by"] = ["G4"]; broken.append(("coverage by incorrect partition", b))
b = copy.deepcopy(base); b["tests"][0]["input_assessment"] = "out_of_scope"; broken.append(("out-of-scope input with assessed E5", b))
b = copy.deepcopy(base); b["tests"][1]["linked_partition"] = "G9"; broken.append(("link to unknown partition", b))
b = copy.deepcopy(base); b["generated_partitions"][2]["rationale"] = ""; broken.append(("error without rationale", b))
b = copy.deepcopy(base); b["eligibility"] = {"eligible": False, "stage1": "missing", "stage2": "missing"}; broken.append(("ineligible without reason", b))
for name, annotation in broken:
    expect(m.validate(annotation, registry) != [], f"validator accepted: {name}")

# 3. Agreement
pairs = [(1, 1), (0, 0), (0, 0), (1, 1)]
expect(m.kappa(pairs) == (1.0, 1.0), "self-agreement kappa 1")
expect(m.kappa([(1, 0), (0, 0), (0, 0), (1, 1)])[1] < 1.0, "one disagreement lowers kappa")

# 4. Duplicates and eligibility
b = copy.deepcopy(base)
b["tests"].append({**copy.deepcopy(b["tests"][1]), "id": "T2b", "duplicate_of": "T2"})
units = m.derive(b, registry)[0]
expect("T2b" not in units["E5"] and units["E5"]["T2"] == 1, "duplicate test counted once")
b = copy.deepcopy(base)
b["eligibility"] = {"eligible": False, "reason": "transport failure", "stage1": "complete", "stage2": "missing"}
expect(m.validate(b, registry) == [], "ineligible run with reason validates")

if failures:
    print("SELFTEST FAILED")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print("SELFTEST PASS: paper figures reproduced (C = 1,1,1,1,3; F = 50,50,50,50,100 %; F(any) = 100 %), "
      f"{len(broken)} broken annotations rejected, duplicates and eligibility handled.")
