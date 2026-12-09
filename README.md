# Equivalence Partitioning Errors in LLM-Based Test Case Generation

Research materials for the study *An Empirical Analysis of Equivalence Partitioning Errors in LLM-Based Test Case Generation*. The study counts five error types (E1–E5) in two-stage LLM runs: Stage 1 identifies partitions, and Stage 2 generates one test per partition.

The repository is private until submission. It will become the replication package referenced in the paper.

## Contents

| Path | Content |
|---|---|
| [Equivalence_Partitioning_Errors_IEEE_Revised_v2.docx](Equivalence_Partitioning_Errors_IEEE_Revised_v2.docx) | Current manuscript (IEEE format) |
| [idea.md](idea.md) | Short summary of the study and its status (Vietnamese) |
| [LLM_EP_Literature_References.md](LLM_EP_Literature_References.md) | Related work notes and the reference list |
| [Dataset/requirements.md](Dataset/requirements.md) | The 18 specification contracts (P01–P03 pilot, R01–R15 main) |
| [Dataset/protocol_v0.2.md](Dataset/protocol_v0.2.md) | Run procedure, prompts and annotation rules |
| [Dataset/model_setup.md](Dataset/model_setup.md) | Models, versions and settings |
| `Dataset/GroundTruth/` | Reference partitions, fixtures and review decisions |
| `Dataset/ReferenceImpl/` | Oracles and the verification scripts for the ground truth |
| `Dataset/Evaluation/` | Annotation format and the metrics script |
| [Dataset/Runner/](Dataset/Runner/README.md) | Run kit: qwen runner script, Sonnet run files generator, run log sync (guide in Vietnamese) |
| [Dataset/Freeze/](Dataset/Freeze/README.md) | Ground truth freeze: automated checks, review forms, freeze script (guide in Vietnamese) |
| `Dataset/Result/` | Raw run outputs: `Pilot/`, `FormatCheck/`, `Main/` per model |
| `Dataset/Reports/` | Verification and pilot reports |
| [Dataset/MANIFEST.md](Dataset/MANIFEST.md) | File inventory and change history |

## Checking the ground truth

Python 3 with the standard library is enough for these checks. Run them from the repository root:

```
python Dataset/ReferenceImpl/verify_R06_R10.py
python Dataset/ReferenceImpl/verify_R11_R15.py
python Dataset/ReferenceImpl/verify_pilot.py
python Dataset/ReferenceImpl/check_predicate_tables.py
python Dataset/ReferenceImpl/mutation_test.py
python Dataset/Evaluation/selftest/run_selftest.py
```

`verify_R01_R05.py` also needs PowerShell 7 and .NET; see [Dataset/ReferenceImpl/README.md](Dataset/ReferenceImpl/README.md).

## Rules for this repository

- Text files are stored with LF line endings (`.gitattributes`), so file hashes match on every machine.
- The ground truth is frozen with a git tag (`gt-freeze-*`) before the first main run; `Dataset/GroundTruth/FREEZE.md` records the SHA-256 of every locked file. After the tag, changes to locked files go through the decision log and a new freeze.
- Third-party papers (PDF) are not stored here; the reference list links to them.
