# REC-A04-027 — Standards Pageworks v1.0 Output Parity Gate and Legacy Template Retirement

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-027` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-11-29` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A02 (v2.0.0)`, `A03 (v1.2.0)`, `A04 (v1.2.1)`, `B01 (v2.1.1)`, `B02 (v2.1.0)`, `B03 (v2.0.0)`, `D01 (v1.1.0)`, `D04 (v1.3.0)`, `E01 (v2.7.0)`, `E02 (v1.1.1)`, `E03 (v1.1.1)`, `E04 (v2.4.0)`, `E05 (v2.2.1)`, `Library-Index.md (v2.0.11)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the formal Phase 4 Output Parity Gate (`REC-A03-001` Condition 4) and Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.0.11)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `E01` | `MINOR` release (`v2.6.2` → `v2.7.0`): added `Standards Pageworks` definition (Section 4), designated **Standards Pageworks** (`REC-A03-001`, `haryirfantri/irvantri`, `apps/Standards-Pageworks/`) as the authoritative interactive authoring environment for formal documents and covers (`§5.5.12`), extended `E01-C5`, set `Governs` to `None`, and transitioned `TPL-E01-03` and `TPL-E01-06` to `Deprecated` (`99_Archive/`). | `v2.7.0` |
| `E04` | `MINOR` release (`v2.3.2` → `v2.4.0`): designated **Standards Pageworks** (`REC-A03-001`) as the authoritative interactive authoring environment for `16:9` presentation slide decks (`§5.4.6`), extended `E04-C4`, updated `Governs` to `TPL-E04-01`, `TPL-E04-03`, and transitioned `TPL-E04-02` to `Deprecated` (`99_Archive/`). | `v2.4.0` |
| `E05` | `ERRATA` release (`v2.2.0` → `v2.2.1`): updated Section 7 Linked Artifacts note to cite **Standards Pageworks** (`REC-A03-001`, `E01 §5.5.12`) superseding retired `TPL-E01-06`. | `v2.2.1` |
| `TPL-E01-03`, `TPL-E01-06`, `TPL-E04-02` | Transitioned from `Approved` to `Deprecated`, removed from active `03_Templates/`, and archived unmodified to Google Drive `99_Archive/` via `tools/publish_drive.py` (`A01 §5.7.3`; codes locked permanently against reuse per `A02 §5.3.2`). | `Deprecated` (`99_Archive/*_2026-11-29.html`) |
| `PUB-01`–`PUB-04` | Refreshed `PUB-01 (v2.2.4)`, `PUB-02 (v2.2.1)`, and `PUB-03 (v1.4.4)` build manifests and prose; released `PUB-04 (v1.2.0)` (`MINOR`) updating the author quick-start workflow to **Standards Pageworks (`v1.0`)**. | `PUB-01 (v2.2.4)`, `PUB-02 (v2.2.1)`, `PUB-03 (v1.4.4)`, `PUB-04 (v1.2.0)` |
| Tooling & Workflows | Removed retired HTML template build-drift checks from `Makefile`, `AGENTS.md`, `tools/build_readme.py`, `README.md`, and `.github/workflows/browser-e2e.yml` (retaining `AST-D03-02` Component Gallery E2E, `tools/pdf_finish.py`, and `tools/press_export.py`). | Repository tooling |

