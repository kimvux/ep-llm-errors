# R06–R10 verification

Run from the existing project root with CPython 3.13 or 3.14. The verifier uses the standard library and reports the version actually used. It compares the documented tables with the JSON fixtures, checks each fixture's membership and expected result, and exercises each reference obligation with deterministic generated probes. It exits nonzero on a mismatch.

~~~powershell
python -B Dataset/ReferenceImpl/verify_R06_R10.py
~~~

| Requirement | Candidate implementation | Separate verification source |
|---|---|---|
| R06 | Explicit Gregorian month lengths and range gates | `datetime.date`, with range or implementation overflow mapped to `Invalid` |
| R07 | ASCII address and prefix predicates, then divisibility for network alignment | Strict `ipaddress.IPv4Network`, after applying the study's canonical prefix syntax |
| R08 | Type and interval gates with an exact multiple predicate | Membership in the 40 allowed exact decimal values |
| R09 | Abstract state, exact interval and step predicate | Membership in the 11 allowed exact values |
| R10 | Delimiter parser and first-difference comparator | Whole-string SemVer grammar and ordered precedence keys, with exact numeric fields and the standard's example sequences |

## Fixture format

The [Medium fixture file](../GroundTruth/Main/cases_R06_R10.json) uses UTF-8, fixture and contract v0.2, and the same case keys as R01–R05. Every record has an ID, input, partition ID and expected result. A scope guard has a JSON `null` partition ID and `{"domain":"out_of_scope"}` as expected. Scope guards exercise the input envelope outside the study's reference partition counts.

- R06 uses `[year, month, day]` with JSON integers. R07 uses a JSON string with the original punctuation, control characters and Unicode preserved.
- R08 stores the parsed JSON value directly. Nonintegral or scientific numeric literals are decoded with `Decimal`. Integer literals decode as Python integers, and the verifier rejects unquoted non-JSON constants. The fixture reader is subject to the host runtime's literal parsing limits. The study tables impose no precision or magnitude boundary beyond the contract's numeric comparisons.
- R09 uses a tagged abstract state with a decimal string inside the numeric state. Empty and bad input have separate tags. This representation carries exact values; the verifier does no browser automation or UI parsing.
- R10 uses `[left, right]` with the original version strings. The result is a JSON integer in `{-1, 0, 1}`. The other requirements encode their result as `{"value":"Valid"}` or `{"value":"Invalid"}`.

See the [verification report](../Reports/verification_R06_R10_v0.1.md) for the executed checks and the [review register](../GroundTruth/review_decisions_R06_R10.md) for pending decisions.
