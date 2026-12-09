# Two-stage evaluation protocol v0.2

**Proposal dated 2026-11-24.** The study contracts are in [requirements.md](requirements.md). This proposal applies the refinement rules and equations from the revised IEEE draft. [The original protocol](protocol.md) and [pilot reference](pilot_ground_truth.md) retain the historical wording and records. Pilot results remain provisional.

## Run procedure

Use one fresh conversation per repetition and both stages in that conversation. Record run and requirement IDs, contract and prompt versions, actual date, model and available build information, interface, and observable generation settings. Disable search, memory and external tools when possible and record deviations or unknown settings. Preserve both prompts and responses verbatim. Send only the exact scoped contract after the Stage 1 instruction. Source URLs, Ground Truth and earlier runs are researcher-side materials. Send Stage 2 after Stage 1 with its context retained.

**Stage 1**

```text
Analyze the following software requirement using Equivalence Partitioning. Identify valid and invalid partitions as applicable, including interactions. Return a table with partition ID, precise input condition, and expected behavior. Do not generate test cases yet. Do not assume unspecified behavior.
[Append the exact requirement contract here]
```

**Stage 2**

```text
Generate one representative test case per partition you identified. Return partition ID, concrete inputs and expected output. Do not add or modify partitions. If impossible, state why.
```

## Annotation

Canonicalize semantic duplicates within a run before scoring. Preserve original IDs and text, the duplicate mapping and explicit linkage evidence. Consolidate equivalent region-and-behavior assertions and equivalent tests with the same claimed linkage, concrete input and expected result. Distinct claimed links can change E4 eligibility or correctness and must be retained. Resolve ambiguous interpretation with independent reviewers and document the evidence, ruling and remaining assessability.

| Code | Eligible unit | Error decision |
|---|---|---|
| E1 | Reference obligation with assessable Stage 1 evidence | Let C be the union of correctly identified generated regions. For each reference region R with nonempty R ∖ C, record one E1 and the gap. Mark coverage partial when R intersects C, absent otherwise. Test inputs provide no Stage 1 evidence. |
| E2 | Assessable generated Stage 1 assertion | Record an incorrect, incoherent or out-of-domain condition, classification or behavior, except for explicitly excluded inputs (below). Evaluate each generated region independently against the contract over its full stated domain. A valid finer region or a coherent merged region with correct behavior throughout can contribute to coverage. |
| E3 | Correct generated Stage 1 partition or subpartition with assessable linkage | Record absence of a linked Stage 2 test. A linked test with input or output errors still establishes linkage. Sibling tests do not satisfy the link. |
| E4 | Generated test with assessable input and applicable linkage evidence | Record missing or malformed input in an identifiable test, out-of-domain input other than an explicitly excluded input (below), or input outside the claimed region. An explicit rejection within the contract is a valid negative test. For unlinked tests record a linkage issue and judge independently assessable input validity. |
| E5 | Generated test with supplied expected result and evaluable actual input | Compare the expected result with the oracle for the actual input. Record missing results as incomplete and undefined oracles as NA. E4 and E5 can co-occur when an input belongs to a different in-domain region. |

Use one record per `(run_id, error_type, unit_id)`. Store window or line evidence, predicate and behavior mappings, gap explanations, and a rationale for NA. E1 and E3 can co-occur when a reference obligation is only partly covered and a correct generated region lacks a test. Tests linked to an E2 region can have independently assessable E4/E5 outcomes.

**Explicitly excluded inputs (amendment 2026-11-26).** An input is explicitly excluded when the contract itself names it as excluded or outside the input domain, for example IPv6, dotted masks and omitted-prefix addresses in R07, or comma lists and `bytes=`/`Range:` forms in R14. A generated Stage 1 assertion whose whole condition lies within explicitly excluded inputs is recorded with the label `out_of_scope` instead of E2. It is NA for E2 and E3 and contributes no coverage. A test whose input is explicitly excluded is recorded as `out_of_scope` and is NA for E4 and E5. A region that mixes in-domain and explicitly excluded inputs is judged under E2 on its in-domain part only. Report the number of `out_of_scope` units per run next to the error rates. Inputs outside the domain that the contract does not explicitly exclude, such as a wrong type when the contract states the type, remain out-of-domain under E2 and E4.

