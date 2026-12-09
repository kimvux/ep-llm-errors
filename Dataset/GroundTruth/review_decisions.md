# Ground Truth review decisions v0.1

Opened 2026-11-24. R01–R05 use contract v0.1. The [verification report](../Reports/verification_R01_R05_v0.1.md) records automated evidence. The status of each reference remains **Draft** pending independent adjudication.

| Requirement | Status | Automated evidence | Decision pending independent review |
|---|---|---|---|
| [R01](Main/R01.md) | FROZEN | .NET API comparison passed | Confirm the four obligations, allowing one correct generated union for the three true regions. Check treatment of U+2000 and U+200B in mixed strings. |
| [R02](Main/R02.md) | FROZEN | .NET Int32 API comparison passed | Confirm reversed-bound priority, endpoint assignment, and that equal bounds are eligible as a refinement covering portions of the ordered-bound regions. |
| [R03](Main/R03.md) | FROZEN | CPython 3.13.2 API comparison passed | Confirm that study integers exclude booleans, approve value-only equality, and reproduce with CPython 3.14 or record acceptance of the runtime difference. |
| [R04](Main/R04.md) | FROZEN | SemVer core grammar comparison passed | Confirm the shape, character, leading-zero priority used to group invalid strings. Confirm that a precise invalid complement can cover all three regions and that lexical components have no numeric size limit. |
| [R05](Main/R05.md) | FROZEN | CPython JSON decoder comparison passed | Confirm the invalid scan regions and their granularity. Review treatment of exponent leading zeros, whitespace, and tokens beyond numeric conversion limits. |

In R04 and R05 the automated oracles corroborate acceptance and rejection. Same-output rejection subregions are methodological choices. The reviewer must check the documented predicates, the proposed denominators, and the use of semantic unions for alternative decompositions. The adopted decisions affect which distinct obligations can incur E1.

## Status transitions and evidence

1. **DRAFT.** Candidate predicates, examples and proposed methods. Automated checks can pass while the reference stays Draft.
2. **VERIFIED_BY_CODE.** Record a reproducible passing run, artifact hashes, tool versions and the scope of API or grammar agreement. Resolve or document acceptance of deviations from the named runtime. Retain the proof or decision table for unbounded behavior.
3. **REVIEWED_BY_HUMAN.** A qualified reviewer independent of the draft checks the scoped contracts, outputs, boundary examples, exclusivity, completeness and E1 mapping. Record identity or reviewer ID, date, inspected hashes, disagreements, their disposition and evidence. Recheck amended artifacts after reconciliation.
   From 2026-12-09 a reference can instead reach **REVIEWED_BY_AI**: an LLM-based assistant reviews it against its contract and records the inspected hashes in [Reports/ai_prereview](../Reports/ai_prereview/README.md), and the authors decide the points it lists. No author reviews such a reference individually; this is reported as a limitation.
4. **FROZEN.** Obtain explicit researcher sign-off on the adjudicated versions. Lock the contracts, reference documents, fixtures, verifier, prompts and annotation protocol by version and SHA-256. Record which signed versions constitute the pilot re-adjudication and Main prerequisites. Main requires the same evidence for R06–R15 and later authorization.

## Shared methodology decisions pending

- Approve [protocol v0.2](../protocol_v0.2.md), including E3 per correct generated unit, partial E1 via the union of correct regions, a common eligible-run denominator, rules for incomplete evidence, and P02 feature-level reporting.
- Record any approved change to a partition or denominator before seeing Main outputs. Add a dated decision entry with affected reference IDs, prior and new versions, supporting evidence and sign-off.

| Version | Date | Decision record |
|---|---|---|
| 0.1 | 2026-11-24 | R01–R05 candidate tables and automated evidence recorded. Independent human review and approval pending for all five. |
| 0.2 | 2026-11-26 | Shared: [requirements.md](../requirements.md) moved to contract v0.2 (R07, R11, R12, R14 clarified; R01–R05 text unchanged, so these references keep their v0.1 label; the prior text is archived as [requirements_v0.1.md](../requirements_v0.1.md)). [Protocol v0.2](../protocol_v0.2.md) amended: generated units that concern only explicitly excluded inputs are labeled `out_of_scope` and are NA for E2–E5. Researcher sign-off pending. |
| 0.2a | 2026-11-26 | Mutation testing and a row-by-row partition-table check were added for R01–R15 ([QA report](../Reports/qa_mutation_predicate_v0.2.md)). No expected value changed. R05 gained boundary fixture R05-T37. The tables of all fifteen references matched their classifiers and oracles on fixtures, probes and fuzz inputs. Researcher sign-off pending. |
| 0.3 | 2026-12-09 | R04, R05: VERIFIED_BY_CODE: all automated checks passed on Python 3.13.2 ([report](../Reports/code_verification_2026-12-09.md)). |
| 0.4 | 2026-12-09 | R01, R02, R03: VERIFIED_BY_CODE: all automated checks passed on Python 3.14.10, .NET comparison included ([report](../Reports/code_verification_2026-12-09_2.md)). |
| 0.5 | 2026-12-09 | Shared: Review procedure changed: the references are reviewed by the authors, preferably in a group meeting, instead of by a reviewer independent of the draft. Each form records the reviewers' own partition written before reading the reference, the participants, and any use of AI tools ([protocol amendment](../protocol_v0.2.md), [guide](../Freeze/review_guide.md)). |
| 0.6 | 2026-12-09 | Shared: Review procedure changed again, pending approval on the protocol form: the authors do not review the individual references. An LLM-based assistant reviews each one (new status REVIEWED_BY_AI, set by `freeze.py mark-ai-reviewed`; [record](../Reports/ai_prereview/README.md)), and the authors decide the points it raises in [decisions.md](../Reports/ai_prereview/decisions.md). The author forms stay available ([protocol amendment](../protocol_v0.2.md)). |
| 0.7 | 2026-12-09 | Shared: Group decision on the nine discussion points of the [AI pre-review](../Reports/ai_prereview/README.md): all references stay unchanged. This keeps the R14 envelope guard that ignores leading space or tab and letter case, R07-T30 (bracketed IPv6) as out of scope, empty R11 list values as malformed, the current granularity of R06, R11, R14 and P03, the R05 scan order that places `00` in C, and the R04/R07 conventions for empty components. No fixture is added for the thin spots in R11 and R13. Recorded point by point in [decisions.md](../Reports/ai_prereview/decisions.md). |
| 0.8 | 2026-12-09 | R01, R02, R03, R04, R05: REVIEWED_BY_AI: reviewed by Claude (claude-fable-5-2), an LLM-based assistant on 2026-12-09 at commit `9d082c9` ([record](../Reports/ai_prereview/README.md)). No author reviewed these references individually. |
| 0.9 | 2026-12-09 | R01, R02, R03, R04, R05: FROZEN as `gt-freeze-v1`; signed by M1 (2026-12-09), M2 (2026-12-09), M3 (2026-12-09), M4 (2026-12-09); hashes in [FREEZE.md](FREEZE.md). |
