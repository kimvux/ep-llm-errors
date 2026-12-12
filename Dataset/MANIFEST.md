# Existing project inventory

Audit date 2026-11-24 (Asia/Saigon). The paths below are relative to the existing project root. The table records the 26 files found before Phase A additions. Dates in the second column are filesystem last-write timestamps in UTC. These timestamps describe the audited copies. Run dates are recorded separately using the embedded headers, whose timestamps and chat provenance were not independently confirmed. SHA-256 values were computed over the original bytes.

All existing paths named as source assets in the v2 handoff were found. Both handoff files are present. The v2 file governs this work. The earlier suggested root `README.md`, ZIP, and `data/`, `raw_runs/`, `paper/`, and `ground_truth/` paths were absent. The workspace has no local Git metadata. The hierarchy below includes the Phase A and B additions.

```text
EP LLM/
├── Dataset/
│   ├── GroundTruth/
│   │   ├── Main/
│   │   │   ├── R01.md, R02.md, R03.md, R04.md, R05.md
│   │   │   └── cases_R01_R05.json
│   │   └── review_decisions.md
│   ├── ReferenceImpl/
│   │   ├── README.md
│   │   ├── dotnet_oracles.ps1
│   │   ├── oracles.py
│   │   └── verify_R01_R05.py
│   ├── Reports/verification_R01_R05_v0.1.md
│   ├── Result/Pilot/
│   │   ├── example_pilot.md
│   │   ├── P01_Run01.md, P01_Run02.md, P01_Run03.md
│   │   ├── P02_Run01.md, P02_Run02.md, P02_Run03.md
│   │   └── P03_Run01.md, P03_Run02.md, P03_Run03.md
│   ├── MANIFEST.md
│   ├── pilot_ground_truth.md
│   ├── protocol.md
│   ├── protocol_v0.2.md
│   ├── requirements.md
│   └── run_log.csv
├── 2406.04531v2.pdf
├── 2412.03693v1.pdf
├── 2505.09830v1.pdf
├── 2510.03641v1.pdf
├── CODEX_HANDOFF_LLM_EP_RESEARCH_2026-11-24.md
├── CODEX_HANDOFF_LLM_EP_RESEARCH_2026-11-24_v2.md
├── download.png
├── Equivalence_Partitioning_Errors_IEEE_Draft.docx
├── Equivalence_Partitioning_Errors_IEEE_Draft.pdf
├── Equivalence_Partitioning_Errors_IEEE_Revised.docx
├── Phan-tich-EP-LLM-theo-4-bai-duoc-chon.docx
└── Phan-tich-LLM-Equivalence-Partitioning.docx
```

## SHA-256 inventory

