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

## Review and freeze

Record independent reviewers' draft decisions, disagreements, reconciliations and any exclusions. Freeze the contracts, Ground Truth, prompts, mapping and metric rules, and artifact hashes with researcher sign-off before Main. Use the revised paper's RQs on run frequency, affected units and co-occurrence. Preserve the nine pilot records and the original tracking template during later adjudication.
