# Ground Truth QA: mutation testing and partition-table check v0.2

Run date 2026-11-26 (Asia/Saigon), CPython 3.13.2. Scope: R01–R15 Ground Truth at contract and fixture v0.2. Every reference remains **Draft**. Both scripts exit with code 0 on the final state.

```powershell
python Dataset/ReferenceImpl/mutation_test.py
python Dataset/ReferenceImpl/check_predicate_tables.py
```

## What the two checks establish

**Mutation testing** ([mutation_test.py](../ReferenceImpl/mutation_test.py), [domain_mutants.py](../ReferenceImpl/domain_mutants.py)) asks whether the fixtures are sharp enough to reject a wrong reference. It creates single-point AST mutants of each reference classifier and its helpers: relational operators, integer constants, and/or, removed `not`, +/−, disabled or forced `if`, dropped literal elements, and dropped characters of character sets. It also runs 108 curated mutants that encode plausible misreadings of the contracts. Examples are a divisible-by-4 leap rule, weak If-Match comparison, a path prefix without a slash boundary, binary float arithmetic in R08/R09 and a missing default country in R15. A mutant is killed when an in-domain fixture's expected outcome differs from the mutant's outcome. Survivors are re-run on the verifier probes and on up to 20,000 deterministic fuzz inputs per requirement ([qa_common.py](../ReferenceImpl/qa_common.py)). A difference there marks a fixture gap. Otherwise the mutant needs manual review for equivalence.

**Partition-table check** ([predicate_tables.py](../ReferenceImpl/predicate_tables.py), [check_predicate_tables.py](../ReferenceImpl/check_predicate_tables.py)) asks whether the Markdown tables say what the code does. Every row of each `Rxx.md` reference table is re-encoded as a separate Boolean predicate and behavior, written from the table text without the classifiers' if-chains. Standard-library helpers supply independent month lengths and leap years (`calendar`), exact rationals (`Fraction`) and host-bit masks. The check runs on all in-domain fixtures, probes and fuzz inputs. It requires that exactly one row holds, that the row behavior equals the separate oracle, and that the row ID equals the classifier's ID. It also requires every row to be reached and the encoded IDs to equal the `.md` table. For the first-failure tables R04, R07, R11 and R12 each failure condition is checked on its own and must imply rejection. This shows that the priority order only assigns IDs and never hides an accepted input.

## Results on the final state

| Req | AST mutants | Killed | Accepted survivors | Reviewed equivalent | Label-only | Not compilable | Score | Curated killed | Table check (inputs) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| R01 | 24 | 21 | 0 | 1 | 1 | 1 | 100.0% | 5/5 | PASS (37043) |
| R02 | 21 | 19 | 0 | 0 | 2 | 0 | 100.0% | 3/3 | PASS (6836) |
| R03 | 22 | 22 | 0 | 0 | 0 | 0 | 100.0% | 5/5 | PASS (23915) |
| R04 | 21 | 21 | 0 | 0 | 0 | 0 | 100.0% | 6/6 | PASS (22026) |
| R05 | 60 | 59 | 0 | 0 | 1 | 0 | 100.0% | 10/10 | PASS (31276) |
| R06 | 87 | 87 | 0 | 0 | 0 | 0 | 100.0% | 8/8 | PASS (206680) |
| R07 | 71 | 68 | 0 | 3 | 0 | 0 | 100.0% | 7/7 | PASS (20344) |
| R08 | 38 | 34 | 0 | 2 | 2 | 0 | 100.0% | 6/6 | PASS (31153) |
| R09 | 62 | 50 | 0 | 6 | 6 | 0 | 100.0% | 5/5 | PASS (21926) |
| R10 | 88 | 83 | 0 | 2 | 1 | 2 | 100.0% | 7/7 | PASS (14930) |
| R11 | 243 | 225 | 18 | 0 | 0 | 0 | 92.6% | 11/11 | PASS (32520) |
| R12 | 81 | 68 | 0 | 13 | 0 | 0 | 100.0% | 7/7 | PASS (19912) |
| R13 | 68 | 68 | 0 | 0 | 0 | 0 | 100.0% | 9/9 | PASS (23091) |
| R14 | 96 | 93 | 0 | 2 | 1 | 0 | 100.0% | 9/9 | PASS (17439) |
| R15 | 32 | 32 | 0 | 0 | 0 | 0 | 100.0% | 10/10 | PASS (20546) |

