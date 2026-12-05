# REC-A04-042 — Tier 3 Endorsed Sub-Brand Lockup and Pageworks Asset Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-042` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-06` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A03 (v1.4.0)`, `A04 (v1.2.1)`, `B01 (v2.2.0)`, `Library-Index.md (v2.3.4)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.3.4)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `A03` | `§5.1.5` amended to permit verbatim Tier 3 Endorsement Line `a product of Irvantri Standards` (`Minor`) | `v1.4.0` |
| `B01` | Added `Tier 3` Endorsed Sub-Brand Lockup category (`§5.2.4`, `§5.3.2`–`§5.3.3`, `B01-C4`), `Governs` header, and `§7` Linked Artifacts (`Minor`) | `v2.2.0` |
| `AST-B01-24` | Registered Standards Pageworks Endorsed Lockup (`713 × 160` `SVG` for light surfaces) | `B01 (v2.2)` |
| `PUB-01` | Refreshed Table 6 build manifest and marks section tag to `A03 (v1.4.0)` and `B01 (v2.2.0)` (`Errata`) | `v2.2.9` |
| `PUB-02` | Synchronized governing standards and Table 6 build manifest to `A03 (v1.4.0)` and `B01 (v2.2.0)` (`Errata`) | `v2.3.3` |
| `PUB-03` | Synchronized source standards and Table 5 manifest to `A03 (v1.4.0)` and `B01 (v2.2.0)` (`Errata`) | `v1.5.4` |
| `REC-A04-041` | Tier 3 Endorsed Sub-Brand Lockup and Pageworks Asset Decision | `Approved` |

**Trigger.** Owner decision in `REC-A04-041` (`A01 §5.6.3` event-driven review).

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report`, `python3 -m unittest discover -s tools/tests -v`, `node tools/tests/test_pdf_finish.mjs`, `ruff check`, `mypy`, and drift checks (`build_tokens_css.py --check`, `build_readme.py --check`, `sync_pub01.py --check`, `sync_skills.py --check`).
* **Additional measurements:** Manual inspection of `AST-B01-24` (`02_Assets/AST-B01-24_Pageworks-Lockup.svg`) `SVG` geometry (`713 × 160`, `4.46:1`), `B02` palette colors (`#DE0029`, `#074C96`, `#092B55`, `#5F6C7E`, `#CBD5E1`), and `<title>`/`<desc>` accessibility metadata.

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 27 standard headers compared; 114 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.3.4) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 42 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (86 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 28 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 27 standard review dates (0 due within 30d) and 40 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 55 files scanned, 972 hex values against 67 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 253 tokens (124 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 96 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 149 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `A03` | `A03 §5.1.5` | Pass | Verbatim Tier 3 Endorsement Line `a product of Irvantri Standards` codified as an alternative to the Master Brand wordmark or lockup |
| `B01` | `B01-C1`, `B01-C2`, `B01-C4` | Pass | `§5.2.4` permits the verbatim endorsement line; `§5.3.2`–`§5.3.3` and `B01-C4` enforce `260 px` / `64 mm` width and `6 pt` / `9 px` cap-height floors for `Tier 3` Endorsed Sub-Brand Lockups |
| `AST-B01-24` | `B01-C1`, `B01-C5`, `A02-C3` | Pass | `713 × 160` `SVG` master uses authorized `B02` light-surface palette colors and is registered in `B01` `Governs` header, `B01 §7`, and `Library-Index.md` Section 5 |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`47580737036`](https://github.com/haryirfantri/standards-design/actions/runs/47580737036) on commit `8cee865` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
