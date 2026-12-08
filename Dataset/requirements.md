# Equivalence Partitioning Study — Requirement Dataset v0.2

English, researcher-adapted specifications. Sources accessed 2026-11-18. These are bounded experimental contracts, not verbatim standards or complete implementations. Scope restrictions are deliberate. Complexity labels are provisional. No reference partitions or sample tests are included in this file. Supply only the relevant requirement to the model, not the source links or other requirements. The source links are provenance for the researcher.

## Pilot

### P01 — Factorial (simple)
Input: one Python value restricted to int (excluding bool), float, str or None. Return the mathematical factorial for a nonnegative integer (including zero). Raise ValueError for a negative integer; raise TypeError for other permitted input types, including integral-valued floats. Ignore resource exhaustion. Source: Python 3.14, math.factorial, https://docs.python.org/3.14/library/math.html#math.factorial

### P02 — CSV record parser (medium)
Input: a nonempty ASCII string representing exactly one record, without a terminal record separator. The record contains comma-separated fields; empty fields are allowed. A field may be unquoted (printable ASCII except comma and double quote), or enclosed in double quotes. Inside quoted fields, printable ASCII other than double quote and embedded CRLF are data, and a pair of double quotes represents one literal quote. Bare quotes, unmatched quotes, and text outside a closed quoted field before a delimiter/end are errors. Reject unquoted CRLF and other nonprintable characters; standalone CR or LF is out of scope. Return the ordered decoded fields, or Invalid. Spaces are preserved. This study chooses a strict single-record profile, not full CSV-file validation; a final comma represents an empty last field. Source: RFC 4180 §2, https://www.rfc-editor.org/rfc/rfc4180.html#section-2

### P03 — Inventory update (complex)
Input: item type Normal, Brie, Backstage, or Sulfuras; integer days s and integer quality q. For nonlegendary items 0 <= q <= 50; for Sulfuras q=80. Other inputs are out of scope, not rejection cases. Perform one daily update and return (new days, new quality). Sulfuras remains unchanged. All other items lose one day. Normal loses one quality point if s>0, otherwise two. Brie gains one if s>0, otherwise two. Backstage gains one if s>10, two if 6<=s<=10, three if 1<=s<=5; if s<=0 its quality becomes zero. Clamp nonlegendary quality to [0,50]. Ignore integer overflow. Conjured is excluded because it is an extension to the starter implementation. The expired Brie rate and day-zero convention are explicit study choices consistent with the starter behavior, not claims that the prose alone fully specifies them. Source: https://github.com/emilybache/GildedRose-Refactoring-Kata/blob/main/GildedRoseRequirements.md

## Main — Simple

### R01 — Whitespace predicate
Input: null or a string over ASCII characters plus U+2000 and U+200B. Return true if null, empty, or composed solely of whitespace. Whitespace in this restricted alphabet comprises ASCII space, tab, LF, VT, FF, CR, and U+2000; U+200B is not whitespace. Otherwise return false. Source: .NET String.IsNullOrWhiteSpace, https://learn.microsoft.com/en-us/dotnet/api/system.string.isnullorwhitespace?view=net-10.0

### R02 — Integer clamp
Inputs: three signed 32-bit integers v, lo, hi. If lo>hi, throw ArgumentException. Otherwise return lo when v<lo, hi when v>hi, or v when within the inclusive range. No arithmetic overflow is relevant. Source: .NET Math.Clamp(Int32, Int32, Int32), https://learn.microsoft.com/en-us/dotnet/api/system.math.clamp?view=net-10.0

### R03 — Median
Input: finite list of integers (absolute values <= 1000000). Return the middle value of the sorted list for odd length and arithmetic mean of the two middle values for even length. Empty input raises StatisticsError. Ignore numeric return type differences; compare numeric values. Source: Python 3.14 statistics.median, https://docs.python.org/3.14/library/statistics.html#statistics.median

### R04 — Version core
Input: ASCII string. Accept exactly three nonempty decimal digit sequences separated by two periods. Each sequence is either 0 or begins with 1–9; only digits may follow. Reject any other string, including suffixes, prefixes and spaces. This function validates only the core, not full SemVer. Source: SemVer 2.0.0 §2, https://semver.org/spec/v2.0.0.html