**Trigger.** Completion and CI verification of **Standards Pageworks (`v1.0`)** in `haryirfantri/irvantri` (`main` commit `72a68d9`, CI run [`46275453934`](https://github.com/haryirfantri/irvantri/actions/runs/46275453934): `27/27` Vitest unit tests, `5/5` Playwright Chromium E2E specs, `0` `axe-core` WCAG 2.2 AA violations across Light and Dark themes, and `pypdf` PDF verification) and Owner approval to execute Phase 4 parity verification and legacy template retirement.

## 2. Method

* **Side-by-side output parity verification (Chromium + `pypdf` + `tools/library_checks.py`):** Exported real PDFs and real Filled Copies from the frozen legacy templates (`TPL-E01-03`, `TPL-E01-06`, `TPL-E04-02` at commit `100ba95`) and compared them directly against **Standards Pageworks (`v1.0`)** (`haryirfantri/irvantri` `main` `72a68d9`) across all three modes, including importing the real legacy Filled Copies into Standards Pageworks.
* **Automated library checks:** `make check` (`python3 -m unittest discover -s tools/tests -v`, `node tools/tests/test_pdf_finish.mjs`, `build_tokens_css.py --check`, `build_readme.py --check`, `sync_pub01.py --check`, and `python3 tools/library_checks.py --report-dir check-report` with `pypdf 7.2.0`).

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 23 standard headers compared; 84 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.0.11) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 29 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 4 publications checked (73 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 24 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 23 standard review dates (0 due within 30d) and 28 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 43 files scanned, 835 hex values against 46 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 201 tokens (96 colour, 2 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 78 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 73 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 123 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | `TPL-E04-01` (print `PDF/X-4`, `FOGRA39`) and `TPL-E04-03` (digital A4 `sRGB`) verified with `pypdf`; `0` failing findings |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | `tools/press_export.py` verified against press fixtures (`PDF/X-4`, `3 mm` bleed, `FOGRA39`, fixed `B02` `CMYK`, H1–H3 bookmarks); `0` failing findings |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 active `03_Templates/*.html` templates remaining after retirement (`Standards Pageworks` verified below) |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Side-by-Side Output Parity & Section 6 Verification (`REC-A03-001` Condition 4)

| Authoring Mode & Baseline | Check IDs | Status | Measured Side-by-Side Evidence (Legacy Template vs. Standards Pageworks `v1.0` `72a68d9`) |
| :--- | :--- | :--- | :--- |
| **Formal Cover** (`TPL-E01-03` vs. Cover Mode) | `E01-C1`, `E01-C4`, `E01-C5` | Pass | Digital A4 MediaBox `209.89 × 297.01 mm` (`594.96 × 841.92 pt`) vs. `209.89 × 297.01 mm` (`0.00 mm` delta, within `E01 §5.4.5` `±0.5 mm`); `4 mm` left-spine bar `15.11 px` vs. `15.11 px` (`0.00 px` delta); `5` embedded Noto fonts on both; `A03` Endorsement Line & copyright present; `library_checks.pdf_checks` `0` preflight failures on both; Press Preview renders `3 mm` bleed + `8` crop marks; real `TPL-E01-03` Filled Copy (`80,977 B`, `"Parity Gate Reference Cover"` / `"PAR-001"`) imported losslessly. |
| **Formal Document** (`TPL-E01-06` vs. Document Mode) | `E01-C2`, `E01-C4`, `E01-C5`, `E05-C1`–`E05-C9` | Pass | Digital A4 MediaBox `209.89 × 297.01 mm` vs. `209.89 × 297.01 mm` (`0.00 mm` delta); client-side **Finish Digital PDF** (`E05 §5.9.2`) injects `/Title` (`"Authoring Governance Guide"`), `/Author` (`"Hary Irfantri"`), `/Lang (en-US)`, `/ViewerPreferences /DisplayDocTitle true`, and `/Outlines` (`4` sample entries; `9` on legacy reference); `7` embedded Noto fonts; `library_checks.pdf_checks` `0` preflight failures on both; Export Blocks + **Go to** + ARIA Live Region verified; real `TPL-E01-06` Filled Copy (`8,454,207 B`, `"Document Master Element Reference"` / `"REF-001"` / `6,623` body chars) imported losslessly with `0` script execution. |
| **16:9 Presentation** (`TPL-E04-02` vs. Presentation Mode) | `E04-C2`, `E04-C4` | Pass | 16:9 PDF MediaBox `1440.0 × 810.0 pt` (`1.7778` ratio) vs. `1440.0 × 810.0 pt` (`1.7778` ratio, exact `16:9`); minimum slide typography `24 px` vs. `24 px` (`E04 §5.2.6`); Cover & Closing `AST-B01-03`/`04` lockup `340 px` (`≥ 260 px` `B01 §5.3.2`) with verbatim closing copyright (`E04 §5.2.2`); `6` embedded Noto fonts & `2,071` selectable chars; live `1920 × 1080` overflow blocking & Present Mode keyboard nav verified; real `TPL-E04-02` Filled Copy (`3,550,673 B`, `6` slides) imported `6/6` slides cleanly. |
| **Accessibility, Offline PWA & Brand Attribution** | `A03-C1`, `D01-C3`, `D04-C1`–`D04-C3` | Pass | `haryirfantri/irvantri` CI run [`46275453934`](https://github.com/haryirfantri/irvantri/actions/runs/46275453934) (`main` `72a68d9`): `axe-core` WCAG 2.2 AA `0` violations across Workspace Home and all `3` editors in both Light and Dark themes (with light paper stage strictly `rgb(255, 255, 255)` in Dark UI); Service Worker offline reload + IndexedDB persistence verified; mandatory `Irvantri Standards` primary header attribution (`A03 §5.1.5`) verified; `@haryirfantri/design-system@1.1.0` tokens consumed with zero raw hex values in `packages/standards-ui`. |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`46278136576`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46278136576) on commit `f23cadb` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
