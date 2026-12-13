# REC-A04-075 — Script Library Removal Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-075` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-13` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.1)`, `A02 (v4.1.0)`, `A04 (v1.3.0)`, `Library-Index.md (v2.5.32)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.32)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `06_Dependencies/Scripts/` (`Paged.js 0.4.3`, `marked 18.3.0`, `Turndown 7.2.5`, `turndown-plugin-gfm 1.0.2`) | Deleted: four unused vendored script libraries | removed from the active tree; stay in Git history and the Drive Cold Archive |
| `06_Dependencies/Dependencies-Manifest.md` | Section 4 (Script Libraries) removed; Revision History renumbered to Section 4 | `v2.1.1` to `v3.0.0` (Major: registered content removed) |
| `A02` | 5.5.1 layout tree no longer lists `Scripts/` | `v4.0.0` to `v4.1.0` (Minor: no compliant output is invalidated) |
| `PUB-01`, `PUB-02`, `PUB-03`, `PUB-05`, `Library-Index.md` | Source manifests and pins refreshed to `A02 (v4.1.0)`; Section 8 row "Script Libraries" removed | `PUB-01 v2.2.14`, `PUB-02 v2.11.2`, `PUB-03 v1.6.3`, `PUB-05 v1.9.2`, `Library-Index.md v2.5.32` |

**Trigger.** Issue `#224`. The Repository Owner decided on 2026-12-13 to follow the recommendation to remove the vendored script libraries, which were registered only for embedding in `TPL-E01-06` (retired in `REC-A04-027`). No tool in this repository uses them (`REC-A04-074` removed the last generators), and `Irvantri-Standards/standards-pageworks` lists none of them in `package.json` or `bun.lock`. Version levels were chosen from a `bump.py --dry-run` and the recommendation shown to the Owner: Major for the Manifest because registered content is removed (precedent `v2.0.0`), Minor for `A02` because only an illustrative layout entry is removed and no compliant output is invalidated (`A01 §5.5.3`–`§5.5.4`).

**Not changed.** `E01 §5.5.8` and `E05 §5.1.4` name no library. The `dependencies` library check keeps comparing fonts and the `ICC` profile; its script branch now has nothing to compare.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** `grep` finds no live reference to `06_Dependencies/Scripts/`, `Paged.js`, `marked` or `Turndown` outside records, revision history and the Pageworks ADR `0007`; a search of `standards-pageworks` found none in its dependencies.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 152 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.32) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 73 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 190 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Dependencies Manifest after removal | `A02-C10` | Pass | `dependencies` check compares the remaining checksummed files (fonts, `ICC` profile) and finds no unlisted or missing file |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`49101791763`](https://github.com/Irvantri-Standards/standards-design/actions/runs/49101791763) on commit `5c05543` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
