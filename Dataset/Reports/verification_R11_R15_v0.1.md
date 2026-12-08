# R11–R15 Draft verification report v0.1

Run date 2026-11-25 (Asia/Saigon). The Complex verifier passed on CPython 3.13.2. All five references remain **Draft**. The run used local reference inputs and did not invoke a model or send HTTP requests.

```powershell
python -B Dataset/ReferenceImpl/verify_R11_R15.py
```

| Requirement | Obligations | In-domain fixtures | Scope guards | Generated probes | Oracle comparisons |
|---|---:|---:|---:|---:|---:|
| R11 | 15 | 35 | 3 | 12,468 | 12,503 |
| R12 | 5 | 19 | 5 | 4,992 | 5,011 |
| R13 | 6 | 18 | 7 | 3,072 | 3,090 |
| R14 | 10 | 24 | 6 | 2,272 | 2,296 |
| R15 | 10 | 27 | 0 | 518 | 545 |
| Total | 46 | 123 | 21 | 23,322 | 23,445 |

A comparison counts one input checked against the separate oracle. A fixture and a probe can share the same input. The 21 scope guards exercise the domain validators. The verifier reconciled all 144 documented cases with their JSON values and exercised every reference obligation with both fixtures and generated probes.

- R11 crosses optional keys and frequencies, checks Gregorian dates and timestamp syntax, and permutes the order of a complete rule. The separate validator uses list membership sets and `datetime.strptime`.
- R12 crosses expiry, host, path, secure flag and scheme. The separate computation enumerates DNS-label suffixes and path boundary candidates and checks their conjunction with expiry and scheme.
- R13 crosses three methods, tag conditions and date comparisons. Fixed cases include weak and strong matches, equality at the date boundary, and a present condition that suppresses the associated date check.
- R14 crosses range shapes and small resource lengths, and verifies 5,000-digit offsets with exact integer outcomes. The separate oracle uses a grammar and half-open interval intersection.
- R15 crosses JSON shapes, country routes and postal patterns. Both computations were checked for input preservation, including on the default-US route.

An intentionally changed result type and an injected mutation of an R15 input were both rejected in memory. The Simple and Medium suites passed again with 35,000 and 213,260 comparisons respectively. Their historical snapshots and the 26 Phase A originals matched their recorded hashes. The Main output directory was absent.

The test families corroborate the scoped candidate behavior. They leave the full-domain arguments and the Draft choices on syntax, scope and partition granularity for independent review. See the [review register](../GroundTruth/review_decisions_R11_R15.md).

## SHA-256 of the verified Draft snapshot

| Workspace-relative path | SHA-256 |
|---|---|
| `Dataset/requirements.md` | `469a88c6aeb4b9b6ab26268b3aa3b00fa0a97cd38959a31b939bac4a23e794fe` |
| `Dataset/protocol_v0.2.md` | `78bb714debacea74de0da6930079dab9143e348aeb0a8e613862c32959800299` |
| `Dataset/GroundTruth/review_decisions_R11_R15.md` | `5ee4a2246013bc55cbe151dd7bc906af77029efcde78f8f55de0beb674ee14fe` |
| `Dataset/GroundTruth/Main/R11.md` | `90d0c14ff3d752e5ba3e726ea71d4f278c95c257ab26c7c60f50cb80cfc781b6` |
| `Dataset/GroundTruth/Main/R12.md` | `44d5b60f789d8d9457bbaa13ba2f8b2847ee00e3f32da7c7c32b438d362eed19` |
| `Dataset/GroundTruth/Main/R13.md` | `bbb7623804febca9dc92800abc32fac456eb171f319f37ee111fee072b58568b` |
| `Dataset/GroundTruth/Main/R14.md` | `6485238cff3a90c6d28242395b4fd67e47817073177da273c88b883bc5022d8b` |
| `Dataset/GroundTruth/Main/R15.md` | `df2638f3cad00e26e21d6cbf28c2758b9261ac13afce9d07d6ba8467319db578` |
| `Dataset/GroundTruth/Main/cases_R11_R15.json` | `8615b56a154b82918fdbbc8dfcc86d19393e7b6000236a66afe63418c68e975a` |
| `Dataset/ReferenceImpl/README_R11_R15.md` | `f7e78b3113c3c6b27fcdf265512fdfbbf271ebfe934ea50b374a96f007f7e83e` |
| `Dataset/ReferenceImpl/oracles_R11.py` | `004d194fa88b614d62f198b97ad1b5d7a6cd7d35f1464ab94333e8ab99cec38e` |
| `Dataset/ReferenceImpl/oracles_R12_R13.py` | `806ea78eba7a5ef40b082038575c555a8073789a250042b0c3754e42f0df1208` |
| `Dataset/ReferenceImpl/oracles_R14_R15.py` | `c4504830a8c3c5a50a8474572c1f457c5349582ee33f3f9b81dc4767092af11b` |
| `Dataset/ReferenceImpl/verify_R06_R10.py` | `2306b61001d161358f62ddea5139fb3dce8463509c9e471dd4e9c467f2d886e6` |
| `Dataset/ReferenceImpl/verify_R11_R15.py` | `019e8110a4db2e3555f17fa8131bc94796c044a0f8f7deb8268980eec13de01a` |
