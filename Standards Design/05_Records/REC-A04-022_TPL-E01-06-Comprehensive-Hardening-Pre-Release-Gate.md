# REC-A04-022 — TPL-E01-06 Comprehensive Hardening Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-022` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-11-28` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A02 (v2.0.0)`, `A04 (v1.2.1)`, `B01 (v2.1.1)`, `B02 (v2.1.0)`, `B03 (v2.0.0)`, `B04 (v1.2.0)`, `C04 (v1.0.2)`, `D01 (v1.1.0)`, `D03 (v2.0.1)`, `D04 (v1.3.0)`, `E01 (v2.6.2)`, `E02 (v1.1.1)`, `E03 (v1.1.1)`, `E05 (v2.1.0)`, `Library-Index.md (v2.0.6)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.0.6)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `TPL-E01-06` | Comprehensive 3-stage hardening across 38 audited defects (`H-01`–`H-10`, `M-01`–`M-17`, `L-01`–`L-11`): continuation `<thead>` row integrity, review watermark propagation, running-header overlap & all-page preflight measurement, footnote cycle & fence-aware parser guards, reserved UI ID blocking, SVG `DOMParser` color/SMIL sanitization, PDF finisher edge cases (`pdf-finish.js`, `pdf_finish.py`), strict normative Export Blocks, Word/Google Docs paste fixes, two-sided even-page parity, optional authoring-UI dark mode (`AST-D01-02`, keeping the A4 document stage and exports strictly light paper), `44 px` touch targets, `320 px` Compact layout, `NotoSansMono-Bold.ttf` embed, exact `16.0 mm` cover/back margins, and expanded regression tests | `E01 (v2.6)` (pin unchanged) |
| `Library-Index.md` | Errata sync updating the `TPL-E01-06` Section 5 entry and registering `REC-A04-022` (`Closed`) in Section 7 | `v2.0.6` |

**Trigger.** From-scratch element-by-element audit of `TPL-E01-06` requested by the Owner (`2026-11-28`), followed by Owner approval to remediate all 38 verified defects and adopt an optional UI-only dark mode in one pull request.

## 2. Method