| Verified relative path | Last write UTC | Provenance and role | SHA-256 |
|---|---|---|---|
| `2406.04531v2.pdf` | 2026-11-04 12:44:55 | Literature PDF · Wang et al., *TestEval: Benchmarking Large Language Models for Test Case Generation* | `4dceb784a7edd4a9afdf68c8603ab75d047815db276520cdf06eec6a0dfd3a25` |
| `2412.03693v1.pdf` | 2026-11-04 14:05:15 | Literature PDF · Bhatia et al., *System Test Case Design from Requirements Specifications: Insights and Challenges of Using ChatGPT* | `508e96187e02825cad1f2db5c0449beac80e2d825fdf53145548f9250a7a1a40` |
| `2505.09830v1.pdf` | 2026-11-04 09:44:18 | Literature PDF · Rodríguez, Rossi and Fernandez, *Evaluating Large Language Models for the Generation of Unit Tests with Equivalence Partitions and Boundary Values* | `7306b87342fceab1e176a161cdf0f23902961708c791394ecb86e809deebbff8` |
| `2510.03641v1.pdf` | 2026-11-05 11:16:19 | Literature PDF · Masuda et al., *Generating High-Level Test Cases from Requirements using LLM: An Industry Study* | `5b0089fef8d112612f10b2b3d233b25a2e6d20481f3f5b69531d75289969460f` |
| `CODEX_HANDOFF_LLM_EP_RESEARCH_2026-11-24_v2.md` | 2026-11-24 15:09:41 | Active handoff · dated 2026-11-24 in the text | `4652b578df93a651f54f101b65f8013c766109c3b13d0ab943f96cfac857894a` |
| `CODEX_HANDOFF_LLM_EP_RESEARCH_2026-11-24.md` | 2026-11-24 15:03:01 | Earlier handoff · dated 2026-11-24 in the text | `4142f63c39292aa538c1e2d231b9e33d377c98a471e488c8603aecf1635b0ab9` |
| `Dataset/pilot_ground_truth.md` | 2026-11-17 23:59:40 | Researcher reference · pilot v0.1 Draft | `84850ed7a563fdeb39cc85cb577dbc7c3931783a2ebccee2cb7f99f963a9eedc` |
| `Dataset/protocol.md` | 2026-11-17 23:59:42 | Historical pilot procedure | `9c278fcb7897065138fe16cf883a5c89a43ff180c3411458a4c6a04e555bc0d2` |
| `Dataset/requirements.md` | 2026-11-17 23:59:42 | Researcher-adapted contracts · v0.1, stated source access 2026-11-18 | `469a88c6aeb4b9b6ab26268b3aa3b00fa0a97cd38959a31b939bac4a23e794fe` |
| `Dataset/Result/Pilot/example_pilot.md` | 2026-11-24 10:55:30 | Placeholder template · separate from the nine run records | `de68caa7cdeda0e91ef9019f7ddf169cfd60a5e83ae09c77cceb18e2535aded5` |
| `Dataset/Result/Pilot/P01_Run01.md` | 2026-11-24 11:14:44 | Raw pilot record · model output with researcher metadata | `50703c08c8b744a999fcae0057655e16c49b3752dc743d4d4101ede3d6533a66` |
| `Dataset/Result/Pilot/P01_Run02.md` | 2026-11-24 11:14:34 | Raw pilot record · model output with researcher metadata | `19170d70fba33ae666562752d79e2e9f162d219aa18e0ae848d7fcf63e2eb8e3` |
| `Dataset/Result/Pilot/P01_Run03.md` | 2026-11-24 11:14:32 | Raw pilot record · model output with researcher metadata | `1290f99e7c56e48ef0cad908873f348fe3b5a1d338240453b821d57036603fbb` |
| `Dataset/Result/Pilot/P02_Run01.md` | 2026-11-24 14:20:17 | Raw pilot record · model output with researcher metadata | `535fb368dc855b2b3dab3d8e675ffdc7c38acfba07207e8367e640f9108f950d` |
| `Dataset/Result/Pilot/P02_Run02.md` | 2026-11-24 14:20:14 | Raw pilot record · model output with researcher metadata | `31d94b65d35df5014564d3e156ae83a39f9364177fca9ca9e0d1f6c5dd9dfd28` |
| `Dataset/Result/Pilot/P02_Run03.md` | 2026-11-24 14:20:13 | Raw pilot record · model output with researcher metadata | `05c23a8913baf0a942639612d94fab734d5ada3b52316eb01e341781553ec69b` |
| `Dataset/Result/Pilot/P03_Run01.md` | 2026-11-24 14:20:37 | Raw pilot record · model output with researcher metadata | `4c3526c7ea37f203be270ebd86f95af1945476c33720b8479c8e10c5deeb56f4` |
| `Dataset/Result/Pilot/P03_Run02.md` | 2026-11-24 14:20:36 | Raw pilot record · model output with researcher metadata | `3e9dedf59baaf815f4afe0b1486b2a3461934e92786b9238bda2c6f2ec7b6a21` |
| `Dataset/Result/Pilot/P03_Run03.md` | 2026-11-24 14:20:35 | Raw pilot record · model output with researcher metadata | `5cb7e212875b6eeba93aa139379a78b8223f1890e53e798706ef73d8e8769dec` |
| `Dataset/run_log.csv` | 2026-11-17 23:59:42 | Researcher tracking template · unaudited evaluation fields | `b75f862e6281826b2de990f3f2161d28416a4c31fab72ad66a2572f31daf266d` |
| `download.png` | 2026-11-04 12:40:28 | Root image · origin and content unassigned in this audit | `27524ecbf9497bae9bb5f4c1cfacb3b4e9ff11a2e42c563fee6ac3c27dac8c7e` |
| `Equivalence_Partitioning_Errors_IEEE_Draft.docx` | 2026-11-24 11:36:19 | Previous editable manuscript | `c482488fd1fcdf99ee01e085eee09e7f8d042d224f8be99c63217740f8fc113a` |
| `Equivalence_Partitioning_Errors_IEEE_Draft.pdf` | 2026-11-05 15:17:25 | Earlier manuscript export · PDF properties contain template metadata | `31edd5448e48b88bd66faafb01834e603706668c90d64f091e15f4a8304b7be3` |
| `Equivalence_Partitioning_Errors_IEEE_Revised.docx` | 2026-11-24 11:42:31 | Current manuscript · scoring authority for this proposal | `e52c90b9e55144752144de8dd4bd5752d45ecb9f80c042ca758edda8e1e25f14` |
| `Phan-tich-EP-LLM-theo-4-bai-duoc-chon.docx` | 2026-11-04 12:56:49 | Research notes · reviews the four inventoried papers and proposes a design | `a7793d7d2b3c3d6c94edbcae3619483c0d943490725d75efce90a94de97bb437` |
| `Phan-tich-LLM-Equivalence-Partitioning.docx` | 2026-11-04 12:25:03 | Research notes · earlier exploratory analysis with a partly different literature set | `c837fd2b1cfa4bdecb16f394c091dbbe298c1cb6dac16f63d7cbfb5c3c3f7227` |

