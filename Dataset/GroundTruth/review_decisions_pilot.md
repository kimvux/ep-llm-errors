# Pilot Ground Truth review decisions v0.2

Opened 2026-11-27. The pilot references P01–P03 move from [pilot_ground_truth.md v0.1](../pilot_ground_truth.md) (kept unchanged) to [GroundTruth/Pilot](Pilot/) at v0.2. All three remain **Draft**. The [Simple batch register](review_decisions.md) defines the status transitions. They were built from the contracts and sources only; the nine pilot outputs were not consulted.

| Requirement | Status | Automated evidence | Decision pending independent review |
|---|---|---|---|
| [P01](Pilot/P01.md) | FROZEN | Classifier equals `math.factorial` on all fixtures and probes | **Granularity:** seven v0.1 classes A1–A7 become three behavioral obligations (n!, ValueError, TypeError), with the old classes kept as fixtures. Confirm, or restore A1–A7. Confirm that nonfinite floats are in scope and raise TypeError. |
| [P02](Pilot/P02.md) | FROZEN | Scanner equals a separate grammar and decoder on 37,448 strings; every in-domain string has at least one feature; defects occur exactly for rejected strings | Confirm the B1–B17 predicates, the standalone CR/LF scope rule, B11 limited to unquoted fields, a space after a closing quote as B14, and DEL as nonprintable. Features remain a separate stratum. |
| [P03](Pilot/P03.md) | FROZEN | Decision table equals the kata's starter `update_quality` on 2,612 inputs | Confirm the bound-equality rule and that out-of-range inputs are labeled out of scope, not credited as negative classes. |

## Rubric change resolved by v0.2

v0.1 defined E3 as "a correctly identified *reference* partition has no assigned test". The pilot references now use the protocol v0.2 rule: E3 applies to each correctly identified *generated* partition or subpartition without a linked test. E1 applies to reference obligations not fully covered by the union of correct generated regions, recorded as partial or absent. The annotation format and the scoring script in [Evaluation](../Evaluation/README.md) implement these rules.

## Decision log

| Version | Date | Affected IDs | Decision |
|---|---|---|---|
| 0.1 | 2026-11-17 | P01 A1–A7, P02 B1–B17, P03 C01–C16 | Original Draft reference in `pilot_ground_truth.md`. |
| 0.2 | 2026-11-27 | P01-A–C, P02-B1–B17, P03-C01–C16 | Separate reference files, fixtures (`cases_P01_P03.json`), oracles (`oracles_pilot.py`) and verifier (`verify_pilot.py`). P01 regrouped by behavior with an explicit mapping. P02 feature predicates and P03 formulas made precise. Verifier passed on CPython 3.13.2 and rejected three deliberately corrupted fixtures. Researcher sign-off pending. |
| 0.2a | 2026-11-27 | P02 domain, P02-B14–B16, P02-T31 | Found while drafting the pilot re-annotation: the terminal record separator is out of scope as the contract states (scope guard P02-T31 added), and the B15/B16 wording now matches the scanner (unquoted fields; characters after a closing quote are B14). No fixture expectation changed. Open decision: feature reading versus strict union reading of P02 coverage (see the [pilot report](../Reports/pilot_readjudication_v0.2.md)). Researcher sign-off pending. |
| 0.3 | 2026-12-09 | P02, P03 | VERIFIED_BY_CODE: all automated checks passed on Python 3.13.2 ([report](../Reports/code_verification_2026-12-09.md)). |
| 0.4 | 2026-12-09 | P01 | VERIFIED_BY_CODE: all automated checks passed on Python 3.14.10 ([report](../Reports/code_verification_2026-12-09_2.md)). |
| 0.5 | 2026-12-09 | P01, P02, P03 | REVIEWED_BY_AI: reviewed by Claude (claude-fable-5-2), an LLM-based assistant on 2026-12-09 at commit `9d082c9` ([record](../Reports/ai_prereview/README.md)). No author reviewed these references individually. |
| 0.6 | 2026-12-09 | P01, P02, P03 | FROZEN as `gt-freeze-v1`; signed by M1 (2026-12-09), M2 (2026-12-09), M3 (2026-12-09), M4 (2026-12-09); hashes in [FREEZE.md](FREEZE.md). |