Score is killed ÷ (generated − not compilable − label-only − equivalent). Killed includes mutants caught only by scope-guard fixtures and one R05 timeout. Label-only mutants keep every outcome but change a partition ID; the verifiers already compare fixture IDs. The fuzz generator found no input on which a reference classifier crashes.

**Negative controls.** The table check detected all five deliberately broken encodings: a divisible-by-4 leap rule in R06-G, a path prefix without a slash boundary in R12-C, R14-F excluding single-byte ranges, weak If-Match in R13-A and an over-broad R11-K failure condition.

## Defects found and fixed

The first run on the v0.2 fixtures reported 69 surviving behavior mutants (64 AST, 5 curated). Seven further mutants differed from the reference although no fixture, probe or fuzz input showed it. The table check passed apart from an error in the checker itself: R08 used 2,000-digit `Decimal` precision on 5,000-digit inputs and now uses exact `Fraction`. No expected value in the existing fixtures was wrong. The gaps were missing boundary fixtures, closed with 37 new fixtures. New IDs continue each requirement's numbering and sit after the last row of their partition. No existing ID changed.

| Req | New fixtures | Closes |
|---|---|---|
| R05 | T37 | Digits 7 and 8 never appeared in a valid token |
| R06 | T25–T32 | Month 13 with a valid day; day 31 in March, May, August and October (valid) and in June, September and November (invalid) |
| R07 | T35–T38 | An octet ending in 0 (`10.0.0.0/8`); five octets; malformed bracketed or half-bracketed IPv6-like text that stays in scope |
| R08 | T23 | A negative exact multiple (`-5`) |
| R09 | T23–T24 | Zero significand with a huge exponent; aligned significand with a large exponent (`80E10`) |
| R11 | T39–T55 | COUNT and INTERVAL equal to 1; an Arabic-Indic digit in COUNT; INTERVAL 0; all seven weekday tokens; UNTIL non-digits at date and time positions; UNTIL leap day 2024, 31- and 30-day month ends, April 31, December 32, month 00 and 13, day 00, hour 24 and minute 60 |
| R12 | T25 | A parent host must not receive a subdomain's domain cookie |
| R13 | T26 | All four conditional fields present at once |
| R14 | T31 | 15-digit offsets (more than one 9-digit parsing chunk) |
| R15 | T28 | A nine-digit ZIP without the hyphen |

## Accepted survivors and reviewed equivalents

- **R11, 18 accepted survivors.** Seventeen are the per-month UNTIL day limits. R06 fixtures pin every month length. R11 fixtures keep one 31-day, one 30-day and the February boundaries. The verifier compares UNTIL with `datetime.strptime` for every month and days 0–32. The last one is a field-slicing mutant that differs only for year 0000 with particular month digits; the verifier probes kill it.
- **29 reviewed equivalent mutants.** They change only the input-domain guard (R01, R08, R10, R12, R14), a redundant length short-circuit before a numeric range check (R07), or the threshold of R09's huge-exponent shortcut. `REVIEWED_EQUIVALENT` in `mutation_test.py` records the rationale for each pattern. Any new mutant without an observable difference is reported as unreviewed and makes the script exit with code 1.

## Limits

- R01 and R02 use Python oracles written from the .NET documentation for these checks. The .NET comparison in `verify_R01_R05.py` needs PowerShell 7 and was not rerun on this machine. Its Python-side fixture checks and the R01–R05 Markdown/JSON row consistency pass.
- Mutation testing measures how well the fixtures pin the reference code. E5 scoring of model tests uses the oracle code directly, so a fixture gap does not change E5 outcomes. It does weaken human review and regression protection, which is why the gaps were closed.
- The table encodings and curated mutants were written by the author of the Draft references, from the table text. They catch disagreements between the text and the code, and missing boundaries. They cannot detect a contract misreading that the table and the code share. That still needs the independent human review described in the review registers.
- Fuzz inputs are mutation-based and seeded (`FUZZ_SEED` in `qa_common.py`). Runs are reproducible but bounded.