### R05 — JSON number token
Input: ASCII string, with no surrounding whitespace removed. Validate a single number token: optional minus, integer part consisting of zero alone or a nonzero digit followed by digits; optional decimal point followed by at least one digit; optional e/E followed by optional sign and one or more digits. The entire input must match. Return Valid or Invalid; numeric conversion and range limits are excluded. Source: RFC 8259 §6, https://www.rfc-editor.org/rfc/rfc8259.html#section-6

## Main — Medium

### R06 — Calendar date
Inputs: integer year, month, day. Valid years 1–9999 and months 1–12. Day starts at 1 and cannot exceed the month length. April, June, September and November have 30 days; February has 29 in a leap year, otherwise 28; other months have 31. A leap year is divisible by 4, except centuries not divisible by 400. Return Valid or Invalid. Source: Python 3.14 datetime.date, https://docs.python.org/3.14/library/datetime.html#datetime.date

### R07 — Strict IPv4 network
Input: string, a candidate in dotted-decimal address/prefix form. Require exactly one slash, four ASCII decimal octets before it, each 0–255 without redundant leading zeros, and a canonical decimal prefix 0–32 after it (study restriction: no leading zeros except zero itself). For prefix p, the last 32-p address bits must be zero. Return Valid or Invalid. Excluded from the input domain: IPv6 addresses with or without a prefix, dotted-notation masks after the slash, and an address of four dot-separated ASCII digit groups with no slash (omitted prefix). Any other string that violates these rules, including one without a slash, is Invalid. Source: Python 3.14 IPv4Network, strict=True, https://docs.python.org/3.14/library/ipaddress.html#ipaddress.IPv4Network

### R08 — Numeric schema constraints
Input: any parsed JSON value. A value passes only if it is a JSON number (booleans are not numbers), satisfies minimum 0 inclusive and exclusiveMaximum 100, and is a multiple of 2.5. Evaluate exact decimal arithmetic; nonfinite numbers are not JSON values. Return Valid or Invalid. Study schema: {"type":"number","minimum":0,"exclusiveMaximum":100,"multipleOf":2.5}. Source: JSON Schema numeric types, Draft 2020-12 profile, https://json-schema.org/understanding-json-schema/reference/numeric

### R09 — Numeric form control
Input: abstract control state, either empty, bad numeric input, or a finite decimal numeric value. The control is required and has min=0, max=100, step=10, with step base 0. Empty and bad input fail; numeric values pass only if they lie within the inclusive range and are integer multiples of ten from the step base. Use exact arithmetic. Return Valid or Invalid. Browser-specific UI, sanitization of programmatic assignments and localized typing are excluded. Source: MDN number input, https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/input/number

### R10 — Version precedence
Input: two syntactically valid SemVer 2.0.0 versions. Return -1, 0 or 1 by precedence. Compare core components numerically from left to right. For equal cores, a release outranks a prerelease. Compare prerelease identifiers left to right: numeric identifiers numerically; numeric identifiers rank below nonnumeric identifiers; nonnumeric identifiers by ASCII lexical order. If all shared identifiers agree, the longer prerelease ranks higher. Build metadata never affects precedence. Invalid versions excluded. Source: SemVer 2.0.0 §11, https://semver.org/spec/v2.0.0.html

## Main — Complex

### R11 — Recurrence rule validation (restricted profile)
Input: finite list of key/value pairs with keys FREQ, COUNT, UNTIL, INTERVAL, BYMONTH, BYMONTHDAY, BYDAY; values are strings. Return Valid or Invalid. No duplicate key; FREQ required with value DAILY, WEEKLY, MONTHLY or YEARLY. COUNT and UNTIL cannot coexist. COUNT and INTERVAL must be one or more ASCII digits (leading zeros permitted, no sign or spaces) with value 1–2147483647. UNTIL, if present, is a valid Gregorian UTC timestamp in YYYYMMDDTHHMMSSZ form (year 0001–9999, hours 00–23, minutes and seconds 00–59; fixed UTC DTSTART assumed). BYMONTH is a nonempty comma-separated list of integers 1–12. BYMONTHDAY uses nonzero integers -31..31 and cannot accompany WEEKLY. BYDAY uses comma-separated weekday tokens MO,TU,WE,TH,FR,SA,SU, optionally preceded by a nonzero ordinal -53..53; ordinals permitted only with MONTHLY or YEARLY. For list elements, use canonical signed decimal notation (optional minus, no plus or leading zeros); malformed elements are invalid. Keys, FREQ values, weekday tokens and the T and Z characters are case-sensitive and must be uppercase as written here. Any other key makes the rule Invalid; no other rule parts are accepted by this profile. No recurrence expansion or calendar feasibility check. Source: RFC 5545 §3.3.10, https://www.rfc-editor.org/rfc/rfc5545.html#section-3.3.10

