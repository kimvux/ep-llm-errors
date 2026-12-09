# R01–R05 verification

Run from the existing project root with CPython 3.13 or 3.14 and PowerShell 7.5 or later. For the .NET API evidence, use PowerShell hosted on .NET 10. The script prints the actual versions. The Python checker uses the standard library and runs locally.

~~~powershell
python -B Dataset/ReferenceImpl/verify_R01_R05.py
~~~

If PowerShell is installed outside PATH, pass its executable via `--pwsh`. Without PowerShell 7, `--skip-dotnet` checks the fixtures and the Python oracles of R03–R05 only; R01 and R02 then get no .NET comparison and cannot reach VERIFIED_BY_CODE. Any failed verification exits with a nonzero status and identifies the failing check.

| Requirement | Candidate implementation | Separate verification source |
|---|---|---|
| R01 | Explicit study alphabet and whitespace set | .NET `String.IsNullOrWhiteSpace`, including a native null argument |
| R02 | Int32 domain guard and inclusive conditional rules | .NET `Math.Clamp(Int32, Int32, Int32)`, with its original exception type |
| R03 | Sorted order statistics and an exact rational midpoint | CPython `statistics.median`, compared by numeric value |
| R04 | Split-based structural classification | Whole-string regex for the SemVer 2.0.0 core production |
| R05 | Digit scanner with reference failure regions | CPython `JSONDecoder.raw_decode` with number hooks and a full-consumption check |

The checker verifies the fixture partition IDs, expected outcomes, and at least one in-domain case per obligation. It compares candidate behavior against the separate oracles on all in-domain fixtures, bounded deterministic input families and selected grammar probes. The case file and candidate code encode study restrictions. The library calls and grammar checks test conformance on the supported domain. Coverage and disjointness for the full domain are argued in the Ground Truth documents. The choice of scoring regions and interpretations still requires review.

## Case serialization

The [JSON case file](../GroundTruth/Main/cases_R01_R05.json) uses UTF-8 and schema v0.1. Each record has a stable case ID, a reference partition ID or JSON `null` for a scope guard, `input`, and an `expected` object.

- R01 uses JSON `null` for a null input and JSON booleans for its result. Unicode and control escapes decode to their original characters. For example, the JSON string `"\r\n"` decodes to two characters, CR followed by LF. The verifier preserves strings, whitespace, and code points without Unicode normalization.
- R02 uses an array in `[v, lo, hi]` order and R03 uses an array of integers. Boolean inputs are excluded from those integer domains. R03 expected numbers are integers or exact half-integers. Numeric equality determines success and the checker uses a rational candidate value for even-length inputs.
- R04 and R05 store input lexemes as JSON strings. For example, `"1e400"` preserves the original token for R05. Validity concerns syntax. No range limit, normalization, or numeric conversion is applied. Both validators encode their acceptance result as `{"value":"Valid"}` or `{"value":"Invalid"}`.
- Exceptions use `{"exception":"ArgumentException"}` or `{"exception":"StatisticsError"}` with exact type names. Scope guards use `{"domain":"out_of_scope"}`. Their study oracle is undefined, so the checker exercises the domain guard without calling a library on those inputs.
- Timestamps and nonfinite Python float values are outside this batch. The fixture format contains only standard JSON numbers. R05 accepts or rejects text spellings according to its token grammar.

See the [verification report](../Reports/verification_R01_R05_v0.1.md) for the observed run and the [review register](../GroundTruth/review_decisions.md) for decisions pending review.

## Ground Truth QA checks (R01–R15)

Two additional scripts check the fixtures and the partition tables for all fifteen Main requirements. They need only CPython; R01 and R02 use Python oracles written from the .NET documentation.

```powershell
python Dataset/ReferenceImpl/mutation_test.py
python Dataset/ReferenceImpl/check_predicate_tables.py
```

- `mutation_test.py` runs single-point AST mutants of each reference classifier plus the curated misreadings in `domain_mutants.py`, and reports mutants that the fixtures fail to kill. Reviewed exceptions are listed in `ACCEPTED` and `REVIEWED_EQUIVALENT` with their reasons. The script exits with code 1 on any fixture gap or unreviewed equivalent mutant.
- `check_predicate_tables.py` checks the row-by-row encodings in `predicate_tables.py`: exactly one row per input, row behavior equal to the separate oracle, row ID equal to the classifier, standalone failure conditions imply rejection, and every row reached.
- `qa_common.py` holds the shared registry, fixture loading and the seeded fuzz generator.

Results and the defects they found are in the [QA report](../Reports/qa_mutation_predicate_v0.2.md).

## Pilot references (P01–P03)

```powershell
python Dataset/ReferenceImpl/verify_pilot.py
```

`oracles_pilot.py` holds the pilot classifiers and separate oracles: `math.factorial` for P01, a whole-string grammar with a field decoder for P02, and a transcription of the Gilded Rose starter `update_quality` for P03. `verify_pilot.py` checks the fixtures in `GroundTruth/Pilot/cases_P01_P03.json`, the Markdown tables and the probes. See the [pilot review register](../GroundTruth/review_decisions_pilot.md).
