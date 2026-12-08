# Literature Review & References — LLM-Based Equivalence Partitioning Test Generation

**Project:** `EP LLM`  
**Working paper:** *An Empirical Analysis of Equivalence Partitioning Errors in LLM-Based Test Case Generation*  
**Compiled:** 2026-12-02 · **Updated:** 2026-12-02 (author lists and quoted figures checked against the four local PDFs; references checked on the web and cited in the paper's Related Work section)  
**Status:** Literature working notes. Items marked *verified* were read in the local PDF; venue and final bibliographic metadata still need checking at the publisher before IEEE submission.

## 1. Scope and distinction between sources

This document summarizes **four scholarly papers already studied and used for the research design**, plus **technical specifications and API documentation** used to derive the experimental requirements. These are different source categories:

- **Scholarly literature (P1–P4):** Background, Related Work, and motivation for the evaluation methodology.
- **Technical/specification sources:** Source provenance for the scoped requirement contracts in `Dataset/requirements.md` (contract v0.2); they are not additional research papers.

The descriptions below started from the project's Vietnamese literature reviews (`Phan-tich-EP-LLM-theo-4-bai-duoc-chon.docx` and `Phan-tich-LLM-Equivalence-Partitioning.docx`) and were then checked against the PDFs in the project root. The text of each PDF was extracted with Microsoft Word for this check. Study-specific interpretations are labeled as implications, not as claims made by the cited authors.

## 2. Four core scholarly papers

### P1 — Evaluating Large Language Models for the Generation of Unit Tests with Equivalence Partitions and Boundary Values (2025)

- **Authors (verified):** Martín Rodríguez, Gustavo Rossi, Alejandro Fernandez — LIFIA, Faculty of Informatics, UNLP, La Plata, Argentina.
- **Source:** [arXiv:2505.09830](https://arxiv.org/abs/2505.09830) · [full text v1](https://arxiv.org/html/2505.09830v1). **Local PDF:** `2505.09830v1.pdf`.
- **Research focus:** Compare GPT-generated unit tests with manually written tests, emphasizing Equivalence Partitioning (EP) and Boundary Value Analysis (BVA).
- **Approach (verified):** OpenAI GPT-4-0613; Java and JUnit; an ad hoc set of software artifacts covering 10 scenarios (the text also speaks of five scenario categories). Three generation runs were selected, giving 40 test classes: 10 manual and 30 generated. Assessed with code coverage, mutation score (PiTest), test-smell detection, and manual qualitative review.
- **Findings (verified):** Generated tests identified the equivalence partitions in most scenarios. Four generated tests failed: one because of a call to a non-existent `setValue` method (0.0% coverage for scenario 06 in Run 1), three because of floating-point comparison errors. The authors conclude that LLMs still require human supervision.
- **Limitations:** Small set of scenarios (the authors note the 10-scenario limit), Java/JUnit context, a single model.
- **Relevance to our project:** The most direct EP-related prior work. It motivates checking **whether partitions are correctly identified** and **whether representative tests have correct inputs and expected results**, rather than relying on test counts or code coverage.
- **Not established by this paper:** That the E1–E5 taxonomy has been validated before; that must be tested separately.

### P2 — System Test Case Design from Requirements Specifications: Insights and Challenges of Using ChatGPT (2024)

- **Authors (verified):** Shreya Bhatia, Tarushi Gandhi, Dhruv Kumar, Pankaj Jalote — IIIT Delhi, India. The first two are marked as equal contributors.
- **Source:** [arXiv:2412.03693](https://arxiv.org/abs/2412.03693) · [full text v1](https://arxiv.org/html/2412.03693v1). **Local PDF:** `2412.03693v1.pdf` (arXiv stamp 4 Dec 2024).
- **Research focus:** Generate system test case designs from Software Requirements Specification (SRS) documents.
- **Approach (verified):** SRS documents of five delivered software engineering projects with functional and non-functional requirements; the model named in the paper is "ChatGPT-4o Turbo"; prompt chaining with an initial context-setting prompt, then prompts per use case. Quality was judged through feedback from the same developer teams.
- **Findings (verified):** About 87% of generated test cases were valid (87.7% in the detailed count) and the remaining 13% were not applicable or redundant. 15% of the valid test cases had not been considered by the developers.
- **Limitations:** Few projects; redundant output; assessment by the projects' own developers.
- **Relevance to our project:** Supports carefully scoped requirements, **staged prompting**, and explicit evaluation of test validity.
- **Difference from our project:** Tests derived from SRS and use cases, without an EP-specific error taxonomy.

### P3 — Generating High-Level Test Cases from Requirements using LLM: An Industry Study (2025)

- **Authors (verified, six):** Satoshi Masuda (Tokyo City University, Japan); Satoshi Kouzawa, Kyousuke Sezai, Hidetoshi Suhara, Yasuaki Hiruta, Kunihiro Kudou (VeriServe Corporation, Tokyo, Japan).
- **Source:** [arXiv:2510.03641](https://arxiv.org/abs/2510.03641) · [full text v1](https://arxiv.org/html/2510.03641v1). **Local PDF:** `2510.03641v1.pdf`.
- **Research focus:** Generate high-level test cases described in natural language from requirement documents, without a bespoke retrieval-augmented generation (RAG) system.
- **Approach (verified):** Prompting that first selects test-design techniques and then generates test cases. Evaluation on Bluetooth and Mozilla datasets that contain both requirement documents and high-level test cases. Generated and reference tests were matched by semantic similarity (embedding vectors, cosine similarity), with macro precision, macro recall and F1.
- **Findings (verified, with a caution):** The abstract reports macro recall of 0.81 (Bluetooth) and 0.37 (Mozilla). The tables give 0.84 for Bluetooth (Table IV, Proposed method 2; Table VI, GHL-F average over AVRCP, BAP, HFP and VDP) and 0.37 for Mozilla (Table IV, Proposed method 2; Table V, GHL-F average). The source of the abstract's 0.81 is not identified in the tables. **Before quoting a recall value, name the dataset, the method variant and the table.**
- **Limitations:** Semantic similarity is not behavioral correctness; extra generated tests lower precision.
- **Relevance to our project:** Motivates separating **partition identification (Stage 1)** from **test generation (Stage 2)** and evaluating each stage on its own evidence.
- **Difference from our project:** Covers several test-design techniques; our study focuses on EP and the E1–E5 error types.

### P4 — TESTEVAL: Benchmarking Large Language Models for Test Case Generation (2024; project PDF is v2)

- **Authors (verified, nine):** Wenhan Wang, Chenyuan Yang, Zhijie Wang, Yuheng Huang, Zhaoyang Chu, Da Song, Lingming Zhang, An Ran Chen, Lei Ma — University of Alberta, The University of Tokyo, University of Illinois Urbana-Champaign, Huazhong University of Science and Technology. The first three are marked as equal contributors.
- **Source:** [arXiv:2406.04531](https://arxiv.org/abs/2406.04531) · [full text v2](https://arxiv.org/html/2406.04531v2). **Local PDF:** `2406.04531v2.pdf`.
- **Research focus:** Benchmark LLMs on code-driven test case generation and on reaching specific coverage targets.
- **Approach (verified):** 210 Python programs from LeetCode; three tasks: overall coverage, targeted line/branch coverage, and targeted path coverage.
- **Findings (verified):** Models do better on overall coverage than on covering specific lines, branches or paths. The abstract says 17 LLMs were evaluated; the targeted line coverage discussion says "12 out of 16 LLMs" did not improve significantly. Check which model is missing from that task before quoting a model count.
- **Limitations for our study:** Code-structure coverage is not specification-level EP coverage.
- **Relevance to our project:** Supports **target-specific coverage measures** and avoiding the inference that more generated tests mean a better test suite.
- **Publication (checked on the web, 2026-12-02):** published in *Findings of the Association for Computational Linguistics: NAACL 2025*, pp. 3547–3562, doi: 10.18653/v1/2025.findings-naacl.197 ([ACL Anthology](https://aclanthology.org/2025.findings-naacl.197/)), under the title "TestEval". The published version reports **sixteen** evaluated LLMs, which resolves the 16/17 discrepancy of the arXiv v2 PDF. The paper cites this version.

## 3. Comparison table

| Paper | Primary input | Core evaluation approach | Relationship to EP | Our use |
|---|---|---|---|---|
| P1 | Java code and requirements | Coverage, mutation, test smells, manual review | **Directly EP/BVA focused** | Strongest EP foundation; input and expected-result correctness |
| P2 | SRS / use cases | Developer review of validity, applicability, redundancy | Indirect | Specification clarity and staged prompting |
| P3 | Industry requirement documents | Semantic matching with reference tests; precision, recall, F1 | EP is one of several test-design techniques | Staged generation and reference mapping |
| P4 | Python programs | Overall and targeted line/branch/path coverage | Indirect | Evaluating specific coverage obligations |

## 4. How the literature informs the current study

**Current study (state on 2026-12-02):**

- **Paper draft:** `Equivalence_Partitioning_Errors_IEEE_Revised_v2.docx`, with the author block, extended Abstract, Related Work (Section II), revised Methodology with Table I, and eight references. Results and Conclusion are still placeholders.
- **Pilot:** P01 (factorial), P02 (restricted CSV record parser), P03 (inventory update / Gilded Rose), three runs each. All nine runs have an **AI draft re-annotation** under protocol v0.2 ([report](Dataset/Reports/pilot_readjudication_v0.2.md)), which is not an independent annotation. Independent annotation is pending.
- **Main:** R01–R15 (5 Simple, 5 Medium, 5 Complex), three runs each; **45 main runs planned, not yet run**.
- **Stage 1 prompt:** identify valid and invalid partitions, including interactions; no tests yet.
- **Stage 2 prompt:** one representative test per Stage 1 partition, with concrete input and expected output.
- **Ground Truth:** Draft references with fixtures, executable oracles, mutation testing and a partition-table check for R01–R15, and v0.2 references for P01–P03. It must be independently reviewed and frozen before Main, and never derived from the evaluated model's output.

### Five error types (names as in the paper)

| Type | Meaning | Assessment unit |
|---|---|---|
| **E1 — Missing reference partition** | A reference obligation is not fully represented by the union of correctly identified generated regions (recorded as partial or absent) | Reference obligation |
| **E2 — Incorrect identified partition** | A generated partition or subpartition asserts a wrong condition, classification or behavior | Generated partition/subpartition |
| **E3 — Correctly identified partition without test** | A correct generated partition or subpartition has no linked test | Correct generated partition/subpartition |
| **E4 — Invalid test input** | A test input is missing, malformed, outside the input domain, or outside its claimed partition | Test case |
| **E5 — Incorrect expected result** | The expected result contradicts the oracle for the actual evaluable input | Test case |

**Refinement policy:** If the LLM splits a reference partition into several correct subpartitions, each one is evaluated separately and a larger count is not an error. The union of correct regions is checked against each reference obligation. A wrong subpartition is E2 on that unit only. E1 does not imply E3. E4 and E5 are scored independently.

**Protocol v0.2 rules to keep consistent in the paper:** units that concern only inputs the contract explicitly excludes are labeled `out_of_scope` and are not assessed for E2–E5. A missing expected result is incompleteness, not E5. An undefined oracle makes E5 not assessable.

**Contribution being investigated, not yet established:** a stage-aware, multi-label error taxonomy and reference-mapped scoring protocol. The four papers motivate this design; a broader, dated literature search is needed before claiming that no earlier study uses an equivalent method.

**Research questions** (as in `Equivalence_Partitioning_Errors_IEEE_Revised_v2.docx`):

- RQ1: How frequently does each error type occur at the run level?
- RQ2: How many eligible annotation units are affected within each error type?
- RQ3: Which error types co-occur within a run?

## 5. Technical and standards references used for the requirement dataset

These sources support the **researcher-adapted contracts** in `Dataset/requirements.md` (contract v0.2; the v0.1 text is kept in `Dataset/requirements_v0.1.md`). Sources were accessed on 2026-11-18. Living documents (API docs, MDN, WHATWG, the kata repository) should be cited with that access date. The exact scoped contract takes precedence over broader standard behavior. Table I of the paper lists the main requirements with these sources.

| Requirement(s) | Technical source | Year / version | Canonical link |
|---|---|---|---|
| P01 | Python 3.14 `math.factorial` | Python 3.14 (2025) | https://docs.python.org/3.14/library/math.html#math.factorial |
| P02 | RFC 4180 §2 — CSV | 2005 | https://www.rfc-editor.org/rfc/rfc4180.html#section-2 |
| P03 | Gilded Rose Refactoring Kata requirements and starter implementation | Living repository | https://github.com/emilybache/GildedRose-Refactoring-Kata/blob/main/GildedRoseRequirements.md |
| R01 | .NET `String.IsNullOrWhiteSpace` | .NET 10 (2025) | https://learn.microsoft.com/en-us/dotnet/api/system.string.isnullorwhitespace?view=net-10.0 |
| R02 | .NET `Math.Clamp` (`Int32`) | .NET 10 (2025) | https://learn.microsoft.com/en-us/dotnet/api/system.math.clamp?view=net-10.0 |
| R03 | Python 3.14 `statistics.median` | Python 3.14 (2025) | https://docs.python.org/3.14/library/statistics.html#statistics.median |
| R04, R10 | Semantic Versioning 2.0.0 (§2, §11) | 2013 | https://semver.org/spec/v2.0.0.html |
| R05 | RFC 8259 §6 — JSON numbers | 2017 | https://www.rfc-editor.org/rfc/rfc8259.html#section-6 |
| R06 | Python 3.14 `datetime.date` | Python 3.14 (2025) | https://docs.python.org/3.14/library/datetime.html#datetime.date |
| R07 | Python 3.14 `IPv4Network(strict=True)` | Python 3.14 (2025) | https://docs.python.org/3.14/library/ipaddress.html#ipaddress.IPv4Network |
| R08 | JSON Schema numeric constraints, Draft 2020-12 validation vocabulary §§6.1–6.2, RFC 8259 §6 | 2020-12 profile | https://json-schema.org/understanding-json-schema/reference/numeric |
| R09 | MDN `input type=number` and WHATWG HTML Number state | Living documents | https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/input/number |
| R11 | RFC 5545 §3.3.10 (RRULE) and §3.3.5 | 2009 | https://www.rfc-editor.org/rfc/rfc5545.html#section-3.3.10 |
| R12 | RFC 6265 §§5.1.3, 5.1.4, 5.3, 5.4 — Cookies | 2011 | https://www.rfc-editor.org/rfc/rfc6265.html |
| R13, R14 | RFC 9110 §13 (conditional requests) and §14.1.2 (byte ranges) | 2022 | https://www.rfc-editor.org/rfc/rfc9110.html |
| R15 | JSON Schema conditional validation | 2020-12 profile | https://json-schema.org/understanding-json-schema/reference/conditionals |

## 6. IEEE references used in the paper

The Related Work section of `Equivalence_Partitioning_Errors_IEEE_Revised_v2.docx` (inserted 2026-12-02) cites the entries below, numbered in order of first citation. Bibliographic details of [1]–[4] and [8] were checked on the web on 2026-12-02. For [5]–[7] no published version was found, so the arXiv version is cited. [5] was noted on arXiv as under revision for JCC-BD&ET 2025, and a UNLP/CIC repository lists it as a conference document without proceedings details; re-check before submission.

[1] G. J. Myers, C. Sandler, and T. Badgett, *The Art of Software Testing*, 3rd ed. Hoboken, NJ, USA: Wiley, 2011.

[2] T. J. Ostrand and M. J. Balcer, "The category-partition method for specifying and generating functional tests," *Commun. ACM*, vol. 31, no. 6, pp. 676–686, Jun. 1988, doi: 10.1145/62959.62964.

[3] M. Schäfer, S. Nadi, A. Eghbali, and F. Tip, "An empirical evaluation of using large language models for automated unit test generation," *IEEE Trans. Softw. Eng.*, vol. 50, no. 1, pp. 85–105, Jan. 2024.

[4] W. Wang *et al.*, "TestEval: Benchmarking large language models for test case generation," in *Findings Assoc. Comput. Linguistics: NAACL 2025*, Albuquerque, NM, USA, Apr. 2025, pp. 3547–3562, doi: 10.18653/v1/2025.findings-naacl.197.

[5] M. Rodríguez, G. Rossi, and A. Fernandez, "Evaluating large language models for the generation of unit tests with equivalence partitions and boundary values," arXiv:2505.09830, May 2025.

[6] S. Bhatia, T. Gandhi, D. Kumar, and P. Jalote, "System test case design from requirements specifications: Insights and challenges of using ChatGPT," arXiv:2412.03693, Dec. 2024.

[7] S. Masuda, S. Kouzawa, K. Sezai, H. Suhara, Y. Hiruta, and K. Kudou, "Generating high-level test cases from requirements using LLM: An industry study," arXiv:2510.03641, Oct. 2025.

[8] J. Cohen, "A coefficient of agreement for nominal scales," *Educ. Psychol. Meas.*, vol. 20, no. 1, pp. 37–46, 1960.

Sources used for the checks: [CACM listing of Ostrand and Balcer](https://cacmb4.acm.org/magazines/1988/6/9944-the-category-partition-method-for-specifying-and-generating-fuctional-tests), [NSF PAR record of Schäfer et al.](https://par.nsf.gov/biblio/10500925), [ACL Anthology entry of TestEval](https://aclanthology.org/2025.findings-naacl.197/), [O'Reilly listing of Myers et al.](https://www.oreilly.com/library/view/the-art-of/9781118133156/), [UNLP/CIC repository record of Rodríguez et al.](https://digital.cic.gba.gob.ar/handle/11746/12673), and reference lists giving Cohen (1960) as vol. 20, pp. 37–46. The publisher city for [1] and the issue number of [8] come from common citation practice rather than a checked record.

## 7. Further literature

Eight sources support a first Related Work section, but the novelty statement still rests on the studies reviewed. A systematic search with stated databases, query terms, date range and inclusion criteria would make the gap statement defensible, and would likely add studies on LLM-based black-box or specification-based test design.

## 8. Local project source map

Since 2026-12-08 the working files live in the git repository `EP LLM/repo/`. Literature PDFs, older drafts and internal notes stay in the parent folder `EP LLM/` and are not committed.

```text
EP LLM/
├── 2406.04531v2.pdf, 2412.03693v1.pdf, 2505.09830v1.pdf, 2510.03641v1.pdf
├── Equivalence_Partitioning_Errors_IEEE_Revised.docx      previous draft (unchanged)
├── Equivalence_Partitioning_Errors_IEEE_Draft.docx / .pdf earlier draft
├── Phan-tich-EP-LLM-theo-4-bai-duoc-chon.docx             Vietnamese review of the four papers
├── Phan-tich-LLM-Equivalence-Partitioning.docx            earlier exploratory review
├── CODEX_HANDOFF_LLM_EP_RESEARCH_2026-11-24(_v2).md        handoff documents
└── repo/                                                   git repository
    ├── README.md
    ├── Equivalence_Partitioning_Errors_IEEE_Revised_v2.docx   current paper draft
    ├── LLM_EP_Literature_References.md                        this file
    ├── idea.md                                                 short project summary (Vietnamese)
    └── Dataset/
        ├── requirements.md (v0.2), requirements_v0.1.md
        ├── protocol.md, protocol_v0.2.md, pilot_ground_truth.md (v0.1), run_log.csv, MANIFEST.md, model_setup.md
        ├── GroundTruth/   Main/R01–R15 + fixtures, Pilot/P01–P03 + fixtures, review registers
        ├── ReferenceImpl/ oracles, verifiers, mutation testing, partition-table check
        ├── Evaluation/    annotation format, ep_metrics.py, self-test, pilot draft annotations
        ├── Reports/       verification, QA and pilot reports
        └── Result/Pilot/  P01_Run01.md … P03_Run03.md (raw model outputs, read only), test_ollama.md (trial run)
```

## 9. Notes for writing the IEEE paper

1. **Do not confuse literature papers with requirement-source standards.** P1–P4 belong in Related Work; RFCs, API docs and specifications belong in the dataset description (Table I).
2. **Keep the current focus.** Do not return to the older "Direct vs EP-guided prompting" proposal from an early review document; the paper studies stage-specific E1–E5 errors with two sequential prompts.
3. **Verify venue metadata at the publisher.** Prefer an official conference or journal record where one exists, otherwise cite the arXiv version used.
4. **Name the table and variant when quoting a number,** especially P3's recall values and P4's model count.
5. **Do not claim novelty from these four studies alone;** run and document a broader literature search first.
6. **Keep pilot findings provisional** until independent annotation and adjudication; Main Ground Truth must be reviewed and frozen before official runs.

---

*Next step: re-check the venues of [5]–[7] before submission and extend the literature search (Section 7).*
