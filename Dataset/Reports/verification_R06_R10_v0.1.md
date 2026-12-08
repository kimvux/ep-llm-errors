# R06–R10 Draft verification report v0.1

Run date 2026-11-25 (Asia/Saigon). The Medium verifier exited successfully on CPython 3.13.2. All five Ground Truth documents remain **Draft**. The program uses local reference inputs and does not invoke a model.

```powershell
python -B Dataset/ReferenceImpl/verify_R06_R10.py
```

| Requirement | Obligations | In-domain fixtures | Scope guards | Generated probes | Fixed probes | Oracle comparisons |
|---|---:|---:|---:|---:|---:|---:|
| R06 | 8 | 21 | 3 | 186,651 | 0 | 186,672 |
| R07 | 7 | 26 | 6 | 305 | 0 | 331 |
| R08 | 5 | 22 | 0 | 11,130 | 0 | 11,152 |
| R09 | 6 | 19 | 3 | 11,013 | 0 | 11,032 |
| R10 | 9 | 21 | 6 | 3,969 | 83 | 4,073 |
| Total | 35 | 109 | 18 | 213,068 | 83 | 213,260 |

Comparisons include fixtures and probes that can share an input. Scope guards check the study input domain separately. The verifier matched 127 Markdown case rows with the exact fixture values and exercised all 35 partition IDs with both fixtures and generated probes.

- R06 compares Gregorian rules to `datetime.date` over a complete 400-year cycle, the study year limits, and oversized integers.
- R07 compares network alignment and accepted notation to strict `IPv4Network` under the canonical-prefix rule. Probes include all 33 prefix lengths. The proposed scope gate has separate guard cases.
- R08 and R09 compare exact acceptance outcomes to finite grids of admissible values. Probes include both sides of the endpoints, hundredth increments, long significant digits and extreme exponents. An additional run under Decimal precision 1 passed both requirements.
- R10 compares the delimiter-based implementation with a grammar-based precedence key and fixed expectations from the SemVer ordering examples and long numeric fields.

The separate R01–R05 verifier passed again with 35,000 oracle comparisons. The Phase A originals and the saved R01–R05 verification snapshot matched their recorded SHA-256 values. A deliberately changed expected value in memory triggered a verification failure. The Main output directory was absent.

The contract sources for R06 and R07 reference Python 3.14. This run used the available CPython 3.13.2 runtime. Independent review is pending on that version difference, the R07 scope gate, and the proposed obligation boundaries. See the [review register](../GroundTruth/review_decisions_R06_R10.md).

## SHA-256 of the verified Draft snapshot

| Workspace-relative path | SHA-256 |
|---|---|
| `Dataset/requirements.md` | `469a88c6aeb4b9b6ab26268b3aa3b00fa0a97cd38959a31b939bac4a23e794fe` |
| `Dataset/protocol_v0.2.md` | `78bb714debacea74de0da6930079dab9143e348aeb0a8e613862c32959800299` |
| `Dataset/GroundTruth/review_decisions_R06_R10.md` | `0f43756d5766dab73b4b91076ae7192b266d09a20f4abc4b3821bab2eee8fd19` |
| `Dataset/GroundTruth/Main/R06.md` | `a084e3898e10efea0203a5d85a002795997ac76f9737af86fcfd1fbc30cb4494` |
| `Dataset/GroundTruth/Main/R07.md` | `4fc318d19a6e28f371afb1e7db45bd9a8a30a1c21de8c27671e5bb726048ddd7` |
| `Dataset/GroundTruth/Main/R08.md` | `12dcfd60fe64379372e57be504fc6ae815b904375f08ec7a055ccd6835e0f77d` |
| `Dataset/GroundTruth/Main/R09.md` | `fa15ce800065fd1e650761feedfdd8ec929b1f437988d0cc9cc54fb3258e5b83` |
| `Dataset/GroundTruth/Main/R10.md` | `2bf89d5da5681fdf9fc3e8f2955adb89416d2c01892f957da7a0817ca32424bc` |
| `Dataset/GroundTruth/Main/cases_R06_R10.json` | `8107b68fb8feda852c742a92de466a120f3dc88b307e7e61bfe3da384564f9b8` |
| `Dataset/ReferenceImpl/README_R06_R10.md` | `f22be9f90150f030a2823b07c104a405cdbba04c4089819b40209e531255e975` |
| `Dataset/ReferenceImpl/oracles_R06_R07.py` | `664a0c2cbd47e8f25d4969a5ea0f93746a9469d536cf90b538bf1cfab8f25906` |
| `Dataset/ReferenceImpl/oracles_R08_R09.py` | `1946922d1302b0e6c4b587b9dfe3cb3bbf664bd7a08be6715548105565e78e42` |
| `Dataset/ReferenceImpl/oracles_R10.py` | `4ad070ab2e8becb4122393e8da0b67f1efaf8af73172535e08ba17ad4d508460` |
| `Dataset/ReferenceImpl/verify_R06_R10.py` | `2306b61001d161358f62ddea5139fb3dce8463509c9e471dd4e9c467f2d886e6` |
