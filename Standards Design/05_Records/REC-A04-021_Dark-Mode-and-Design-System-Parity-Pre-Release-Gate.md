# REC-A04-021 — Dark Mode and Design System Parity Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-021` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-11-28` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A02 (v2.0.0)`, `A04 (v1.2.1)`, `B02 (v2.1.0)`, `D01 (v1.1.0)`, `D03 (v2.0.1)`, `D04 (v1.3.0)`, `E01 (v2.6.2)`, `Library-Index.md (v2.0.5)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.0.5)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `B02` | Added Section `5.7` (`§5.7.1`–`§5.7.4`) calibrated digital dark-surface neutral, interactive, and 5-state semantic palettes (22 dark `HEX` entries) and pairing rules; updated `§5.4.3` and added Check `B02-C6`. | `v2.1.0` |
| `D01` | Extended `§5.2.1`, `§5.2.3`, and `D01-C2` for the approved dark theme (`themes.dark`, `[data-theme="dark"]`, `@media (prefers-color-scheme: dark)`) and re-pinned `AST-D01-01`/`AST-D01-02` to `D01 (v1.1)`. | `v1.1.0` |
| `D04` | Extended `§5.2.4` Focus Indicator guidance to dark surfaces and **Deep Navy** using **Brand Blue Dark** (`#66B2FF`). | `v1.3.0` |
| `AST-D01-01` & `AST-D01-02` | Added `primitive.color.dark.*`, `primitive.space.9` / `semantic.space.9` (`36px`), `primitive.shadow.dark-*`, and `themes.dark`; regenerated `AST-D01-02` (`95` unique `--is-*` custom properties plus light/dark theme blocks) via `tools/build_tokens_css.py`. | `D01 (v1.1)` |
| `AST-D03-02` | Added accessible `#theme-toggle` button (`aria-pressed`) switching `[data-theme="dark"]` / `[data-theme="light"]` across every `AST-D03-01` component without raw hex overrides. | `D03 (v2.0)` |
| `TPL-E01-03` | Closed token gaps by promoting `--is-space-9` (`36px`) into `AST-D01-01`/`AST-D01-02` and renaming template-private `--is-cover-status-*` variables to `--cover-status-*`; added Chromium E2E test (`tools/e2e/verify_cover_template.mjs`). | `E01 (v2.4)` |
| `PUB-01`, `PUB-02`, `PUB-03` | Resynced `PUB-01` embedded JSON/CSS tokens via `tools/sync_pub01.py`, documented approved dark theme and `space.9` in `PUB-03`, and refreshed source manifests to `Library-Index.md (v2.0.5)`. | `PUB-01 (v2.2.0)`, `PUB-02 (v2.1.3)`, `PUB-03 (v1.4.0)` |
| Tooling & Workflows | Extended `tools/build_tokens_css.py`, `tools/build_tokens_exports.py` (`darkTokens`, `themes`, `--scope`/`--registry`), `tools/library_checks.py` (`B02 §5.7` palette/token/contrast verification), `tools/contrast-pairs.json` (+31 dark pairings), `tools/e2e/verify_component_gallery.mjs` (light & dark `axe-core` WCAG 2.2 AA), `.github/workflows/browser-e2e.yml`, and `.github/workflows/publish-package.yml`. | Repo automation |

**Trigger.** Owner roadmap execution (Item 2 — Design System Evolution: dark mode, `TPL-E01-03` token parity & E2E coverage, and `@irvantri/design-system` packaging readiness).

## 2. Method

* **Automated checks:** `python3 tools/library_checks.py --report-dir check-report`, `make test` (36 Python unit tests + 5 Node `test_pdf_finish.mjs` suites), and `make build-check` (`build_tokens_css.py --check`, `build_document_master.py --check`, `build_readme.py --check`, `sync_pub01.py --check`).
* **Browser E2E & PDF preflight (CI):** GitHub Actions `library-checks` (with `pypdf` for `pdf-preflight` and `press-export`) and `browser-e2e` (Chromium + `axe-core` WCAG 2.2 AA on `AST-D03-02` light & dark themes, `TPL-E01-03` offline cover verification, and `TPL-E01-06` export + `pypdf` verification).

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 23 standard headers compared; 80 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.0.5) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 31 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 4 publications checked (72 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 24 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 23 standard review dates (0 due within 30d) and 21 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 45 files scanned, 923 hex values against 46 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 201 tokens (96 colour, 2 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 169 --is-* references resolved across 4 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 73 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 132 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | Verified in CI `library-checks` run `46183334340` (15/15 checks passed, 0 failing) |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | Verified in CI `library-checks` run `46183334340` (15/15 checks passed, 0 failing) |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 2 HTML templates measured; 1 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `B02 (v2.1.0)` | `B02-C5`, `B02-C6` | Pass | All 31 new dark-mode contrast pairs verified against WCAG 2.2 AA (`4.5:1` text, `3:1` non-text), including `#66B2FF` on `#111C2E` (`7.63:1`) and `#092B55` (`6.30:1`), `#FF4D6D` on `#111C2E` (`5.32:1`) and `#092B55` (`4.39:1`), and all 5 dark semantic badges (`7.13:1`–`11.07:1`). |
| `D01 (v1.1.0)`, `AST-D01-01`, `AST-D01-02` | `D01-C2`, `D01-C3` | Pass | `build_tokens_css.py --check` reports `drift-free: True (95 custom properties)` with `:root`, `[data-theme="dark"]`, and `@media (prefers-color-scheme: dark)` blocks; `build_tokens_exports.py` emits `darkTokens`, `themes`, and custom `--scope`/`--registry` verified by `test_design_system_tools.py`. |
| `D04 (v1.3.0)`, `AST-D03-02` | `D04-C1`, `D04-C2` | Pass | `AST-D03-01` remains zero-hex; `AST-D03-02` switches light/dark themes cleanly via `[data-theme="dark"]` with `#66B2FF` focus rings; verified by Chromium + `axe-core` WCAG 2.2 AA (0 violations in both light and dark themes) in CI `browser-e2e` run [`46183334350`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46183334350). |
| `TPL-E01-03` | `D01-C3`, `E01-C5` | Pass | `--is-space-9` (`36px`) promoted to `AST-D01-01`/`AST-D01-02`; 23 private `--is-cover-status-*` occurrences renamed to `--cover-status-*`; `token-css` resolved all 169 `--is-*` references across 4 files; Chromium E2E (`verify_cover_template.mjs`) passed offline render, preflight, digital A4 & press-bleed export checks in CI `browser-e2e` run [`46183334350`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46183334350). |
| `PUB-01`–`PUB-03` | `A01-C10` | Pass | `sync_pub01.py --check` passed; `pub-manifest` verified all 72 source standard references across 4 publications. |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`46183334340`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46183334340) (15 checks, 0 failing) and `browser-e2e` run [`46183334350`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46183334350) (`AST-D03-02` light + dark WCAG 2.2 AA, `TPL-E01-03` cover E2E, `TPL-E01-06` + `pypdf` preflight) on commit `d5f5efd` both completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
