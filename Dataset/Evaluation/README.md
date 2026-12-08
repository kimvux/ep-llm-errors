# Evaluation: annotation format and metrics

This folder holds the annotations of model runs and the script that turns them into the measures of [protocol v0.2](../protocol_v0.2.md) and the IEEE draft (equations 1–8). No pilot or Main annotation exists yet; only the self-test data is here.

## Layout

```text
Evaluation/
├── ep_metrics.py              init / validate / metrics / agreement
├── README.md                  this file
├── selftest/                  the draft's hypothetical runs A and B, with run_selftest.py
├── pilot/<annotator>/<run_id>.json   independent annotations, one folder per annotator
├── pilot/adjudicated/<run_id>.json   reconciled annotations used for reporting
└── main/...                   same structure for the Main runs
```

Raw model outputs stay in `Result/` and are never edited. Each annotation points to its raw file in `source_file`.

## Commands

```powershell
python Dataset/Evaluation/ep_metrics.py init --run P01_R01 --requirement P01 --phase pilot --annotator A1 --source Dataset/Result/Pilot/P01_Run01.md --out Dataset/Evaluation/pilot/A1/P01_R01.json
python Dataset/Evaluation/ep_metrics.py validate Dataset/Evaluation/pilot/A1
python Dataset/Evaluation/ep_metrics.py agreement Dataset/Evaluation/pilot/A1 Dataset/Evaluation/pilot/A2
python Dataset/Evaluation/ep_metrics.py metrics Dataset/Evaluation/pilot/adjudicated --bootstrap 2000 --out Dataset/Reports/pilot_metrics.md --json Dataset/Reports/pilot_metrics.json
python Dataset/Evaluation/selftest/run_selftest.py
```

`init` lists every reference obligation of the requirement, read from the Ground Truth tables, so the annotator cannot skip one. A blank template does not validate until every field is filled in.

## One annotation file per run and annotator

| Field | Content |
|---|---|
| `schema_version` | `"0.1"` |
| `run_id`, `requirement_id`, `phase`, `annotator`, `source_file` | Identification. `phase` is `pilot`, `main` or `selftest` |
| `eligibility` | `eligible` (true/false), `reason` (required when false), `stage1` and `stage2` each `complete`, `partial`, `refused`, `empty` or `missing` |
| `reference_coverage` | One row per reference obligation (P02: per feature) |
| `generated_partitions` | One row per Stage 1 partition as the model wrote it |
| `tests` | One row per Stage 2 test case as the model wrote it |
| `notes` | Free text |

**Reference coverage row** (Stage 1 evidence only): `obligation`, `coverage` (`full`, `partial` or `absent`), `covered_by` (IDs of *correct* generated partitions whose union covers it), `gap` (the uncovered region, required for partial or absent), `evidence`.

**Generated partition row:** `id` (the model's own ID), `duplicate_of` (canonical ID when it repeats another partition in the same run, else `null`), `assessment` (`correct`, `incorrect`, `out_of_scope` or `not_assessable`), `evidence`, `rationale` (required unless correct).

**Test row:** `id`, `duplicate_of`, `linked_partition` (the generated partition the model claims, or `null`), `input`, `expected`, `oracle_result`, `input_assessment` (`valid`, `invalid`, `out_of_scope` or `not_assessable`), `expected_assessment` (`correct`, `incorrect`, `missing` or `not_assessable`), `covers_obligations` (reference obligations the actual input falls in), `evidence`, `rationale` (required for an error).

## How the labels are derived

The annotator records judgments; the script derives E1–E5 so that every run is counted the same way.

| Type | Eligible units in a run | Error when |
|---|---|---|
| E1 | every reference obligation | `coverage` is `partial` or `absent` |
| E2 | canonical partitions assessed `correct` or `incorrect` | `incorrect` |
| E3 | canonical partitions assessed `correct` | no test links to it or to one of its duplicates |
| E4 | canonical tests with `input_assessment` `valid` or `invalid` | `invalid` |
| E5 | canonical tests with `expected_assessment` `correct` or `incorrect` | `incorrect` |

- `out_of_scope` applies only to inputs that the contract explicitly excludes (protocol v0.2 amendment). Such units are counted and reported but excluded from E2–E5 denominators. An out-of-scope test input must have `expected_assessment` `not_assessable`.
- A test linked to an incorrect partition still provides linkage evidence. Its E4 and E5 are judged on their own.
- Duplicates keep their original IDs, and a duplicate test must share its canonical test's claimed link; only canonical units are counted.
- An ineligible run is listed under *Excluded runs* with its reason and is not part of N.

## What `metrics` reports

For each group (pilot strict EP, pilot P02 features, Main Simple, Medium, Complex and all Main) it reports N; C(k), D(k), Q(k); affected runs and F(k); F(any); runs with an assessable opportunity for each type; pairwise co-occurrence; reference identification coverage (full, partial, absent); correct-test coverage; incidental-only correct examples; and counts of out-of-scope, not-assessable, missing-expected and E5-not-assessable units. P02 is reported apart from the strict EP groups. With `--bootstrap B` it adds 95% percentile intervals from a cluster bootstrap that resamples requirements. Correct-test coverage counts an obligation when a test with a valid input and a correct expected result covers it and links to a correct generated partition.

`agreement` matches two annotators' units by run and unit ID and reports, per type, observed agreement and Cohen's κ. It also counts units that only one annotator considered eligible, which usually reflects a different correctness or scope judgment to reconcile first.

## Self-test

`selftest/` encodes the draft's hypothetical runs A and B. `run_selftest.py` checks that the script reproduces the figures stated in the draft (C(1..5) = 1, 1, 1, 1, 3; F(1..5) = 50, 50, 50, 50, 100 %; F(any) = 100 %). It also checks that the validator rejects six kinds of broken annotation, and that duplicates, ineligible runs and κ behave as specified.