## Derived pilot metadata

The three identifiers in each row come from the filename, the source header, and the corresponding slot in the tracking template. `GPT-6` and `2026-11-24` appear in all nine raw headers. The exact model build, actual timestamps, and tool configuration lack independent evidence. Stage 1 source-link presence below refers only to the recorded prompt block.

| Raw filename | Embedded ID | Tracking slot | Embedded requirement name | Stage 1 source link | Stage 2 record |
|---|---|---|---|---|---|
| P01_Run01.md | P01_R01 | P01-1 | Factorial | Present | Prompt and response heading present |
| P01_Run02.md | P01_R02 | P01-2 | Factorial | Present | Prompt and response heading present |
| P01_Run03.md | P01_R03 | P01-3 | Factorial | Present | Prompt present. Response heading says `LLM Response 1` at line 65 |
| P02_Run01.md | P02_R01 | P02-1 | CSV Record Parser | Absent | Prompt and response heading present |
| P02_Run02.md | P02_R02 | P02-2 | CSV Record Parser | Absent | Prompt and response heading present |
| P02_Run03.md | P02_R03 | P02-3 | CSV Record Parser | Absent | Prompt and response heading present |
| P03_Run01.md | P03_R01 | P03-1 | Gilded Rose Inventory Update | Absent | Prompt and response heading present |
| P03_Run02.md | P03_R02 | P03-2 | Gilded Rose Inventory Update | Absent | Prompt and response heading present |
| P03_Run03.md | P03_R03 | P03-3 | Gilded Rose Inventory Update | Absent | Prompt and response heading present |