## Detailed results

### Partition-table check

- R01: PASS | 37043 in-domain inputs (11 fixtures, 17032 probes, 20000 fuzz) | rows 4, raw failure conditions 0 | min row hits 3
- R02: PASS | 6836 in-domain inputs (12 fixtures, 729 probes, 6095 fuzz) | rows 4, raw failure conditions 0 | min row hits 1128
- R03: PASS | 23915 in-domain inputs (9 fixtures, 3906 probes, 20000 fuzz) | rows 3, raw failure conditions 0 | min row hits 3
- R04: PASS | 22026 in-domain inputs (19 fixtures, 2007 probes, 20000 fuzz) | rows 4, raw failure conditions 3 | min row hits 32
- R05: PASS | 31276 in-domain inputs (35 fixtures, 11241 probes, 20000 fuzz) | rows 6, raw failure conditions 0 | min row hits 524
- R06: PASS | 206680 in-domain inputs (29 fixtures, 186651 probes, 20000 fuzz) | rows 8, raw failure conditions 0 | min row hits 2591
- R07: PASS | 20344 in-domain inputs (32 fixtures, 312 probes, 20000 fuzz) | rows 7, raw failure conditions 5 | min row hits 102
- R08: PASS | 31153 in-domain inputs (23 fixtures, 11130 probes, 20000 fuzz) | rows 5, raw failure conditions 0 | min row hits 54
- R09: PASS | 21926 in-domain inputs (21 fixtures, 11013 probes, 10892 fuzz) | rows 6, raw failure conditions 0 | min row hits 3
- R10: PASS | 14930 in-domain inputs (21 fixtures, 4052 probes, 10857 fuzz) | rows 9, raw failure conditions 0 | min row hits 143
- R11: PASS | 32520 in-domain inputs (52 fixtures, 12468 probes, 20000 fuzz) | rows 15, raw failure conditions 14 | min row hits 72
- R12: PASS | 19912 in-domain inputs (18 fixtures, 4368 probes, 15526 fuzz) | rows 5, raw failure conditions 4 | min row hits 241
- R13: PASS | 23091 in-domain inputs (19 fixtures, 3072 probes, 20000 fuzz) | rows 6, raw failure conditions 0 | min row hits 461
- R14: PASS | 17439 in-domain inputs (25 fixtures, 2272 probes, 15142 fuzz) | rows 10, raw failure conditions 0 | min row hits 35
- R15: PASS | 20546 in-domain inputs (28 fixtures, 518 probes, 20000 fuzz) | rows 10, raw failure conditions 0 | min row hits 44

### Mutation testing per requirement

### R01

AST mutants: 24 generated; 19 killed by in-domain fixtures, 2 only by scope guards, 0 timeouts (counted killed), **0 fixture gaps**, 1 label-only, 0 accepted survivors, 1 reviewed equivalent, **0 unreviewed without observable difference**, 1 not compilable. Mutation score over behavior-changing mutants: **100.0%**.
Curated mutants: 5/5 killed by fixtures.

Reviewed equivalent mutants:

- 1: Changes only the input-domain guard; in-domain behavior is unchanged. (`R01_ALPHABET:10.38 128 -> 129`)

<details><summary>Curated mutants and the fixtures that kill them</summary>

- [curated] U+2000 is not whitespace: R01-T03, R01-T04
- [curated] U+200B counts as whitespace: R01-T06, R01-T07
- [curated] empty string is false: R01-T02
- [curated] VT and FF are not whitespace: R01-T03
- [curated] ASCII 0x1C-0x1F count as whitespace (Python isspace): R01-T10

</details>

### R02

AST mutants: 21 generated; 16 killed by in-domain fixtures, 3 only by scope guards, 0 timeouts (counted killed), **0 fixture gaps**, 2 label-only, 0 accepted survivors, 0 reviewed equivalent, **0 unreviewed without observable difference**, 0 not compilable. Mutation score over behavior-changing mutants: **100.0%**.
Curated mutants: 3/3 killed by fixtures.

