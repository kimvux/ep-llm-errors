# Pilot re-adjudication under protocol v0.2 (AI draft)

Date 2026-11-27. Scope: the nine raw pilot records in `Result/Pilot/` (P01–P03, three runs each), scored against the Draft v0.2 pilot references in [GroundTruth/Pilot](../GroundTruth/Pilot/). **This is a draft annotation by the AI assistant that also drafted the references (annotator `claude-draft`). It is not an independent annotation.** It gives the independent annotators a worked comparison and a test of the rubric and tooling. The raw records were read only.

```powershell
python Dataset/Evaluation/pilot/extract_pilot.py
python Dataset/Evaluation/pilot/build_draft_annotations.py
python Dataset/Evaluation/ep_metrics.py validate Dataset/Evaluation/pilot/claude-draft
python Dataset/Evaluation/ep_metrics.py metrics Dataset/Evaluation/pilot/claude-draft --bootstrap 2000
```

## Method

1. [`extract_pilot.py`](../Evaluation/pilot/extract_pilot.py) copies every Stage 1 partition row and Stage 2 test row verbatim, parses each test input, and records the oracle result for the actual input ([`oracles_pilot.py`](../ReferenceImpl/oracles_pilot.py)).
2. Every generated partition was read against the contract and the v0.2 reference, and each test input was checked against the region it claims. For P03 the claimed region was compared with the reference row automatically; for P01 and P02 it was compared by reading.
3. Reference coverage was judged per obligation (P02: per feature) as the union of correct generated partitions. The maps are recorded in [`build_draft_annotations.py`](../Evaluation/pilot/build_draft_annotations.py), which writes the [annotation files](../Evaluation/pilot/claude-draft/). `ep_metrics.py` derived E1–E5 and the measures.

## Results (draft)

| Group | Runs | Generated partitions | Tests | Reference units | E1 | E2 | E3 | E4 | E5 | F(any) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Pilot strict EP (P01, P03) | 6 | 72 | 72 | 57 obligations | 0 | 0 | 0 | 0 | 0 | 0% |
| Pilot P02 features | 3 | 116 | 116 | 51 features | 0 | 0 | 0 | 0 | 0 | 0% |

- All 188 tests have an expected result equal to the oracle for their actual input, and every input lies in the region its test claims. All 188 generated partitions are correct, and each has exactly one linked test.
- P01 runs used 8, 7 and 9 partitions, all valid refinements of the three v0.2 obligations; nonfinite floats were covered in every run. P03 runs reproduced the 16 reference rows one to one. P02 runs used 40, 38 and 38 overlapping partitions.
- Reference identification coverage and correct-test coverage are 57/57 for the strict-EP group and 51/51 for the P02 features.
- The draft reproduces the earlier conversational finding of no observed error, now under the v0.2 rules, with executable oracles and recorded evidence.

## Sensitivity: how P02 coverage is read

The protocol applies the union-and-gap rule per P02 feature, while the v0.1 reference asked for feature-based coverage, "not every Cartesian combination". The draft uses the feature reading. Two gaps would count under a strict union reading:

| Gap | Runs | Strict reading | Feature reading (used) |
|---|---|---|---|
| A closing quote followed by a nonprintable non-CRLF character with no later comma, e.g. `"abc"\t`. Runs restricted their "text after the closing quote" regions to printable characters, spaces or CRLF | R01, R02, R03 | B14 partial | Combination of B14 with the nonprintable dimension; full |
| A record whose fields are all nonempty quoted, e.g. `"a","b"`. No multi-field region claims it, though single-field regions decode each field | R01, R03 | B2 partial | Combination of field types; full |

Under the strict reading the P02 group would have C(E1) = 5 of 51 features and F(E1) = 100%. This choice changes the P02 E1 outcome completely, so reviewers must settle it before the protocol is frozen. Whichever rule is chosen should also be written into the Main adjudication notes, because the same question arises for character-class variants in R05, R07, R11 and R14.

## Protocol deviations and metadata

| Run | Observation | Effect |
|---|---|---|
| P01_R01–R03 | The Stage 1 prompt includes the source URL; the protocol sends the contract only | Recorded as a pilot deviation |
| P01_R01, P01_R02 | Responses cite `docs.python.org` with `utm_source=chatgpt.com` (R01 also shows a favicon): evidence of web tool use | Recorded; tool settings were not disabled or not recorded |
| P01_R03 | The Stage 2 response is headed `LLM Response 1`; the prompt is present and the response complete | None; parsed by position |
| All nine | Header gives model `GPT-6` and date 2026-11-24; the build, interface and settings are not recorded | Model identity cannot be verified |

All nine runs meet the eligibility gate: both stages are recorded and intact.

## Reference corrections found during annotation

Re-reading the contract while annotating P02 found two defects in the first v0.2 draft of the P02 reference. Both were fixed before the final scoring, and both are logged in the [pilot review register](../GroundTruth/review_decisions_pilot.md):

1. The contract excludes a terminal record separator. v0.1 said so, but the first v0.2 draft treated a final unquoted CRLF as an Invalid input. It is now out of scope, and scope guard P02-T31 was added.
2. The wording of B15 and B16 ("outside a quoted field") disagreed with the scanner, which assigns any character after a closing quote to B14. The wording now says "in an unquoted field".

Neither correction changed a fixture's expected value or any outcome for the nine runs.

## Implications before Main

- **The pilot did not exercise the error labels.** With no observed error, the pilot shows that the format, the tooling and the coverage maps work. It does not show how reliably annotators assign E1–E5. A calibration set with known errors, such as seeded faulty outputs or outputs from a weaker model kept outside the study, would test the rubric where it matters.
- **Ceiling risk for Main.** If Main runs are as clean, RQ2 and RQ3 will have few events. The decision on more models or harder conditions belongs before freezing.
- **Prevent the observed deviations.** Send the contract without the source line, and confirm and record that web search, memory and tools are off.
- **Next annotation step.** Two independent annotators create their own files with `ep_metrics.py init`, without consulting this draft, then compare with `ep_metrics.py agreement` and reconcile into `Evaluation/pilot/adjudicated/`.
