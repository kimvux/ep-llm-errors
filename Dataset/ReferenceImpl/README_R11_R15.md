# R11–R15 verification

Run from the existing project root with CPython 3.13 or 3.14. The verifier uses the Python standard library and the existing Medium verifier's Markdown and JSON readers.

~~~powershell
python -B Dataset/ReferenceImpl/verify_R11_R15.py
~~~

The verifier matches the Markdown tables to the JSON fixtures, checks every reference partition against representative fixtures and deterministic generated inputs, and compares each defined outcome to a separate oracle. It checks that the classifier and oracle preserve observable input contents. A mismatch exits with a nonzero status and identifies the case or probe.

| Requirement | Main comparison |
|---|---|
| R11 | First failing validity condition against a separate recurrence rule validator, with Gregorian timestamp checks |
| R12 | First failing selection condition against a conjunction of independent expiry, host, path and protocol checks |
| R13 | Ordered conditional request rules against a separate decision computation, including ignored lower-priority conditions |
| R14 | Candidate parsing and interval resolution against a separate parser and interval computation |
| R15 | Type and country routing with lexical predicates against a separate postal-code acceptance oracle |

## Fixture format

The [Complex case file](../GroundTruth/Main/cases_R11_R15.json) uses fixture and contract v0.2 and the same case keys as the earlier batches. A case with no defined study result has `"partition":null` and `{"domain":"out_of_scope"}` as its expected outcome.

- R11 represents rules as a finite JSON array of pairs in `[key, value]` order. Each field is a string. This preserves duplicate keys and order. `UNTIL` retains the exact UTC timestamp spelling.
- R12 represents one stored cookie and one request as structured values. Timestamps use numeric UTC epoch seconds. Fractional fixture values are read as exact decimals.
- R13 uses a structured request and representation with optional conditions. Date values are normalized signed integer UTC epoch seconds. The verifier consumes those normalized dates and preserves entity-tag spelling, list order, and the wildcard. It sends no requests.
- R14 represents the integer resource length and the candidate string separately. Resolved offsets are a two-element JSON array with both offsets inclusive. `Invalid` and `Unsatisfiable` are separate outcomes.
- R15 uses the original parsed JSON value. The default country is used for validation without inserting a property into the object.

See the [verification report](../Reports/verification_R11_R15_v0.1.md) for the observed run and the [review register](../GroundTruth/review_decisions_R11_R15.md) for the Draft decisions.