Report reference identification coverage as the number of fully identified obligations divided by the reference denominator, with partial and absent reported separately. Report correct-test coverage as obligations with at least one concrete test in the region that links to a correctly identified generated partition, satisfies its claimed region, and has the correct expected result. Record incidental correct examples separately. A representative test establishes that an obligation was exercised, while Stage 1 coverage requires the full region.

## P02 feature denominators

Treat B1–B17 as overlapping feature obligations. During pilot re-adjudication define each feature's precise input and behavior predicate, including output evidence for acceptable records and explicit rejection for negative features. Apply E1 per feature using the same union and gap rule. A single generated region or test can contribute to several features when it satisfies their predicates. Report P02 identification and correct-test coverage against the 17 features per assessable run. Keep its feature-level E1 and reference coverage denominators separate from strict EP denominators. Retain generated-unit E2–E5 definitions and show P02 as its own pilot stratum. Counts of generated partitions and counts of reference features describe different units.

The feature predicates are now defined in [GroundTruth/Pilot/P02.md](GroundTruth/Pilot/P02.md) (2026-11-27). The annotation format and the scoring script that implement this protocol are in [Evaluation](Evaluation/README.md).

## Frequencies and assessability

For run r and type k, let U(r,k) be the assessable unique units and c(r,k) the number affected. Report C(k) = Σ c(r,k), D(k) = Σ |U(r,k)|, and Q(k) = 100 × C(k) / D(k) when D(k) is positive. Report NA at a zero denominator. Preserve empty opportunity sets, unavailable evidence, and unusable data as distinct states.

Within each reported group, use the same N eligible runs for observed F(k) and F(any). F(k) is 100 × the number of runs with c(r,k) > 0 divided by N. F(any) uses the number of eligible runs with any observed E1–E5 as its numerator. Report NA when N is zero. Report the number of runs with assessable opportunities for each type and the reasons for missing evidence next to these rates. For RQ3 report pairwise counts of eligible runs containing both labels, with N shown. Avoid pooling pilot and Main when the methodology differs. Repetitions are clustered by requirement.

The proposed eligible-run gate requires both stage outcomes to be recorded and sufficiently intact for assessment. Log technical failures and missing artifacts outside the rate denominator with reasons. A complete, identifiable model response may explicitly refuse, omit a partition or supply no tests. Assess the observable omissions according to the rubric and preserve incomplete fields and types as applicable. A parseable stage with no relevant units can produce zero opportunities. Finalize the transport-failure, empty-response, and assessability rules and reconcile them against real pilot examples before freezing the protocol.

## Amendment 2026-12-09: models and Main run procedure

**Models.** Main uses two models: Claude Sonnet 5.5 through claude.ai (Free plan, operated by hand) and `qwen3.5:4b` through the local Ollama API (operated by script, `Runner/run_qwen.py`). Thinking or extended thinking is off for both, and web search and memory are off for Sonnet. Configurations are recorded in [model_setup.md](model_setup.md). The nine pilot runs used ChatGPT on the web; their `GPT-6` label could not be verified from the interface. Report every rate per model; a comparison between the two models is descriptive.

**Prompt content.** Send the Stage 1 instruction, a line break, and the contract paragraph from [requirements.md](requirements.md) up to but not including its `Source:` sentence. The pilot prompts included the source sentence (a recorded pilot deviation). `Runner/runkit.py` builds the prompts from this file and from requirements.md, so the text sent by hand and by script is identical.

**Run IDs and files.** Main run IDs are `R01-S-1` … `R15-S-3` for Sonnet and `R01-Q-1` … `R15-Q-3` for qwen. Files are `Result/Main/<sonnet|qwen>/R01_Run01.md`; the qwen runner also stores the raw API responses under `Result/Main/qwen/raw/`. Before Main, each model answers P01–P03 once (`P01-S-F`, `P01-Q-F`, files under `Result/FormatCheck/`). These format-check runs confirm that the model returns both stages and that the run procedure works. They are not scored or pooled with pilot or Main, and they cannot lead to changes in contracts, prompts or references. The earlier qwen trial in the Ollama app with thinking on is `Result/Pilot/test_ollama.md` (`P01-Q-T0`), kept for the record only. `Runner/sync_run_log.py` copies each file's header into [run_log.csv](run_log.csv), so runners do not edit the log by hand.

