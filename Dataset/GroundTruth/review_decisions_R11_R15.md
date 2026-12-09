# R11–R15 Ground Truth review decisions v0.1

Opened 2026-11-25. These references use contract v0.1 and remain **Draft**. The [Simple batch register](review_decisions.md) defines the shared status transitions. The [Complex verification report](../Reports/verification_R11_R15_v0.1.md) records the run and artifact hashes.

| Requirement | Status | Decisions for independent review |
|---|---|---|
| [R11](Main/R11.md) | FROZEN | Unknown keys, leading zeros in COUNT/INTERVAL, UNTIL year 0001–9999 and case-sensitive uppercase are now stated in contract v0.2. Confirm canonical spelling for list elements and the first-failure assignment for multiple defects. |
| [R12](Main/R12.md) | FROZEN | Confirm exact timestamp comparison, including expiry at now. Contract v0.2 excludes a terminal DNS dot (former T07 and T19 are now scope guards T23 and T24). Confirm the first failing selection condition for reference IDs and the treatment of domain and path boundaries. |
| [R13](Main/R13.md) | FROZEN | Confirm the normalized representation of valid dates and the ordered decision predicates. Review wildcard, weak and strong tags, when earlier conditions suppress date checks, and GET/HEAD versus PUT when the tag matches. |
| [R14](Main/R14.md) | FROZEN | Contract v0.2 states the bare-token scope and that noncanonical numbers are malformed. Review syntax before length, the study's empty-resource behavior, and clipping at the last byte. |
| [R15](Main/R15.md) | FROZEN | Confirm the separate default-US and explicit-US routes, exact ASCII patterns, and default validation without input mutation. |

First-failure or first-decision IDs keep the references disjoint when several conditions apply. These are candidate obligations for scoring under the [proposed protocol](../protocol_v0.2.md). A correctly stated merged or refined region can contribute to the same reference coverage. Record accepted changes to scope or granularity before freezing.

## Decision log

| Version | Date | Affected IDs | Decision |
|---|---|---|---|
| 0.1 | 2026-11-25 | R11–R15 | Draft tables, fixtures and automated evidence recorded. |
| 0.2 | 2026-11-26 | R11 (text only); R12-B, R12-E, R12-T07–T24; R14 (text only) | Contract v0.2 makes the R11 scalar, UNTIL range and case rules explicit, matching the existing Draft fixtures. R12 excludes a trailing DNS dot: former R12-T07 (B) and R12-T19 (E) become scope guards R12-T23 and R12-T24, other cases renumbered; the domain guard no longer strips a root dot and the probe hosts were replaced. R14 states that noncanonical numbers are malformed and that comma lists and `bytes=`/`Range:` forms are excluded, matching the existing Draft. Fixture file and contract reference moved to v0.2; R13 and R15 unchanged in content. Verifier rerun passed on CPython 3.13.2. Researcher sign-off pending. |
| 0.2a | 2026-11-26 | R11-T39–T55, R12-T25, R13-T26, R14-T31, R15-T28 | Boundary fixtures added after mutation testing found survivors ([QA report](../Reports/qa_mutation_predicate_v0.2.md)): scalar value 1, Unicode digit and INTERVAL 0, all weekday tokens and UNTIL shape, calendar and clock limits in R11; parent host and subdomain cookie in R12; all four conditional fields together in R13; 15-digit offsets in R14; a nine-digit ZIP without hyphen in R15. Eighteen R11 per-month UNTIL survivors were accepted with the stated reason. Existing IDs and expected values unchanged. Verifier rerun passed. Researcher sign-off pending. |
| 0.3 | 2026-12-09 | R11, R12, R13, R14, R15 | VERIFIED_BY_CODE: all automated checks passed on Python 3.13.2 ([report](../Reports/code_verification_2026-12-09.md)). |
| 0.4 | 2026-12-09 | R11, R12, R13, R14, R15 | REVIEWED_BY_AI: reviewed by Claude (claude-fable-5-2), an LLM-based assistant on 2026-12-09 at commit `9d082c9` ([record](../Reports/ai_prereview/README.md)). No author reviewed these references individually. |
| 0.5 | 2026-12-09 | R11, R12, R13, R14, R15 | FROZEN as `gt-freeze-v1`; signed by M1 (2026-12-09), M2 (2026-12-09), M3 (2026-12-09), M4 (2026-12-09); hashes in [FREEZE.md](FREEZE.md). |
