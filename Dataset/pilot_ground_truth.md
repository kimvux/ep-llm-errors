# Pilot reference partitions — v0.1 (researcher only)

Draft reference, not independently validated. Do not send to evaluated models. Coverage criterion: one valid representative per listed behavioral class; no mandatory boundary singleton unless behavior changes. For CSV use feature-based partitions per field dimension, not every Cartesian combination; overlapping features are intentional and coverage is assessed per feature. For inventory use disjoint combined behavioral classes in the valid domain. Record alternative equivalent refinements as coverage when their union meets the reference condition; do not count arbitrary extra distinctions as errors merely because absent from reference. Freeze after review.

## P01
| ID | Condition | Representative | Expected |
|---|---|---|---|
| A1 | int = 0 | 0 | 1 |
| A2 | int > 0 | 5 | 120 |
| A3 | int < 0 | -3 | ValueError |
| A4 | float integral | 5.0 | TypeError |
| A5 | float nonintegral | 2.5 | TypeError |
| A6 | str | "5" | TypeError |
| A7 | None | None | TypeError |

A1/A2 and A4/A5 are explicit testing refinements; if a model groups them correctly, accept the broader partition for identification, but check both representative obligations separately. Restrict floats to finite values or include nonfinite values under A5 (non-integral-valued). 

## P02
Strings shown in JSON notation, so \r\n denotes a real CRLF and \" denotes a literal quote. Scope: exactly one record. Coverage obligations are feature-based and may overlap.

| ID | Feature / condition | Input (JSON notation) | Expected decoded fields (JSON) |
|---|---|---|---|
| B1 | Ordinary unquoted field | "abc" | ["abc"] |
| B2 | Multiple fields | "a,b" | ["a","b"] |
| B3 | Empty initial field | ",a" | ["","a"] |
| B4 | Empty interior field | "a,,b" | ["a","","b"] |
| B5 | Empty final field | "a," | ["a",""] |
| B6 | Quoted ordinary field | "\"abc\"" | ["abc"] |
| B7 | Quoted empty field | "\"\"" | [""] |
| B8 | Embedded comma | "\"a,b\"" | ["a,b"] |
| B9 | Embedded CRLF | "\"a\r\nb\"" | ["a\r\nb"] |
| B10 | Escaped double quote | "\"a\"\"b\"" | ["a\"b"] |
| B11 | Spaces preserved | " a ,b " | [" a ","b "] |
| B12 | Quote inside unquoted field | "a\"b" | Invalid |
| B13 | Unclosed quotation | "\"abc" | Invalid |
| B14 | Text after closing quote | "\"abc\"x" | Invalid |
| B15 | Unquoted CRLF | "a\r\nb" | Invalid |
| B16 | Nonprintable ASCII outside quoted field | "a\t" | Invalid |
| B17 | Nonprintable ASCII inside quoted field | "\"a\t\"" | Invalid |

Clarification to freeze before running: quoted content permits printable ASCII, escaped quotes and CRLF only. Unquoted CRLF is invalid because multiple records are outside the contract; the candidate is tested as one record. Empty input is out of scope. A parser accepting a terminal CRLF is not evaluated here (terminal separators are excluded). B16/B17 assume the restricted character profile in RFC 4180 ABNF. These feature obligations are not a unique global EP decomposition. Report as feature coverage separately if strict EP-only reporting is needed.

## P03
Let s=initial SellIn, q=initial Quality. Table enumerates disjoint behavioral regions defined by update formula and saturation. Inputs (s,q), outputs (s',q'). All values integers.

| ID | Item | Condition | Representative | Expected |
|---|---|---|---|---|
| C01 | Normal | s>0, q=0 | (5,0) | (4,0) |
| C02 | Normal | s>0, q>=1 | (5,10) | (4,9) |
| C03 | Normal | s<=0, q<2 | (0,1) | (-1,0) |
| C04 | Normal | s<=0, q>=2 | (-1,10) | (-2,8) |
| C05 | Brie | s>0, q<50 | (5,48) | (4,49) |
| C06 | Brie | s>0, q=50 | (5,50) | (4,50) |
| C07 | Brie | s<=0, q<=48 | (0,47) | (-1,49) |
| C08 | Brie | s<=0, q>48 | (-1,49) | (-2,50) |
| C09 | Backstage | s>10, q<50 | (11,45) | (10,46) |
| C10 | Backstage | s>10, q=50 | (11,50) | (10,50) |
| C11 | Backstage | 6<=s<=10, q<=48 | (10,47) | (9,49) |
| C12 | Backstage | 6<=s<=10, q>48 | (6,49) | (5,50) |
| C13 | Backstage | 1<=s<=5, q<=47 | (5,46) | (4,49) |
| C14 | Backstage | 1<=s<=5, q>47 | (1,49) | (0,50) |
| C15 | Backstage | s<=0, any q | (0,40) | (-1,0) |
| C16 | Sulfuras | any s, q=80 | (0,80) | (0,80) |

Equality at saturation is assigned to the ordinary update branch whenever it yields exactly the limit. Other input types and quality ranges are outside the contract; do not label them Invalid as if validation behavior were specified.

## Error coding
E1: required partition not represented by model identification. E2: incorrect condition, classification, or unsupported identified partition. E3: correctly identified reference partition has no assigned test case. E4: generated test input violates its assigned condition or specified input domain. E5: expected output contradicts the requirement for the actual input (only score when behavior defined). An out-of-scope test may receive E4 but E5 is not assessable. A wrong-input case assigned to a correct partition counts E4, not automatically E3; coverage remains missing if no correct representative exists. E1 is not automatically E3. Record incident IDs, evidence and rationale. At run level each E flag is binary; overall error is OR of the five. Track counts and denominators separately by unit. Do not infer internal reasoning from these labels.