- The files on disk supersede v2 Appendix D for these details. P01 IDs are distinct, P01 dates are populated, and P02 and P03 have the requirement names above. P01 Run03 contains the Stage 2 prompt text at line 63 and has a mislabeled response heading. The source links in all three recorded P01 Stage 1 prompts differ from the historical protocol. Documentation links appear in P01 Runs 01 and 02, and Run01 also contains a favicon URL at line 77. These artifacts establish text presence only. They leave tool use undetermined.
- `example_pilot.md` has bracketed placeholders in the requirement, both prompts and both response blocks, plus a placeholder date. Its role is a recording template. The embedded P01 metadata matches the template's example slot.
- `run_log.csv` contains 54 unique slots, 9 pilot and 45 planned Main. The header declares 23 fields and all 54 rows have 22, so a positional reader sees the trailing `output_path` field as missing. All evaluation fields are blank. A derived log can explicitly fill column 23 from the filename mapping for the pilot. Phase A does not infer any missing score or adjudicate pilot results.

## Document reconciliation

- With line endings and surrounding whitespace normalized, the three dataset Markdown originals match v2 Appendices A–C. `requirements.md` governs the adapted input domains and behavior.
- The current IEEE Word draft describes the RQs as affected runs, affected eligible units, and within-run co-occurrence. Its refinement and taxonomy sections define E1 by full reference coverage and E3 per correct generated unit. Its duplicate-control section allows E1 and E3 to co-occur. The original pilot reference uses E3 per correct reference partition. The earlier Word manuscript already contains a refinement passage but retains conflicting older language in the E1/E3 taxonomy and denominators. Its PDF export presents the earlier reference-matching language.
- The revised manuscript's study-design paragraph still describes one recorded response to one fixed request. The saved pilot artifacts and the two prompt blocks in the handoff support defining a run as one requirement in one conversation with two stages. The v0.2 proposal uses that definition.
- The historical protocol routes annotation through the old pilot reference and proposes assessable-run denominators by error type plus fully assessable runs overall. The current IEEE equations (5)–(8) use a common eligible-run denominator within a group and report type assessability separately. The proposed operational rule and pending eligibility decisions are recorded in [protocol v0.2](protocol_v0.2.md).
- P02's B1–B17 are overlapping features. The v0.2 proposal records them in a separate feature denominator, including for partial E1. The original protocol's generic coverage figures require this distinction before aggregation.
- The IEEE Results, Conclusion and References sections are placeholders. Its worked example is hypothetical. The two Vietnamese analysis files inform the study design. Their literature discussion and proposed analyses are contextual evidence.

## Additions under Dataset