<details><summary>Curated mutants and the fixtures that kill them</summary>

- [curated] equal bounds throw (lo >= hi): R02-T04, R02-T08, R02-T12
- [curated] reversed bounds are swapped instead of throwing: R02-T01, R02-T02
- [curated] comparisons with v before the bound check: R02-T01, R02-T02

</details>

### R03

AST mutants: 22 generated; 18 killed by in-domain fixtures, 4 only by scope guards, 0 timeouts (counted killed), **0 fixture gaps**, 0 label-only, 0 accepted survivors, 0 reviewed equivalent, **0 unreviewed without observable difference**, 0 not compilable. Mutation score over behavior-changing mutants: **100.0%**.
Curated mutants: 5/5 killed by fixtures.

<details><summary>Curated mutants and the fixtures that kill them</summary>

- [curated] even length returns lower middle: R03-T05, R03-T06, R03-T07, R03-T08, R03-T09
- [curated] even length returns upper middle: R03-T05, R03-T06, R03-T07, R03-T08, R03-T09
- [curated] even length uses floor division: R03-T05, R03-T07, R03-T08
- [curated] list is not sorted: R03-T03, R03-T09
- [curated] empty list returns 0: R03-T01

</details>

### R04

AST mutants: 21 generated; 19 killed by in-domain fixtures, 2 only by scope guards, 0 timeouts (counted killed), **0 fixture gaps**, 0 label-only, 0 accepted survivors, 0 reviewed equivalent, **0 unreviewed without observable difference**, 0 not compilable. Mutation score over behavior-changing mutants: **100.0%**.
Curated mutants: 6/6 killed by fixtures.

<details><summary>Curated mutants and the fixtures that kill them</summary>

- [curated] leading zeros allowed: R04-T16, R04-T17, R04-T18
- [curated] v prefix accepted: R04-T10
- [curated] prerelease/build suffix accepted: R04-T11, R04-T12
- [curated] two or three components accepted: R04-T05
- [curated] surrounding spaces trimmed: R04-T13, R04-T14
- [curated] zero component rejected: R04-T01, R04-T03

</details>

### R05

AST mutants: 60 generated; 56 killed by in-domain fixtures, 2 only by scope guards, 1 timeouts (counted killed), **0 fixture gaps**, 1 label-only, 0 accepted survivors, 0 reviewed equivalent, **0 unreviewed without observable difference**, 0 not compilable. Mutation score over behavior-changing mutants: **100.0%**.
Curated mutants: 10/10 killed by fixtures.

<details><summary>Curated mutants and the fixtures that kill them</summary>

- [curated] leading zeros allowed: R05-T22, R05-T23
- [curated] plus sign allowed: R05-T14
- [curated] trailing decimal point allowed: R05-T24, R05-T25
- [curated] leading decimal point allowed: R05-T15
- [curated] surrounding whitespace trimmed: R05-T17, R05-T29, R05-T30
- [curated] exponent digits optional: R05-T26, R05-T27
- [curated] uppercase E rejected: R05-T08, R05-T10, R05-T37
- [curated] exponent leading zeros rejected: R05-T08, R05-T10
- [curated] NaN and Infinity accepted: R05-T18, R05-T19
- [curated] fraction digits optional after exponent: R05-T24, R05-T25

</details>

### R06

AST mutants: 87 generated; 85 killed by in-domain fixtures, 2 only by scope guards, 0 timeouts (counted killed), **0 fixture gaps**, 0 label-only, 0 accepted survivors, 0 reviewed equivalent, **0 unreviewed without observable difference**, 0 not compilable. Mutation score over behavior-changing mutants: **100.0%**.
Curated mutants: 8/8 killed by fixtures.

<details><summary>Curated mutants and the fixtures that kill them</summary>

- [curated] leap year = divisible by 4: R06-T17, R06-T18
- [curated] leap year ignores the 400 rule: R06-T15
- [curated] February always has 29 days: R06-T17, R06-T18
- [curated] September has 31 days: R06-T31
- [curated] August has 30 days: R06-T28
- [curated] year 0 accepted: R06-T01
- [curated] year 10000 accepted: R06-T02
- [curated] day 0 accepted: R06-T05