### R12 — Stored cookie selection
Inputs: one already stored, syntactically valid cookie with lowercase ASCII DNS domain (no leading or trailing dot), absolute path, host-only flag, secure flag, session/persistent flag and expiry when persistent; request with lowercase DNS host (no trailing dot), absolute path, HTTPS or HTTP, and current timestamp. Return Send or DoNotSend. Expired persistent cookies (expiry <= now) are ineligible. Host-only requires exact host match; otherwise exact domain or dot-delimited suffix match suffices. Path matches when equal, or cookie path is a prefix and either ends in slash or the next request-path character is slash. Secure cookies require HTTPS in this profile. All applicable conditions must hold. Exclude public suffix checking, IP addresses, SameSite, cookie creation, and script access. Source: RFC 6265 §§5.1.3, 5.1.4, 5.3, 5.4, https://www.rfc-editor.org/rfc/rfc6265.html

### R13 — Conditional HTTP request decision
Inputs: GET, HEAD or PUT; existing representation with strong entity tag and known last-modified date; optional If-Match and If-None-Match (wildcard or nonempty valid list of strong/weak tags), optional valid If-Unmodified-Since and If-Modified-Since dates. Assume baseline response succeeds, no duplicate-change exception, no Range. Evaluate in order: If-Match (strong comparison; wildcard matches existing representation), failure gives 412. If-Match absent, If-Unmodified-Since fails with 412 if modified later than supplied date. Next If-None-Match (weak comparison ignoring weakness; wildcard matches existing representation): any match returns 304 for GET/HEAD or 412 for PUT. Only when If-None-Match absent and method GET/HEAD, If-Modified-Since returns 304 if modification date <= supplied date. Otherwise return Proceed. Dates compared at whole-second resolution. Source: RFC 9110 §§13.1, 13.2.2, https://www.rfc-editor.org/rfc/rfc9110.html#section-13

### R14 — Single byte range resolution
Inputs: nonnegative integer resource length L and one bare bytes range candidate string (start-end, start-, or -suffix). Numbers must use canonical nonnegative decimal notation (0, or a nonzero digit followed by digits); a noncanonical number such as 01 is malformed syntax. Return Invalid for malformed syntax or end<start. Candidates containing a comma or beginning with a bytes= unit prefix or a Range: header name are outside the input domain. For L=0 return Unsatisfiable for any syntactically valid range (explicit study choice for empty representations). For L>0, a start >= L is Unsatisfiable; otherwise closed range resolves to [start,min(end,L-1)], open range to [start,L-1]. Suffix zero is Unsatisfiable; positive suffix resolves to [max(0,L-suffix),L-1]. Results are inclusive offsets. No HTTP status mapping, multiple ranges, Range ignoring or overflow. Source: RFC 9110 §14.1.2, https://www.rfc-editor.org/rfc/rfc9110.html#section-14.1.2

### R15 — Conditional postal address
Input: any JSON value. Valid only for objects with required string postal_code; optional country string limited to United States or Canada. Absent country defaults to United States for validation only (no mutation). US code must be exactly five ASCII digits, optionally followed by hyphen and four ASCII digits. Canadian code must match uppercase ASCII letter/digit/letter, single space, digit/letter/digit; no geographical lookup or prohibited-letter restriction. Extra properties ignored. Return Valid or Invalid. This is a researcher-defined schema profile inspired by the conditional validation example, not a comprehensive postal standard. Source: JSON Schema conditional validation, https://json-schema.org/understanding-json-schema/reference/conditionals

## Change log (researcher-side; do not send to the model)

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-11-18 | Initial contracts. |
| 0.2 | 2026-11-26 | Clarified four contracts before any Main run, to match the Draft Ground Truth interpretations and remove ambiguities found in review. R07: exactly one slash required; the omitted-prefix exclusion is limited to four dot-separated digit groups with no slash, and other slashless strings are Invalid. R11: COUNT/INTERVAL allow leading zeros; UNTIL year 0001–9999 and clock bounds stated; keys and tokens are case-sensitive uppercase; unknown keys are Invalid. R12: domains and hosts have no trailing dot. R14: noncanonical numbers are malformed (Invalid); comma lists and bytes=/Range: forms are outside the domain. P01–P03 and R01–R06, R08–R10, R13, R15 are textually unchanged. |