- Phase A adds this inventory and [protocol v0.2](protocol_v0.2.md).
- Phase B adds five review documents and one JSON case file under `GroundTruth/Main/`, the review register under `GroundTruth/`, and the executable checks under `ReferenceImpl/`. The check report is under `Reports/`.
- The planned R06–R15 references, adjudicated pilot data, and Main run artifacts are outside this phase.
- On 2026-11-26 the contracts moved to v0.2 (R07, R11, R12, R14 clarified) and the v0.1 text was archived as `requirements_v0.1.md`. R07 and R12 fixtures, oracles and the R06–R15 fixture versions were updated, and protocol v0.2 gained the out-of-scope annotation rule. The SHA-256 tables above and in the v0.1 verification reports describe the earlier snapshots. Decisions are logged in the review registers.
- Also on 2026-11-26, mutation testing and a partition-table check were added under `ReferenceImpl/` (`qa_common.py`, `mutation_test.py`, `domain_mutants.py`, `predicate_tables.py`, `check_predicate_tables.py`). They led to 37 new boundary fixtures across R05–R15, recorded in the review registers and the [QA report](Reports/qa_mutation_predicate_v0.2.md).
- On 2026-11-27 the pilot references moved to v0.2 under `GroundTruth/Pilot/` (P01–P03, fixtures, `review_decisions_pilot.md`), with `ReferenceImpl/oracles_pilot.py` and `verify_pilot.py`. `pilot_ground_truth.md` v0.1 is unchanged. `Evaluation/` now holds the annotation format, `ep_metrics.py` and its self-test; no pilot or Main annotation exists yet.
- Also on 2026-11-27, an AI draft re-annotation of the nine pilot runs was added: `Evaluation/pilot/extract_pilot.py`, `build_draft_annotations.py`, `extracted/` and `claude-draft/`, with the [pilot report](Reports/pilot_readjudication_v0.2.md) and `Reports/pilot_metrics_claude_draft.*`. Independent annotations are still pending.
- On 2026-12-07 `model_setup.md` was added. It records the pilot model (GPT-6) and the candidate second model `qwen3.5:4b` run locally with Ollama, with digest, quantization, default sampling parameters and the runtime environment. The number of models and the thinking mode are still open.
- On 2026-12-08 `Dataset/`, the current manuscript (`Equivalence_Partitioning_Errors_IEEE_Revised_v2.docx`), `idea.md` and `LLM_EP_Literature_References.md` moved into the git repository `EP LLM/repo/`. The literature PDFs, earlier drafts, handoff files and Vietnamese analysis documents listed in the inventory above stay in the parent folder and are not committed. The inventory paths and hashes above describe the 2026-11-24 layout. After the move all verifiers, the partition-table check, mutation testing and the metrics self-test pass unchanged.
- On 2026-12-09 the model design was fixed: Claude Sonnet 5.5 through claude.ai (Free plan, run by hand) and `qwen3.5:4b` through the Ollama API (run by script), with thinking off for both. ChatGPT is not used for Main because the free plan does not show which model answers. The `GPT-6` label in the nine pilot records is kept as recorded but is unverified; pilot files are unchanged.
- Also on 2026-12-09 the Main run kit was added under `Runner/` (`runkit.py`, `make_sonnet_files.py`, `run_qwen.py`, `sync_run_log.py`, `README.md`), and [protocol v0.2](protocol_v0.2.md) gained the amendment on models, prompt content, run IDs, technical failures, linkage of out-of-scope tests, blinding and the freeze gate. The 48 Sonnet run files under `Result/FormatCheck/sonnet/` and `Result/Main/sonnet/` were generated with prompts and contracts filled in and responses empty. `run_log.csv` gained run-metadata columns; its 45 empty single-model Main rows were replaced by 90 Main rows (`R01-S-1` … `R15-Q-3`), six format-check rows and the trial row `P01-Q-T0`, so its SHA-256 no longer matches the inventory above. The header of `Result/Pilot/test_ollama.md` was relabeled `P01-Q-T0`; its responses are unchanged.
- On 2026-12-09 the qwen format check (`P01-Q-F` … `P03-Q-F`) was run with `Runner/run_qwen.py`: all six stages ended with `done_reason = stop` and no thinking text. Because `P02-Q-F` and `P03-Q-F` restate their Stage 2 tables after self-correction, the protocol amendment gained a rule that only the last complete revision of a table is assessed.
- Also on 2026-12-09 the freeze tooling was added under `Freeze/` (`freezekit.py`, `run_checks.py`, `make_review_forms.py`, `freeze.py`, `README.md`), with 18 review forms and a protocol approval form under `GroundTruth/Review/`. `verify_R01_R05.py` gained `--skip-dotnet`. All automated checks passed on CPython 3.13.2 without PowerShell 7 ([report](Reports/code_verification_2026-12-09.md)); P02, P03, R04, R05 and R08–R15 moved to VERIFIED_BY_CODE. R01 and R02 wait for the .NET comparison, and P01, R03, R06 and R07 for Python 3.14 or a group decision on the runtime difference. `Runner/run_qwen.py` now also runs `freeze.py verify` before Main runs.
- A second run of `Freeze/run_checks.py` on 2026-12-09 used CPython 3.14.10 and PowerShell 7.7.0 on .NET 11.0.0 ([report](Reports/code_verification_2026-12-09_2.md)). All checks passed, and P01, R01–R03, R06 and R07 moved to VERIFIED_BY_CODE, so all eighteen references are now VERIFIED_BY_CODE and wait for human review. The R01 and R02 contracts cite the .NET 10 documentation; the .NET comparison ran on .NET 11. `run_checks.py` no longer overwrites a report of the same day.
- Also on 2026-12-09 the group decided not to have two annotators label the pilot runs before the freeze. The protocol amendment records the decision and how unsettled cases are handled, the protocol approval form `GroundTruth/Review/review_protocol.md` was regenerated (unfilled) with the new items, and the construct validity paragraph of the manuscript gained one sentence on the limitation.
- Also on 2026-12-09 the review procedure changed: the authors review the references, preferably in a group meeting, instead of a reviewer independent of the draft. The forms (regenerated, unfilled) now record the reviewers' own partition written before reading the reference, the participants and any use of AI tools; `Freeze/review_guide.md` explains the steps, and `freeze.py` gained `rehash`. The protocol amendment and the shared register record the change, and the construct validity paragraph of the manuscript now states that the references were drafted with LLM-based assistants, how they were reviewed, and the shared-provider risk for Claude Sonnet 5.5.
- Also on 2026-12-09 PR #1 added an AI pre-review under `Reports/ai_prereview/` (report and `recheck_fixtures.py`, 421/421 in-scope fixtures recomputed). The group kept all references unchanged on its nine discussion points (shared register, log 0.6). Because the single reviewer read the report before reviewing, the protocol amendment, the regenerated protocol form (item P13) and the manuscript now say that one author reviewed the references with an AI pre-review.
- Later on 2026-12-09 an LLM-based assistant reviewed all eighteen references (`Reports/ai_prereview/`: report, `recheck_fixtures.py`, `reviewed_files.json`, `decisions.md`), and the review procedure changed again, pending approval on the protocol form: the authors do not review the individual references. `freezekit.py` and `freeze.py` gained the status REVIEWED_BY_AI and `mark-ai-reviewed`, `freeze.py check` requires a group decision on every point the AI review raised, and the AI review record is part of the locked file set. The protocol amendment, the shared register, the approval form (regenerated, unfilled, now P1–P14) and the abstract, reference-check and construct validity paragraphs of the manuscript state that no author reviewed the individual references.
- The branch `ai-review-route` was merged into `main` on 2026-12-09. It replaces the single-author review described in the previous entry: no author reviews the individual references, an LLM-based assistant does (status REVIEWED_BY_AI). The group's decision to keep all references unchanged on the nine points is recorded in `Reports/ai_prereview/decisions.md` and in the shared register (log 0.7).
- On 2026-12-10 PR #2 added the Sonnet Main runs R01-S-1 … R05-S-3 (run by M2 on 2026-12-10). Protocol deviation: the Sonnet format check (`P01-S-F` … `P03-S-F`) had not been run before these Main runs; it is run afterwards and noted in its files. The frozen protocol is not edited for this; the deviation is reported with the results.
- On 2026-12-10 `Evaluation/blind.py` and `Evaluation/annotation_guide.md` were added: blinded copies of the Main runs with random codes, annotation templates per annotator, a key kept outside the repository (its SHA-256 in the manifest), and unblinding of the adjudicated annotations into per-model folders. They are new files; no locked file changed (`freeze.py verify` lists them as new).
- On 2026-12-12 PR #3 added the Sonnet Main runs R11-S-1 … R15-S-3 (M4), recorded with thinking on (effort Medium). The group confirmed that claude.ai offers no way to turn thinking off for Sonnet 5.5, so the `Thinking: off` recorded in R01–R05 (M2) and in the Sonnet format check was wrong; those 18 headers were corrected to `on`, with a note in Incidents. Responses are unchanged. All Sonnet runs therefore use thinking and all qwen runs do not, which differs from the plan in `model_setup.md` (thinking off for both) and the protocol amendment; the frozen protocol is not edited, and the difference is reported with the results.