</details>

### R07

AST mutants: 71 generated; 56 killed by in-domain fixtures, 12 only by scope guards, 0 timeouts (counted killed), **0 fixture gaps**, 0 label-only, 0 accepted survivors, 3 reviewed equivalent, **0 unreviewed without observable difference**, 0 not compilable. Mutation score over behavior-changing mutants: **100.0%**.
Curated mutants: 7/7 killed by fixtures.

Reviewed equivalent mutants:

- 1: Early return for text without ':'; IPv6Address rejects such text anyway. (`_is_ipv6:63.4 disable if (test -> False)`)
- 2: Length short-circuit before the numeric range check; the value comparison decides. (`r07:98.21 2 -> 3`; `r07:94.24 3 -> 4`)

<details><summary>Curated mutants and the fixtures that kill them</summary>

- [curated] host bits ignored (strict=False): R07-T25, R07-T26, R07-T27, R07-T28
- [curated] leading zeros in octets accepted: R07-T11
- [curated] leading zeros in prefix accepted (Python int()): R07-T18
- [curated] prefix /0 always rejected: R07-T01
- [curated] octet 255 rejected: R07-T04
- [curated] slashless strings out of scope (contract v0.1 reading): R07-T09, R07-T10
- [curated] Unicode decimal digits accepted: R07-T13, R07-T22

</details>

### R08

AST mutants: 38 generated; 34 killed by in-domain fixtures, 0 only by scope guards, 0 timeouts (counted killed), **0 fixture gaps**, 2 label-only, 0 accepted survivors, 2 reviewed equivalent, **0 unreviewed without observable difference**, 0 not compilable. Mutation score over behavior-changing mutants: **100.0%**.
Curated mutants: 6/6 killed by fixtures.

Reviewed equivalent mutants:

- 2: Changes only the input-domain guard; in-domain behavior is unchanged. (`r08:24.4 disable if (test -> False)`; `r08:27.8 force if (test -> True)`)

<details><summary>Curated mutants and the fixtures that kill them</summary>

- [curated] maximum 100 inclusive: R08-T15
- [curated] minimum 0 exclusive: R08-T01, R08-T02
- [curated] booleans treated as numbers: R08-T08
- [curated] numeric strings coerced: R08-T10
- [curated] binary float arithmetic: R08-T14, R08-T19, R08-T20, R08-T21
- [curated] multipleOf applied before range (multiples always valid): R08-T13, R08-T23, R08-T15, R08-T17, R08-T18

</details>

### R09

AST mutants: 62 generated; 44 killed by in-domain fixtures, 6 only by scope guards, 0 timeouts (counted killed), **0 fixture gaps**, 6 label-only, 0 accepted survivors, 6 reviewed equivalent, **0 unreviewed without observable difference**, 0 not compilable. Mutation score over behavior-changing mutants: **100.0%**.
Curated mutants: 5/5 killed by fixtures.

Reviewed equivalent mutants:

- 6: Threshold of the huge-exponent shortcut; any representative beyond the grid gives the same result. (`_decode_decimal:58.7 > -> >=`; `_decode_decimal:57.16 + -> -`; `_decode_decimal:57.35 3 -> 4`; `_decode_decimal:57.35 3 -> 2`; `_decode_decimal:63.67 101 -> 102`; `_decode_decimal:62.28 1 -> 2`)

<details><summary>Curated mutants and the fixtures that kill them</summary>

- [curated] maximum 100 exclusive: R09-T05, R09-T06, R09-T23
- [curated] empty control is valid (required ignored): R09-T07
- [curated] bad input treated as valid empty: R09-T08
- [curated] binary float arithmetic: R09-T10, R09-T12, R09-T16, R09-T17, R09-T18, R09-T19
- [curated] any integer in range valid (step ignored): R09-T15

</details>

### R10

