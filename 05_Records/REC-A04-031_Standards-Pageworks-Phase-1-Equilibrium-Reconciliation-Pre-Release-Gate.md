# REC-A04-031 — Standards Pageworks Phase 1 Equilibrium Reconciliation Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-031` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-03` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A03 (v1.3.0)`, `B02 (v2.2.0)`, `B03 (v3.0.0)`, `B04 (v1.3.0)`, `D01 (v1.3.0)`, `D03 (v2.2.0)`, `D04 (v2.0.0)`, `Library-Index.md (v2.1.0)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.1.0)` in PR `#44` (`1427d43`):

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `A03` | Added Clause `5.1.6` Digital Software & Application UI Exception permitting Symbol + Product Name in compact app chrome. | `v1.2.0` → `v1.3.0` (`Minor`) |
| `B02` | Added Section `5.8` Irvantri Brand-Surface Theme Palette and Clause `5.7.4` calibrated workspace palette tokens; updated focus ring reference to `2 px`. | `v2.1.0` → `v2.2.0` (`Minor`) |
| `B03` | Replaced digital UI typography scale in Clauses `5.2.2` and `5.2.6` with the compact workspace chrome scale while preserving `E01`/`E04` document and slide scales. | `v2.0.0` → `v3.0.0` (`Major`) |
| `B04` | Added 3-tier Desktop Compact Density height scale (`30`/`36`/`44 px`) in Clause `5.1.4` and 3-tier neutral elevation scale (Card/Popover/Dialog) in Clause `5.2.3`. | `v1.2.0` → `v1.3.0` (`Minor`) |
| `D01` | Extended Clause `5.2.3` for approved optional `[data-theme="irvantri"]` theme and synced `AST-D01-01`/`02` with 3-tier elevation, mandatory `2 px` focus ring, compact heights, and `B03 v3.0` UI scale. | `v1.2.0` → `v1.3.0` (`Minor`) |
| `D03` | Extended Clause `5.1.2` for Desktop Compact Density height tiers and added Section `5.7` Subtle Custom Scrollbars (`AST-D03-01`). | `v2.1.0` → `v2.2.0` (`Minor`) |
| `D04` | Replaced `3 px`/`3 px` focus ring recommendation in Clause `5.2.4` with mandatory `2 px` solid outline and `1 px`–`2 px` offset. | `v1.3.0` → `v2.0.0` (`Major`) |
| `AST-D01-01` / `AST-D01-02` | Added `[data-theme="irvantri"]` semantic & component overrides, 3-tier elevation shadows, compact heights (`30`/`36`/`44 px`), `2 px` focus ring token, and `B03 v3.0` UI scale (`253` tokens across 3 themes). | `D01 (v1.2)` → `D01 (v1.3)` |
| `AST-D03-01` | Added subtle custom scrollbar styles (`D03 §5.7`) using semantic tokens only (hex-free). | `D03 (v2.1)` → `D03 (v2.2)` |
| `PUB-01` / `PUB-02` / `PUB-03` | Synced embedded tokens (`PUB-01`) and governing standard manifests (`PUB-01`–`PUB-03`) to `Library-Index.md (v2.1.0)`. | `v2.2.5`, `v2.2.2`, `v1.5.0` |
| `Library-Index.md` & `tools/` | Updated register versions, Section 5 pins, `REC-A04-031` registration, `tools/build_tokens_css.py`, `tools/contrast-pairs.json` (96 required pairings), `tools/e2e/verify_component_gallery.mjs`, and unit tests. | `v2.0.13` → `v2.1.0` (`Minor`) |

**Trigger.** Upstream-first equilibrium reconciliation between **Standards Design** and **Standards Pageworks** (`haryirfantri/standards-pageworks`) approved by the Owner on `2026-12-03` so Pageworks' workspace density, Irvantri brand-surface theme, elevation tiers, compact chrome lockup, and mandatory `2 px` focus indicator are governed authoritatively in **Standards Design** before downstream token vendoring (`src/styles/irvantri-tokens.css`).

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** `node tools/e2e/verify_component_gallery.mjs` (Playwright Chromium + `axe-core` WCAG 2.2 AA verifying the mandatory `2 px` focus ring and zero contrast violations); `python3 tools/build_tokens_css.py --check` and `python3 tools/sync_pub01.py --check`; WCAG 2.2 AA contrast verification across all 96 required pairings in `tools/contrast-pairs.json` covering Light, Dark, and Irvantri themes.

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 23 standard headers compared; 86 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.1.0) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 29 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 4 publications checked (73 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 24 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 23 standard review dates (0 due within 30d) and 30 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 43 files scanned, 967 hex values against 67 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 253 tokens (124 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 96 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 125 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Compact chrome lockup (`A03 §5.1.6`) | `A03-C1` | Pass | Exception strictly scoped to compact digital application toolbars; formal documents (`E01`) and presentations (`E04`) continue to require the Parent-Endorsed Lockup (`AST-B01-03`). |
| Irvantri Brand-Surface Theme (`B02 §5.8`, `D01 §5.2.3`) | `B02-C1`, `B02-C5`, `D01-C2` | Pass | All 96 required contrast pairings across Light, Dark, and Irvantri themes pass WCAG 2.2 AA (`≥ 4.5:1` text, `≥ 3:1` non-text); `[data-theme="irvantri"]` emitted cleanly in `AST-D01-02`. |
| UI Typography & Compact Density (`B03 v3.0`, `B04 §5.1.4`, `D03 §5.1.2`) | `B03-C1`, `B04-C3`, `D03-C1` | Pass | Compact UI scale (`11`/`12`/`13`/`14`/`16`/`22 px`) and `30`/`36`/`44 px` height tiers codified in `AST-D01-01`/`02`; `E01`/`E04` print & slide scales preserved untouched. |
| Mandatory `2 px` Focus Ring (`D04 §5.2.4`) | `D04-C1`, `D04-C3` | Pass | `verify_component_gallery.mjs` updated and passed in Chromium E2E asserting `2px` solid outline with `1px`–`2px` offset (`--is-focus-ring-width: 2px`). |
| Elevation & Scrollbars (`B04 §5.2.3`, `D03 §5.7`) | `B04-C4`, `D03-C1` | Pass | 3-tier shadows (`--is-shadow-card`, `--is-shadow-popover`, `--is-shadow-dialog`) generated in `AST-D01-02`; `AST-D03-01` scrollbar rules remain hex-free. |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`. The `Browser E2E verification` run [`47025537397`](https://github.com/haryirfantri/irvantri-standards/actions/runs/47025537397) on commit `1427d43` also completed with `success`.
* **Automated Check:** `python3 tools/library_checks.py` measured commit `1427d43` with verdict `PASS` (0 failing, 0 known). The continuous integration (`CI`) `Library checks` run [`47025537416`](https://github.com/haryirfantri/irvantri-standards/actions/runs/47025537416) on commit `1427d43` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging release pull request `#44` (`1427d43`) records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