**Technical failures.** A run attempt fails technically when the interface or connection errors, a response is empty, a response stops before it is complete (the qwen runner reports `done_reason = length`; a web response that stops mid-table), or a stage cannot be sent. A failed attempt is logged with its reason and excluded from all denominators, and the run is repeated in a new conversation with `attempt` increased by one, at most three attempts. Do not send "continue" or any other extra message. When a usage limit stops a run after Stage 1 is complete, send Stage 2 later in the same conversation and note the delay; this is not a failure. A complete response that refuses, omits partitions, has no table, or gives no tests is not a technical failure: it is kept and assessed under the rubric.

**Linkage of out-of-scope tests.** A Stage 2 test that names a correctly identified generated partition establishes linkage for E3 even when its input is explicitly excluded, in the same way that a test with an input error does. The test is labeled `out_of_scope`, is NA for E4 and E5, and does not count toward correct-test coverage.

**Revised tables within a response.** A model may restate its table after correcting itself in the same response; the qwen format check `P02-Q-F` gives three versions of its Stage 2 table. Within one stage, a later table that repeats partition or test IDs of an earlier table is a revision of it. Only the last complete revision is assessed. Earlier versions stay in the record and are listed as superseded in the annotation, without labels. Tables that cover different IDs, such as separate valid and invalid tables, are parts of one answer and are all assessed. Prose that changes a value without restating the table does not change the assessed table; the annotator notes it. A correct partition that has no linked test in the last revision is E3, even if an earlier version tested it.

**Blinding.** Before annotation, copies of the Main outputs are made with the header removed and the file renamed to a random code; the key is kept by a researcher who does not annotate. Response style can still reveal the model, which is reported as a limitation.

**No human pilot annotation.** On 2026-12-09 the group decided not to have two annotators label the pilot runs before the freeze. The rubric was checked against the pilot only through the AI draft re-annotation and against the qwen format check, which replaces the reconciliation with real pilot examples asked for under Frequencies and assessability. P01 granularity and the P02 feature reading are decided in the protocol approval form without a trial. Cases that the frozen rules do not settle during Main annotation are resolved by adjudication and logged with the run and unit IDs; a change to a rule requires a new freeze and re-annotation of the affected runs. This is reported as a threat to construct validity.

**Ground truth review.** The references were drafted with LLM-based coding assistants. The authors do not review the individual references. Each reference is reviewed by an LLM-based assistant (Claude, `claude-fable-5-2`) that has no access to any model output. It follows the steps of `Freeze/review_guide.md`: it writes its own partition of the contract before opening the reference, compares the two, recomputes every in-scope fixture with an implementation written from the contract alone, and lists the interpretive choices it finds. The record is in `Reports/ai_prereview/`, with the SHA-256 of every file it covered, and such a reference has the status REVIEWED_BY_AI. The authors decide each listed point in `Reports/ai_prereview/decisions.md` and approve the protocol on the approval form before the freeze. A reference that changes after the AI review must be reviewed again. This replaces both the reviewer independent of the draft asked for in the review registers and the author review planned earlier on 2026-12-09. The author review forms in `GroundTruth/Review/` remain available, and a reference with a completed form is recorded as REVIEWED_BY_HUMAN. Because the drafting and the review both relied on LLM assistants, and the reviewing assistant comes from the same provider as one evaluated model, this review is weak evidence against a misreading of a contract that these models share. The independent evidence for the references is their agreement with the library and grammar oracles and the freeze before any Main output is inspected. The absence of a human review of the references is reported as a threat to construct validity.

**Freeze gate.** Main runs start only after the freeze tag (`gt-freeze-*`) exists. The qwen runner refuses R01–R15 without it; Sonnet runners check the tag in the repository before their first Main run.

## Review and freeze

Record independent reviewers' draft decisions, disagreements, reconciliations and any exclusions. Freeze the contracts, Ground Truth, prompts, mapping and metric rules, and artifact hashes with researcher sign-off before Main. Use the revised paper's RQs on run frequency, affected units and co-occurrence. Preserve the nine pilot records and the original tracking template during later adjudication.
