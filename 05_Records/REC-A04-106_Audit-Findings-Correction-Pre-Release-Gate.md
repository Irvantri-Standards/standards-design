# REC-A04-106 — Audit Findings Correction Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-106` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-24` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.1)`, `A02 (v6.2.0)`, `A04 (v2.0.0)`, `B05 (v1.3.0)`, `D01 (v1.4.1)`, `D03 (v2.2.1)`, `E01 (v2.8.0)`, `E04 (v2.4.3)`, `E05 (v2.2.3)`, `G02 (v2.0.1)`, `G03 (v1.2.1)`, `H02 (v3.1.0)`, `Library-Index.md (v2.8.11)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v2.0.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.8.11)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `A01` | Reserved series list in `§5.4.4` names only `F` (`F-102-10`) | `v6.0.1` |
| `A02` | `07_Documentation/` and `08_Tools/` stated as active in `§5.5.1` and `A02-C5` (`F-102-10`) | `v6.2.0` |
| `B05` | Minimum diagram label size in `§5.2.1` and `B05-C2` (`F-102-06`) | `v1.3.0` |
| `D01`, `D03` | `08_Tools/` paths in Section 7 (`F-102-02`) | `v1.4.1`, `v2.2.1` |
| `E01` | Minimum header and footer text size in `§5.2.1` and `E01-C2` (`F-102-06`); `08_Tools/` paths in notes (`F-102-02`) | `v2.8.0` |
| `E04` | Retired archive suffixes removed from `§2.2` (`F-102-08`) | `v2.4.3` |
| `E05` | `08_Tools/` paths in `§5.9.2` (`F-102-02`) | `v2.2.3` |
| `G02` | Retired mirror removed from `§2.1` (`F-102-08`) | `v2.0.1` |
| `G03` | `08_Tools/` paths in `§5.2.3` and `G03-C11` (`F-102-02`); old `A04` pins dropped from notes (`F-102-09`) | `v1.2.1` |
| `H02` | `H02-C1` names the value `R0 only` (`F-102-03`) | `v3.1.0` |
| `TPL-G01-01` | `08_Tools/` path in the Conformance block (`F-102-02`) | `G01 (v8.0)`, unchanged |
| `PUB-01`–`PUB-05` | Source manifests; paths in `PUB-04` and `PUB-05`; the `PUB-01` status shown in `PUB-02` | `v2.2.20`, `v2.22.1`, `v1.7.1`, `v1.4.2`, `v1.21.1` |

**Trigger.** Issue [#368](https://github.com/Irvantri-Standards/standards-design/issues/368), which corrects findings of `REC-A04-102`. The Repository Owner chose the minimum sizes on `2026-12-24` ("Use current sizes").

## 2. Method

* **Automated check:** `python3 08_Tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s 08_Tools/tests -v`.
* **Additional measurements:** a text search for the old path and for mirror instructions, and a reading of text sizes in the `standards-pageworks` styles at `a8dfab9` and in tracked `SVG` files. No exported `PDF` was measured.

## 3. Automated Library Check Evidence (`A04 (v2.0.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 185 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.8.11) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 103 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 84 files scanned, 1053 hex values against 72 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 116 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 378 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 17 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | Not applicable: no active HTML templates, so nothing was tested |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Header and footer minimum | `E01-C2` | Pass | `standards-pageworks` `src/index.css` at `a8dfab9`: running header section name, status badge, footer and footer code are `8pt`; the header status banner is `7pt`. None is below the new minimum. |
| Diagram label minimum | `B05-C2` | Pass | `E05 §5.6.4` already requires `9 pt`; `diagramSvg.ts` enforces `12` px. The four tracked README diagrams use `15px` or more at scale `1.0`. |
| Version increments | `A01 §5.5.3`–`§5.5.5` | Pass | No `SHALL` clause is removed or renumbered, and no output found in use becomes nonconforming, so none is `MAJOR`. `A02`, `B05`, `E01` and `H02` are `MINOR`; path, scope-note and list corrections are `ERRATA`. Reviewer judgment. |
| Old paths and mirror text | `A02 §5.5.1`, `A01 §5.9.3` | Pass | `git grep` finds `tools/` only in history, test data, older-revision support and the note in `A02 §5.5.1`. No active text instructs use of the mirror. |
| Audit duty | `A04 §5.1.2` | Pass | No `MAJOR` revision, so no new Event-Driven Audit is due. |

## 5. Non-Conformity Register (`A04 (v2.0.0) §5.2.2`)

No new finding. The eight findings of issue #368 stay `Open` in `REC-A04-102` until the Approver accepts the evidence in its §4.3.

## 6. Closure Verification (`A04 (v2.0.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`. Closure takes effect only when the Approver signs off through the authorized release merge.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`51515407533`](https://github.com/Irvantri-Standards/standards-design/actions/runs/51515407533) on commit `f5a1b27` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