* **Automated checks:** `python3 -m unittest discover -s tools/tests -v` (`36/36` pass), `node tools/tests/test_pdf_finish.mjs` (`6/6` pass), `make build-check` (`4/4` pass), and `python3 tools/library_checks.py --report-dir check-report` (`13/13` non-`pypdf` checks pass locally; `pdf-preflight` and `press-export` require `pypdf` and are verified in GitHub Actions `CI` alongside `tools/e2e/verify_document_master.mjs`).
* **Headless Chromium verification:** Live browser evaluation of `TPL-E01-06_Formal-Document-Master.html` via `file://` in Google Chrome (`1440×900` and `320×800`, light/dark/system color schemes, screen and print media) with zero external network requests and zero page errors.

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 23 standard headers compared; 81 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.0.6) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 31 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 4 publications checked (72 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 24 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 23 standard review dates (0 due within 30d) and 22 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 45 files scanned, 1015 hex values against 46 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 201 tokens (96 colour, 2 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 182 --is-* references resolved across 4 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 73 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 133 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | Measured locally with `pypdf 7.1.1` on exports of the release `TPL-E01-06` (sample document, `8,430,184` bytes, `SHA-256` `1b6fee86…`): digital A4 finished with `tools/pdf_finish.py`, `18` pages at `209.89 × 297.01 mm` (`±0.5 mm`, `E01 §5.4.5`), `7` embedded fonts, `22` `sRGB` values all on `B02`, `0` findings; press file below. Also verified in CI run `46199550509` |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | `tools/fixtures/TPL-E01-06_press-layout.pdf` regenerated from the release template (**Export press PDF**, sample document); `tools/press_export.py` produced `18` pages, TrimBox `210 × 297 mm`, BleedBox `3 mm` on every side, `PDF/X-4`, `FOGRA39` OutputIntent, `23` fixed `B02` `CMYK` builds, maximum total ink `250%`, preflight passed. Also verified in CI run `46199550509` |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 2 HTML templates measured; 1 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared (including `NotoSansMono-Bold.ttf`) |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `TPL-E01-06` | `E05-C4` (Multi-page table integrity) | Pass | 45-row stress table with 3-line wrapped `<thead>`: all `45/45` rows visible across continuation pages, `0` dropped rows, `0` false width blocks. |
| `TPL-E01-06` | `E02-C2`, `E01-C5` (Watermark & running header) | Pass | Review watermark renders `"SYNC REQUIRED"` centered on main pages (`--wm-text` propagated, `opacity: 0.12`); running header with banner + section name sits at `38.65 mm < 40 mm` body top; all main pages measured for overflow. |
| `TPL-E01-06` | `E05-C7`, `E05-C6` (Parser, SVG & Export Blocks) | Pass | Circular `[^a]` raises Export Block instead of crashing; fenced code blocks ignore `[^id]:` and `\pagebreak`; `{#live}` blocked without hijacking UI `#live`; `DOMParser` SVG validator blocks named/`hsl()` colors & strips SMIL; strict Export Blocks verified for `v0.0.0`, `v0.Y.Z` (`Z > 0`), `REC-A04-000`, Revision History dates/types/order, blank `<th>`, `H5`/`H6`, orphan `##`/skipped levels, unsorted Glossary, empty `signoff`, broken `#id` links, and `300 ppi` raster sizing (`1 px -> 0.1 mm`). |
| `TPL-E01-06` | `E05-C8`, `E05-C1` (Two-sided & paste) | Pass | Sample two-sided print renders `28` pages (even), every `H1` on odd pages (`11, 15, 21, 23, 25, 27`), back page on `28`; Word/Docs paste preserves combined bold+italic+del+sup, expands `rowspan`+`<br>`, and splits `ul`/`ol` transitions. |
| `TPL-E01-06` | `E05-C9` (PDF finisher) | Pass | `node tools/tests/test_pdf_finish.mjs` `6/6` pass including spaced `/Filter [ /FlateDecode ]`, array `/DecodeParms`, indirect `/Length N 0 R`, stale `/Outlines` removal, and non-zero generation preservation; `tools/pdf_finish.py` merges `/ViewerPreferences` and scans full `/Contents`. |
| `TPL-E01-06` | `D01-C2`, `B02-C6`, `D03-C1`, `D04-C2`, `B04-C2` (Optional dark UI & A11y) | Pass | Explicit `Dark` and OS `prefers-color-scheme: dark` switch `.ui` to `#111C2E` surface, `#F8FAFC` text, `#66B2FF`/`#0B1120` primary button, and `AST-B01-02` white symbol while `.stage` (`#F1F5F9`), `.pagedjs_page` (`#FFFFFF`), `:root`, and `@media print` stay strictly light; `0` visible UI controls under `44 px`; `320 px` Compact mode renders single-column with `12 px` gaps and `0` horizontal overflow; sample renders `18` pages with `0` issues and exact `16.0 mm` cover/back bottom margins. Playwright E2E (`verify_document_master.mjs`, `9/9`) passed in CI run [`46199550565`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46199550565). |
| `TPL-E01-06` | `E01-C5`, `E01 §5.5.10` (Release-commit exports) | Pass | The sample document loaded with `0` export checks and exported both files above from the release template; `tools/e2e/verify_document_master.mjs` `9/9`. |
| `TPL-E01-06` | `E05-C7` (Tool-only export checks) | Note | The `v0.0.0` / `REC-A04-000` placeholder, link-scheme allowlist, `26`-appendix cap and `300 ppi` raster-size Export Blocks are tool-side safeguards. `E05 (v2.1.0)` does not state them as clauses, so they are not conformance criteria until an `E05` revision adopts them; recorded as an `E05` follow-up for the Owner. |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`46199550509`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46199550509) on commit `8b33544` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
