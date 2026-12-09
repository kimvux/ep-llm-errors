# R06–R10 Ground Truth review decisions v0.1

Opened 2026-11-25. The Medium references use contract v0.1 and remain **Draft** pending independent adjudication. The [Simple batch register](review_decisions.md) defines the shared status transitions. The [Medium verification report](../Reports/verification_R06_R10_v0.1.md) records the automated result and artifact hashes.

| Requirement | Status | Automated evidence | Decision pending independent review |
|---|---|---|---|
| [R06](Main/R06.md) | FROZEN | Compared with CPython `datetime.date` over a 400-year Gregorian cycle and limit probes | Confirm separate valid month-length obligations, precedence used to assign IDs when several fields fail, and booleans outside the integer input domain. Repeat on CPython 3.14 or document acceptance of 3.13.2. |
| [R07](Main/R07.md) | FROZEN | Compared with strict `IPv4Network` after applying the study prefix grammar | Scope gate now fixed by contract v0.2: only IPv6, dotted masks and slashless four-digit-group addresses are excluded; other slashless strings are R07-B. Confirm first-failure IDs and coverage of `/0` and `/32`. Repeat on CPython 3.14 or document acceptance of 3.13.2. |
| [R08](Main/R08.md) | FROZEN | Compared with membership in the 40 exact admissible decimal values | Confirm the type, range and multiple-of obligations, including boolean rejection, exclusive 100 and exact decimal value comparison. |
| [R09](Main/R09.md) | FROZEN | Compared with membership in the 11 exact admissible control values | Confirm separate empty and bad-input obligations, inclusive endpoints, step base 0 and the tagged fixture representation of the abstract input. |
| [R10](Main/R10.md) | FROZEN | Compared with a separate grammar and precedence key, including the SemVer ordering examples | Confirm the nine deciding rules. Each applicable region includes both directions, so an omitted direction can yield partial E1. Confirm that syntactically valid build metadata is ignored for ordering and invalid versions remain outside the study domain. |

The priority rules in R06–R09 assign a single reference ID where multiple constraints fail. They determine candidate denominators. Correct semantic refinements and coherent merges can cover the same reference obligations under the [proposed rubric](../protocol_v0.2.md). Keep a dated note of approved changes to these predicates and denominators before freezing the study.

## Decision log

| Version | Date | Affected IDs | Decision |
|---|---|---|---|
| 0.1 | 2026-11-25 | R06–R10 | Draft tables, fixtures and automated evidence recorded. |
| 0.2 | 2026-11-26 | R07-B, R07-T09–T34 | Contract v0.2 narrows the R07 exclusion to IPv6, dotted masks and omitted-prefix addresses (four dot-separated digit groups, no slash). Other slashless strings move into R07-B; fixtures `abc` and `192.0.2` added as R07-T09 and R07-T10, later cases renumbered by +2. Fixture file and contract reference moved to v0.2; R06 and R08–R10 unchanged in content. Verifier rerun passed on CPython 3.13.2. Researcher sign-off pending. |
| 0.2a | 2026-11-26 | R06-T25–T32, R07-T35–T38, R08-T23, R09-T23–T24 | Boundary fixtures added after mutation testing found survivors ([QA report](../Reports/qa_mutation_predicate_v0.2.md)): month 13 and every day-31 month boundary in R06; an octet ending in 0, five octets and IPv6-like text that stays in scope in R07; a negative exact multiple in R08; zero and aligned significands with large exponents in R09. Existing IDs and expected values unchanged. Verifier rerun passed. Researcher sign-off pending. |
| 0.3 | 2026-12-09 | R08, R09, R10 | VERIFIED_BY_CODE: all automated checks passed on Python 3.13.2 ([report](../Reports/code_verification_2026-12-09.md)). |
| 0.4 | 2026-12-09 | R06, R07 | VERIFIED_BY_CODE: all automated checks passed on Python 3.14.10 ([report](../Reports/code_verification_2026-12-09_2.md)). |
| 0.5 | 2026-12-09 | R06, R07, R08, R09, R10 | REVIEWED_BY_AI: reviewed by Claude (claude-fable-5-2), an LLM-based assistant on 2026-12-09 at commit `9d082c9` ([record](../Reports/ai_prereview/README.md)). No author reviewed these references individually. |
| 0.6 | 2026-12-09 | R06, R07, R08, R09, R10 | FROZEN as `gt-freeze-v1`; signed by M1 (2026-12-09), M2 (2026-12-09), M3 (2026-12-09), M4 (2026-12-09); hashes in [FREEZE.md](FREEZE.md). |
