# Code verification 2026-12-09

Written by `Freeze/run_checks.py`. This is the VERIFIED_BY_CODE step of the [status transitions](../GroundTruth/review_decisions.md#status-transitions-and-evidence).

- Python: 3.13.2
- PowerShell for .NET oracles: not found; .NET comparison skipped
- Runtime difference for Python 3.14 contracts accepted by the group: no

## Checks

| Check | Covers | Result | Time | Last output line |
|---|---|---|---|---|
| `ReferenceImpl/verify_R01_R05.py` | R01–R05 | PASS | 0 s | Ground Truth status: Draft |
| `ReferenceImpl/verify_R06_R10.py` | R06–R10 | PASS | 0 s | Ground Truth status: Draft |
| `ReferenceImpl/verify_R11_R15.py` | R11–R15 | PASS | 1 s | Ground Truth status: Draft |
| `ReferenceImpl/verify_pilot.py` | P01–P03 | PASS | 0 s | Ground Truth status: Draft |
| `ReferenceImpl/check_predicate_tables.py` | R01–R15 | PASS | 31 s | ALL PASS |
| `ReferenceImpl/mutation_test.py` | R01–R15 | PASS | 189 s | Total fixture gaps: 0; unreviewed equivalent mutants: 0 |
| `Evaluation/selftest/run_selftest.py` | metrics | PASS | 0 s | SELFTEST PASS: paper figures reproduced (C = 1,1,1,1,3; F = 50,50,50,50,100 %; F(any) = 100 %), 6 broken annotations rejected, duplicates and eligibility handled. |

## Per requirement

| Requirement | Status before | Code checks | Open runtime items |
|---|---|---|---|
| P01 | DRAFT | pass | checked on Python 3.13.2, contract cites 3.14 |
| P02 | DRAFT | pass | none |
| P03 | DRAFT | pass | none |
| R01 | DRAFT | pass | .NET comparison not run (PowerShell 7 missing) |
| R02 | DRAFT | pass | .NET comparison not run (PowerShell 7 missing) |
| R03 | DRAFT | pass | checked on Python 3.13.2, contract cites 3.14 |
| R04 | DRAFT | pass | none |
| R05 | DRAFT | pass | none |
| R06 | DRAFT | pass | checked on Python 3.13.2, contract cites 3.14 |
| R07 | DRAFT | pass | checked on Python 3.13.2, contract cites 3.14 |
| R08 | DRAFT | pass | none |
| R09 | DRAFT | pass | none |
| R10 | DRAFT | pass | none |
| R11 | DRAFT | pass | none |
| R12 | DRAFT | pass | none |
| R13 | DRAFT | pass | none |
| R14 | DRAFT | pass | none |
| R15 | DRAFT | pass | none |

## Output

### verify_R01_R05

```text
PASS | CPython 3.13.2 | PowerShell skipped | .NET skipped (.NET comparison skipped: R01 and R02 were checked against their fixtures only)
R01: 4 obligations, 11 in-domain fixtures, 2 scope guards, 0 oracle comparisons (.NET skipped)
R02: 4 obligations, 12 in-domain fixtures, 3 scope guards, 0 oracle comparisons (.NET skipped)
R03: 3 obligations, 9 in-domain fixtures, 4 scope guards, 3915 oracle comparisons
R04: 4 obligations, 19 in-domain fixtures, 2 scope guards, 2026 oracle comparisons
R05: 6 obligations, 35 in-domain fixtures, 2 scope guards, 11276 oracle comparisons
Total oracle comparisons: 17217
Ground Truth status: Draft
```

### verify_R06_R10

```text
PASS | CPython 3.13.2
R06: 8 obligations, 29 in-domain fixtures, 3 scope guards, 186651 generated probes, 0 fixed probes
R07: 7 obligations, 32 in-domain fixtures, 6 scope guards, 312 generated probes, 0 fixed probes
R08: 5 obligations, 23 in-domain fixtures, 0 scope guards, 11130 generated probes, 0 fixed probes
R09: 6 obligations, 21 in-domain fixtures, 3 scope guards, 11013 generated probes, 0 fixed probes
R10: 9 obligations, 21 in-domain fixtures, 6 scope guards, 3969 generated probes, 83 fixed probes
Total oracle comparisons: 213284
Ground Truth status: Draft
```

### verify_R11_R15

```text
PASS | CPython 3.13.2
R11: 15 obligations, 52 in-domain fixtures, 3 scope guards, 12468 generated probes
R12: 5 obligations, 18 in-domain fixtures, 7 scope guards, 4368 generated probes
R13: 6 obligations, 19 in-domain fixtures, 7 scope guards, 3072 generated probes
R14: 10 obligations, 25 in-domain fixtures, 6 scope guards, 2272 generated probes
R15: 10 obligations, 28 in-domain fixtures, 0 scope guards, 518 generated probes
Total oracle comparisons: 22840
Ground Truth status: Draft
```

### verify_pilot

```text
PASS | CPython 3.13.2
P01: 3 obligations, 14 in-domain fixtures, 3 scope guards, 51 probes compared with the oracle
P02: 17 feature obligations, 25 in-domain fixtures, 6 scope guards, 34330 probes compared with the oracle
P03: 16 obligations, 28 in-domain fixtures, 4 scope guards, 2612 probes compared with the oracle
Ground Truth status: Draft
```

### check_predicate_tables

```text
R01: PASS | 37043 in-domain inputs (11 fixtures, 17032 probes, 20000 fuzz) | rows 4, raw failure conditions 0 | min row hits 3
R02: PASS | 6836 in-domain inputs (12 fixtures, 729 probes, 6095 fuzz) | rows 4, raw failure conditions 0 | min row hits 1128
R03: PASS | 23915 in-domain inputs (9 fixtures, 3906 probes, 20000 fuzz) | rows 3, raw failure conditions 0 | min row hits 3
R04: PASS | 22026 in-domain inputs (19 fixtures, 2007 probes, 20000 fuzz) | rows 4, raw failure conditions 3 | min row hits 32
R05: PASS | 31276 in-domain inputs (35 fixtures, 11241 probes, 20000 fuzz) | rows 6, raw failure conditions 0 | min row hits 524
R06: PASS | 206680 in-domain inputs (29 fixtures, 186651 probes, 20000 fuzz) | rows 8, raw failure conditions 0 | min row hits 2591
R07: PASS | 20344 in-domain inputs (32 fixtures, 312 probes, 20000 fuzz) | rows 7, raw failure conditions 5 | min row hits 102
R08: PASS | 31153 in-domain inputs (23 fixtures, 11130 probes, 20000 fuzz) | rows 5, raw failure conditions 0 | min row hits 54
R09: PASS | 21926 in-domain inputs (21 fixtures, 11013 probes, 10892 fuzz) | rows 6, raw failure conditions 0 | min row hits 3
R10: PASS | 14930 in-domain inputs (21 fixtures, 4052 probes, 10857 fuzz) | rows 9, raw failure conditions 0 | min row hits 143
R11: PASS | 32520 in-domain inputs (52 fixtures, 12468 probes, 20000 fuzz) | rows 15, raw failure conditions 14 | min row hits 72
R12: PASS | 19912 in-domain inputs (18 fixtures, 4368 probes, 15526 fuzz) | rows 5, raw failure conditions 4 | min row hits 241
R13: PASS | 23091 in-domain inputs (19 fixtures, 3072 probes, 20000 fuzz) | rows 6, raw failure conditions 0 | min row hits 461
R14: PASS | 17439 in-domain inputs (25 fixtures, 2272 probes, 15142 fuzz) | rows 10, raw failure conditions 0 | min row hits 35
R15: PASS | 20546 in-domain inputs (28 fixtures, 518 probes, 20000 fuzz) | rows 10, raw failure conditions 0 | min row hits 44
ALL PASS
```

### mutation_test

```text
R01: {'killed': 19, 'invalid': 1, 'equivalent': 1, 'killed-guard': 2, 'label-only': 1} curated=Counter({'killed': 5}) gaps=0 (1s)
R02: {'killed-guard': 3, 'killed': 16, 'label-only': 2} curated=Counter({'killed': 3}) gaps=0 (12s)
R03: {'killed-guard': 4, 'killed': 18} curated=Counter({'killed': 5}) gaps=0 (5s)
R04: {'killed-guard': 2, 'killed': 19} curated=Counter({'killed': 6}) gaps=0 (1s)
R05: {'killed': 56, 'killed-guard': 2, 'label-only': 1, 'timeout': 1} curated=Counter({'killed': 10}) gaps=0 (91s)
R06: {'killed': 85, 'killed-guard': 2} curated=Counter({'killed': 8}) gaps=0 (5s)
R07: {'killed-guard': 12, 'killed': 56, 'equivalent': 3} curated=Counter({'killed': 7}) gaps=0 (1s)
R08: {'equivalent': 2, 'killed': 34, 'label-only': 2} curated=Counter({'killed': 6}) gaps=0 (1s)
R09: {'killed-guard': 6, 'killed': 44, 'equivalent': 6, 'label-only': 6} curated=Counter({'killed': 5}) gaps=0 (8s)
R10: {'invalid': 2, 'equivalent': 2, 'killed': 70, 'killed-guard': 13, 'label-only': 1} curated=Counter({'killed': 7}) gaps=0 (9s)
R11: {'killed': 222, 'killed-guard': 3, 'accepted': 18} curated=Counter({'killed': 11}) gaps=0 (3s)
R12: {'killed': 62, 'equivalent': 13, 'killed-guard': 6} curated=Counter({'killed': 7}) gaps=0 (18s)
R13: {'killed': 64, 'killed-guard': 4} curated=Counter({'killed': 9}) gaps=0 (15s)
R14: {'killed': 86, 'equivalent': 2, 'killed-guard': 7, 'label-only': 1} curated=Counter({'killed': 9}) gaps=0 (15s)
R15: {'killed': 32} curated=Counter({'killed': 10}) gaps=0 (2s)
Total fixture gaps: 0; unreviewed equivalent mutants: 0
```

### metrics_selftest

```text
SELFTEST PASS: paper figures reproduced (C = 1,1,1,1,3; F = 50,50,50,50,100 %; F(any) = 100 %), 6 broken annotations rejected, duplicates and eligibility handled.
```