AST mutants: 88 generated; 70 killed by in-domain fixtures, 13 only by scope guards, 0 timeouts (counted killed), **0 fixture gaps**, 1 label-only, 0 accepted survivors, 2 reviewed equivalent, **0 unreviewed without observable difference**, 2 not compilable. Mutation score over behavior-changing mutants: **100.0%**.
Curated mutants: 7/7 killed by fixtures.

Reviewed equivalent mutants:

- 2: Changes only the input-domain guard; in-domain behavior is unchanged. (`parse_version:25.4 disable if (test -> False)`; `parse_version:25.7 or -> and`)

<details><summary>Curated mutants and the fixtures that kill them</summary>

- [curated] build metadata affects precedence: R10-T20, R10-T21
- [curated] numeric identifiers compared lexically: R10-T09, R10-T10, R10-T13
- [curated] numeric identifiers rank above alphanumeric: R10-T12, R10-T13
- [curated] release ranks below prerelease: R10-T07, R10-T08
- [curated] longer prerelease ranks lower: R10-T17, R10-T18
- [curated] case-insensitive identifier comparison: R10-T14
- [curated] core compared as strings: R10-T02, R10-T03, R10-T04, R10-T05, R10-T06

</details>

### R11

AST mutants: 243 generated; 222 killed by in-domain fixtures, 3 only by scope guards, 0 timeouts (counted killed), **0 fixture gaps**, 0 label-only, 18 accepted survivors, 0 reviewed equivalent, **0 unreviewed without observable difference**, 0 not compilable. Mutation score over behavior-changing mutants: **92.6%**.
Curated mutants: 11/11 killed by fixtures.

Accepted survivors (reviewed):

- 17 mutant(s), e.g. `_until_calendar:63.21 31 -> 32`: Per-month UNTIL day limits. R06 fixtures pin every month length, R11 fixtures keep one 31-day, one 30-day and the February boundaries, and the verifier compares UNTIL with datetime.strptime for every month and day 0-32 (r11_probes).
- 1 mutant(s), e.g. `_until_calendar:58.33 4 -> 5`: Field-slicing mutant that differs only for year 0000 with particular month digits; an implementation detail killed by the verifier probes.

<details><summary>Curated mutants and the fixtures that kill them</summary>

- [curated] COUNT and UNTIL may coexist: R11-T13
- [curated] BYDAY ordinals allowed with DAILY/WEEKLY: R11-T34, R11-T35
- [curated] BYMONTHDAY allowed with WEEKLY: R11-T30
- [curated] keys and values case-insensitive: R11-T08, R11-T20
- [curated] unknown keys ignored: R11-T07
- [curated] duplicate keys allowed (last wins): R11-T09, R11-T10
- [curated] COUNT/INTERVAL leading zeros rejected: R11-T02, R11-T06
- [curated] INTERVAL 0 allowed: R11-T44
- [curated] UNTIL second 60 allowed: R11-T22
- [curated] UNTIL year 0000 allowed: R11-T23
- [curated] MONTHLY ordinals limited to -5..5 (feasibility): R11-T02

</details>

### R12

AST mutants: 81 generated; 62 killed by in-domain fixtures, 6 only by scope guards, 0 timeouts (counted killed), **0 fixture gaps**, 0 label-only, 0 accepted survivors, 13 reviewed equivalent, **0 unreviewed without observable difference**, 0 not compilable. Mutation score over behavior-changing mutants: **100.0%**.
Curated mutants: 7/7 killed by fixtures.

Reviewed equivalent mutants:

- 13: Changes only the input-domain guard; in-domain behavior is unchanged. (`_dns_name:23.4 disable if (test -> False)`; `_dns_name:27.7 > -> >=`; `_dns_name:27.21 253 -> 254`; `_dns_name:27.21 253 -> 252`; `_finite_seconds:41.34 and -> or`; `_cookie_input:45.4 disable if (test -> False)`; `_cookie_input:48.4 disable if (test -> False)`; `_cookie_input:50.4 disable if (test -> False)`; `_cookie_input:45.7 or -> and`; `_cookie_input:48.7 or -> and`; `_cookie_input:50.58 drop element 'host_only'`; `_cookie_input:50.58 drop element 'secure'`; `_cookie_input:50.58 drop element 'persistent'`)

