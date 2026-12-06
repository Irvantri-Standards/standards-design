# REC-A04-043 — B02 v2.3 and D01 v1.4 Low-Brightness Control Tokens Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-043` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-07` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A04 (v1.2.1)`, `B02 (v2.3.0)`, `D01 (v1.4.0)`, `Library-Index.md (v2.4.0)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.4.0)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `B02` | Added digital-only control & strong-tint surfaces (`§5.2.3`), updated `§5.4.3` & `B02-C2`, and widened Dark (`§5.7.1`, `§5.7.3`) & Irvantri (`§5.8.1`) surface/border steps (`Minor`) | `v2.3.0` |
| `D01` | Extended `§5.2.1` & `§5.2.5` for digital control/strong-tint and Irvantri tokens; re-pinned `AST-D01-01` and `AST-D01-02` to `D01 (v1.4)` (`Minor`) | `v1.4.0` |
| `AST-D01-01` | Added `bg-control`, `bg-control-hover`, `bg-tint-strong`, Paired Ink Tokens `on-bg-control` & `on-bg-tint-strong`, and widened Dark/Irvantri primitives | `D01 (v1.4)` |
| `AST-D01-02` | Regenerated `119` unique `--is-*` custom properties across `:root`, `[data-theme="dark"]`, `@media (prefers-color-scheme: dark)`, and `[data-theme="irvantri"]` | `D01 (v1.4)` |
| `PUB-01` | Resynchronized embedded `GENERATED_CSS`/`GENERATED_JSON` and Table 6 build manifest to `B02 (v2.3.0)`, `D01 (v1.4.0)`, `AST-D01-01`–`02`, and `Library-Index.md (v2.4.0)` (`Errata`) | `v2.2.11` |
| `PUB-02` | Synchronized governing standards and Table 6 build manifest to `B02 (v2.3.0)`, `D01 (v1.4.0)`, `PUB-01 (v2.2.11)`, and `Library-Index.md (v2.4.0)` (`Errata`) | `v2.3.5` |
| `PUB-03` | Added new digital control & strong-tint tokens to YAML frontmatter, Table 1, Paired Ink note, and Appendix B `:root`; synced Table 5 manifest (`Minor`) | `v1.6.0` |

**Trigger.** Issue `#85` following **Standards Pageworks** UI review identifying low-brightness contrast subtlety in tonal surfaces and dividers across Light, Irvantri, and Dark modes (`A01 §5.6.3`).

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report`, `python3 -m unittest discover -s tools/tests -v`, `node tools/tests/test_pdf_finish.mjs`, `ruff check`, `mypy`, `python3 tools/build_tokens_exports.py --out-dir dist`, and drift checks (`build_tokens_css.py --check`, `build_readme.py --check`, `sync_pub01.py --check`, `sync_skills.py --check`).
* **Additional measurements:** Computed `WCAG` 2.2 luminance contrast across all new Light, Dark, and Irvantri pairs (`109` required pairings and `7` informative pairings in `tools/contrast-pairs.json`) and verified zero changes to `B02 §5.2.1` / `§5.6.1` fixed `ISO` Coated v2 `CMYK` print builds.

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 27 standard headers compared; 115 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.4.0) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 42 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (86 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 28 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 27 standard review dates (0 due within 30d) and 41 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 55 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 150 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `B02` | `B02-C1`, `B02-C2`, `B02-C5`, `B02-C6` | Pass | Preserved all `§5.2.1` and `§5.6.1` `CMYK` builds; added `§5.2.3` digital control/strong-tint surfaces (`#E2E8F0`, `#CBD5E1`, `#DBEAFE`) and widened `§5.7.1`/`§5.8.1` Dark & Irvantri steps (`109` required contrast pairs pass) |
| `D01` | `D01-C1`, `D01-C2`, `D01-C3` | Pass | All `265` tokens (`136` colour tokens across `3` themes) match `B02`; `AST-D01-01`/`02` and `PUB-01` verified drift-free; paired `on-bg-control` and `on-bg-tint-strong` meet `≥ 4.5:1` across Light (`11.56`–`14.48:1`), Dark (`8.58`–`12.30:1`), and Irvantri (`9.85`–`13.74:1`) |
| `PUB-01`–`PUB-03` | `A01-C10`, `A01 §5.7.5` | Pass | All `5` publications checked (`86` source standard references verified) with current compile date `2026-12-07` and precedence notice |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`47705178254`](https://github.com/haryirfantri/standards-design/actions/runs/47705178254) on commit `2c9b8cf` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
