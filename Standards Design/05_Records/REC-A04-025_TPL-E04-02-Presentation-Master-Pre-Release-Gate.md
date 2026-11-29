# REC-A04-025 — TPL-E04-02 Presentation Master Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-025` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-11-29` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A02 (v2.0.0)`, `A03 (v1.1.1)`, `A04 (v1.2.1)`, `B01 (v2.1.1)`, `B02 (v2.1.0)`, `B03 (v2.0.0)`, `B04 (v1.2.0)`, `C02 (v1.2.0)`, `D01 (v1.1.0)`, `D04 (v1.3.0)`, `E01 (v2.6.2)`, `E02 (v1.1.1)`, `E04 (v2.3.2)`, `Library-Index.md (v2.0.9)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.0.9)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `TPL-E04-02` | Built single-file offline `16:9` (`1920 px × 1080 px`) Presentation Deck Master (`03_Templates/TPL-E04-02_Presentation-Master.html`, 3.55 MB) from `tools/presentation-master/` via `tools/build_presentation_master.py`; promoted from `Planned` to `Approved` and pinned to `E04 (v2.3)`. | `E04 (v2.3)` |
| `E04` | Updated Section 7 to promote `TPL-E04-02` to `Approved` pinned to `E04 (v2.3)` (`A01 §5.5.7`). | `v2.3.2` |
| `PUB-01`, `PUB-02`, `PUB-03` | Refreshed publication manifests to cite `E04 (v2.3.2)`, `TPL-E04-02` (`E04 (v2.3)`), and `Library-Index.md (v2.0.9)`. | `PUB-01 (v2.2.2)`, `PUB-02 (v2.1.5)`, `PUB-03 (v1.4.2)` |
| Tooling & CI | Added `tools/build_presentation_master.py` (`--check` wired into `Makefile` and `library_checks.py`), `tools/e2e/verify_presentation_master.mjs` (Playwright Chromium E2E + `axe-core` WCAG 2.2 AA + 16:9 PDF `pypdf` check in `.github/workflows/browser-e2e.yml`), and updated `AGENTS.md`. | Repo automation |

**Trigger.** Owner roadmap execution (Item 1 — completing the final `Planned` artifact in `Library-Index.md` so 100% of active standards, assets, templates, and publications are `Approved`).

## 2. Method

* **Automated checks:** `python3 tools/library_checks.py --report-dir check-report`, `make test`, and `make build-check` (`build_tokens_css.py --check`, `build_document_master.py --check`, `build_presentation_master.py --check`, `build_readme.py --check`, `sync_pub01.py --check`).
* **Browser E2E & 16:9 PDF verification (CI):** GitHub Actions `library-checks` (with `pypdf`) and `browser-e2e` running `tools/e2e/verify_presentation_master.mjs` (offline load, `1920 × 1080` canvas, `≥ 24 px` slide text across all slides, Cover/Closing attribution, Slide CRUD, dark theme toggle, `E04 §5.2.5` Draft banner, `E01 §5.5.5` live overflow blocking, `E01 §5.5.6` Filled Copy save & reload round-trip, Present Mode keyboard nav, `axe-core` WCAG 2.2 AA in light & dark themes, and `pypdf` 16:9 PDF check).

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 23 standard headers compared; 84 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.0.9) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 32 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 4 publications checked (72 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 24 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 23 standard review dates (0 due within 30d) and 25 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 46 files scanned, 1174 hex values against 46 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 201 tokens (96 colour, 2 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 246 --is-* references resolved across 5 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 73 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 138 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | Verified in CI `library-checks` run `46249330257` (15/15 checks passed, 0 failing) |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | Verified in CI `library-checks` run `46249330257` (15/15 checks passed, 0 failing) |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 3 HTML templates measured; 2 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `TPL-E04-02` | `E04-C2` | Pass | Exact `1920 px × 1080 px` (`16:9`) canvas on `4 px` grid; Parent-Endorsed Lockup (`AST-B01-03`/`04`, `340 px` ≥ `260 px` minimum) on Cover and Closing; `© [YYYY] Irvantri Standards Pte. Ltd. All rights reserved.` on Closing; `64 px` / `40 px` / `24 px` slide scale with runtime `≥ 24 px` floor verified in CI `browser-e2e` run [`46249330254`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46249330254) (`verify_presentation_master.mjs`); `C02`/`E02` non-approved cover banner and 7-slide `16:9` selectable-text `PDF` (`pypdf`) verified. |
| `TPL-E04-02` | `E04-C4`, `E01-C5` | Pass | Static `html-master` check verified zero literal colors (`§5.5.3`), declared character limits on all fields (`§5.5.4`), `Save filled copy` + `beforeunload` (`§5.5.6`), zero remote requests + 5 byte-identical embedded Noto fonts (`§5.5.8`), ARIA live region (`§5.5.9`), and exact match with `tools/presentation-master/` via `build_presentation_master.py --check`. Runtime overflow blocking (`§5.5.5`), Filled Copy reload (`§5.5.6`), Present Mode keyboard navigation, and `axe-core` WCAG 2.2 AA (0 violations in light & dark themes) verified in CI `browser-e2e` run [`46249330254`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46249330254). |
| `E04 (v2.3.2)`, `PUB-01`–`PUB-03` | `A01-C10`, `E04-C4` | Pass | `pin-sync` verified 32 active pins including `TPL-E04-02` (`E04 (v2.3)`); `pub-manifest` verified all 72 source standard references across 4 publications. |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`46249330257`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46249330257) (15 checks, 0 failing) and `browser-e2e` run [`46249330254`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46249330254) (`AST-D03-02`, `TPL-E01-03`, `TPL-E04-02` + `16:9` `pypdf` check, and `TPL-E01-06` + `pypdf` preflight) on commit `6144c20` both completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