<details><summary>Curated mutants and the fixtures that kill them</summary>

- [curated] expiry equal to now still valid: R12-T02
- [curated] host-only flag ignored: R12-T04
- [curated] domain suffix without dot boundary: R12-T05
- [curated] parent host receives subdomain cookie: R12-T25
- [curated] path prefix without slash boundary: R12-T07, R12-T09
- [curated] trailing slash in cookie path ignored: R12-T08
- [curated] secure flag ignored: R12-T10

</details>

### R13

AST mutants: 68 generated; 64 killed by in-domain fixtures, 4 only by scope guards, 0 timeouts (counted killed), **0 fixture gaps**, 0 label-only, 0 accepted survivors, 0 reviewed equivalent, **0 unreviewed without observable difference**, 0 not compilable. Mutation score over behavior-changing mutants: **100.0%**.
Curated mutants: 9/9 killed by fixtures.

<details><summary>Curated mutants and the fixtures that kill them</summary>

- [curated] If-Match uses weak comparison: R13-T01
- [curated] If-Unmodified-Since checked even with If-Match: R13-T13, R13-T14
- [curated] If-Modified-Since checked when If-None-Match misses: R13-T15
- [curated] PUT with matching If-None-Match returns 304: R13-T09
- [curated] If-Modified-Since equality not a hit: R13-T10
- [curated] If-Unmodified-Since fails at equality: R13-T06, R13-T17
- [curated] If-None-Match uses strong comparison: R13-T05, R13-T07, R13-T08, R13-T09
- [curated] quoted "*" tag treated as wildcard: R13-T03
- [curated] If-Modified-Since applied to PUT: R13-T16

</details>

### R14

AST mutants: 96 generated; 86 killed by in-domain fixtures, 7 only by scope guards, 0 timeouts (counted killed), **0 fixture gaps**, 1 label-only, 0 accepted survivors, 2 reviewed equivalent, **0 unreviewed without observable difference**, 0 not compilable. Mutation score over behavior-changing mutants: **100.0%**.
Curated mutants: 9/9 killed by fixtures.

Reviewed equivalent mutants:

- 2: Changes only the input-domain guard; in-domain behavior is unchanged. (`r14:44.4 disable if (test -> False)`; `r14:44.7 or -> and`)

<details><summary>Curated mutants and the fixtures that kill them</summary>

- [curated] end beyond length is unsatisfiable (no clipping): R14-T19
- [curated] suffix at least length is unsatisfiable: R14-T23, R14-T24
- [curated] suffix zero is invalid: R14-T16
- [curated] reversed range unsatisfiable when L=0: R14-T09
- [curated] start equal to length satisfiable: R14-T14
- [curated] open range rejected: R14-T20, R14-T31
- [curated] suffix range off by one: R14-T21, R14-T22
- [curated] leading zeros accepted (RFC 1*DIGIT): R14-T04, R14-T05
- [curated] L=0 follows RFC suffix rule (positive suffix satisfiable): R14-T13

</details>

### R15

AST mutants: 32 generated; 32 killed by in-domain fixtures, 0 only by scope guards, 0 timeouts (counted killed), **0 fixture gaps**, 0 label-only, 0 accepted survivors, 0 reviewed equivalent, **0 unreviewed without observable difference**, 0 not compilable. Mutation score over behavior-changing mutants: **100.0%**.
Curated mutants: 10/10 killed by fixtures.

<details><summary>Curated mutants and the fixtures that kill them</summary>

- [curated] absent country accepts either format: R15-T07, R15-T12
- [curated] country names case-insensitive: R15-T08
- [curated] Canadian letters case-insensitive: R15-T22
- [curated] Canadian space optional: R15-T23
- [curated] ZIP+4 hyphen optional: R15-T28
- [curated] Unicode digits accepted in ZIP: R15-T18
- [curated] null country treated as absent: R15-T07
- [curated] extra properties rejected: R15-T11, R15-T20
- [curated] numeric postal code coerced to string: R15-T05
- [curated] trailing newline tolerated ($ semantics): R15-T13, R15-T27

</details>

