# R01–R05 Draft verification report v0.1

Run date 2026-11-24 (Asia/Saigon). The verifier exited successfully with CPython 3.13.2, PowerShell 7.6.9, and .NET 10.0.14. All Ground Truth remains **Draft**. The commands operated on local reference code, static fixtures and generated verification inputs.

```powershell
python -B Dataset/ReferenceImpl/verify_R01_R05.py
```

| Requirement | Obligations | In-domain fixtures | Scope guards | Oracle comparisons | Method |
|---|---:|---:|---:|---:|---|
| R01 | 4 | 11 | 2 | 17,043 | .NET whitespace API, including null, empty, all 130 single characters and 16,900 ordered two-character strings |
| R02 | 4 | 12 | 3 | 741 | .NET Int32 clamp API on 729 ordered triples from nine integer values, plus fixtures |
| R03 | 3 | 9 | 4 | 3,915 | `statistics.median` on 3,906 ordered lists of length 0–5 over five values, plus fixtures |
| R04 | 4 | 19 | 2 | 2,026 | SemVer core regex on 1,365 bounded strings, 640 ASCII substitution probes, two 5,000-digit component probes and fixtures |
| R05 | 6 | 34 | 2 | 11,275 | JSON decoder on 11,111 bounded strings, 126 valid grammar combinations, four 5,000-digit token probes and fixtures |
| Total | 21 | 85 | 13 | 35,000 | Counts are comparisons, including repeated values when a fixture also occurs in a generated input family |

The 13 scope guards checked the draft domain handling. Each of the 21 obligations has at least one fixture. A separate consistency check matched the 98 Markdown case rows to their JSON records, checked all 26 original hashes, and confirmed that the fixture verifier rejects an intentionally incorrect expected value in memory.

R03 cites Python 3.14 documentation. This run exercised the installed CPython 3.13.2 implementation. Replication under 3.14 or documented acceptance of the runtime difference remains open. The R04 and R05 comparisons confirm acceptance outcomes for the tested inputs. Their invalid-region cut points are candidate reference definitions. The full-domain arguments appear in the individual documents and the independent review criteria are in the [review register](../GroundTruth/review_decisions.md).

## SHA-256 of the verified Draft snapshot

| Workspace-relative path | SHA-256 |
|---|---|
| `Dataset/GroundTruth/Main/cases_R01_R05.json` | `5d47e97e5aca821e3d7faeabac5aa06eb5182c533a6074afe84998044c019c6f` |
| `Dataset/GroundTruth/Main/R01.md` | `0235520920fe948698c48c755b1fed4fbcc7795e1875cabab9471835d6de3aa5` |
| `Dataset/GroundTruth/Main/R02.md` | `a6e7ac4d992bc5258c73e5b5c91179fdb3592bf4811fd67f70e1871c1c652072` |
| `Dataset/GroundTruth/Main/R03.md` | `7d478750e3d7260d9416a6dfbb04d19a95e6a63e2e1df65e7d5b5238b5f87ca3` |
| `Dataset/GroundTruth/Main/R04.md` | `612d9bd8facb452645fccc8aa90eccb37fed074557d08b3de9d22208e2e662f4` |
| `Dataset/GroundTruth/Main/R05.md` | `6162a718ef833bb4890878e04f21999b96b995a46203827ac1c444882c7076a9` |
| `Dataset/GroundTruth/review_decisions.md` | `eade3b1fb2fa73914f238e98f74dc54eb65fd88accc843ce163cc5187730370b` |
| `Dataset/ReferenceImpl/dotnet_oracles.ps1` | `6abac7bc45c98997671adc107fab35e7ab6b7c2da6eb6c58a80156849289eaab` |
| `Dataset/ReferenceImpl/oracles.py` | `4081c21b7a13c4aeae405233005b3529bc74c14d62d213079de043a4884e2ba0` |
| `Dataset/ReferenceImpl/README.md` | `4ea97c7caffa2e94a0d72b83fc4b6c7795b968e4355385fbfee6dd96697ff0d8` |
| `Dataset/ReferenceImpl/verify_R01_R05.py` | `ecfc42acaab375f0c33830bee2947e43fac3c02b32bb42c1585ecbf027aebdfa` |
| `Dataset/protocol_v0.2.md` | `78bb714debacea74de0da6930079dab9143e348aeb0a8e613862c32959800299` |
| `Dataset/requirements.md` | `469a88c6aeb4b9b6ab26268b3aa3b00fa0a97cd38959a31b939bac4a23e794fe` |
