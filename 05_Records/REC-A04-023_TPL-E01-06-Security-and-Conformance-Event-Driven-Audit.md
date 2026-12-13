# REC-A04-023 — TPL-E01-06 Security and Conformance Event-Driven Audit

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-023` |
| **Record Type** | Event-Driven Audit & Pre-Release Gate |
| **Date** | `2026-11-29` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A02 (v2.0.0)`, `A04 (v1.2.1)`, `B01 (v2.1.1)`, `B02 (v2.1.0)`, `B03 (v2.0.0)`, `D01 (v1.1.0)`, `D03 (v2.0.1)`, `D04 (v1.3.0)`, `E01 (v2.6.2)`, `E02 (v1.1.1)`, `E03 (v1.1.1)`, `E05 (v2.1.0)`, `Library-Index.md (v2.0.7)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Event-Driven Audit and Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) triggered by an independent three-model consolidated inspection and conformance audit (Gemini, Claude, ChatGPT) of `TPL-E01-06` and its export pipeline at commit `907d45d` (`register-v2.0.6`), released together with `Library-Index.md (v2.0.7)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `TPL-E01-06` (`03_Templates/TPL-E01-06_Formal-Document-Master.html`, built from `tools/document-master/*`) | Eliminated `CRIT-01`/`CRIT-02` XSS sinks (strict `data:` URI DOM API rendering + canonical SVG namespace allowlist rebuilder); enforced field `maxlength` on paste/snippets/load (`MAJ-01`); wired blur-triggered inline layout errors and running-header H1 overflow blocking (`MAJ-04`); styled banner version strings in `Noto Sans Mono` (`MAJ-05`); decoupled `#live-polite` live region (`MAJ-06`); enforced `PNG`/`JPEG`/`SVG` allowlist and resilient paste `fetch()` error handling (`MAJ-07`, `MAJ-09`); dynamically harvested all DOM IDs into `RESERVED_IDS` (`MAJ-08`); kept blockquote attribution with its final paragraph (`MAJ-10`); scoped `localStorage` autosave per browser tab (`MIN-01`); restricted two-sided recto fillers strictly to Heading 1 chapters/appendices (`MIN-02`); synced `master.src.html` header comments (`MIN-03`) | `E01 (v2.6)` (pin unchanged) |
| `tools/pdf_finish.py`, `tools/press_export.py`, `tools/library_checks.py`, `tools/fixtures/TPL-E01-06_press-layout.pdf` | Added `display_outline()` extracting `H1` (`22 pt`), `H2` (`15 pt`), `H3` (`12.5 pt`), and appendices into both CLI `pdf_finish.py` and `press_export.py` PDFs (`MAJ-02`, `MAJ-03`); enforced `press-export.no-bookmarks` gate in `library_checks.py`; regenerated press-layout fixture from rebuilt `TPL-E01-06` | Toolchain (`E01 (v2.6.2)`, `E03 (v1.1.1)`, `E05 (v2.1.0)`) |
| `PUB-04` (`04_Publications/PUB-04_Document-Master-Quick-Start.md`) | Refreshed Section 5.1 `Library-Index.md` source manifest citation from `v2.0.4` to `v2.0.7` (`MIN-04`) | `v1.1.1` (Errata) |
| `Library-Index.md` & `README.md` | Bumped `Library-Index.md` to `v2.0.7`, updated Section 5 `TPL-E01-06` note, Section 6 `PUB-04 (v1.1.1)` row, Section 7 `REC-A04-023` row, and rebuilt `README.md` | `v2.0.7` (Errata) |

**Trigger & Approver Policy Decisions.** Three independent audit reports surfaced 2 Critical security defects (`CRIT-01`–`02`), 11 Major defects (`MAJ-01`–`11`), 1 disputed lockup measurement (`VER-01`), 4 Minor defects (`MIN-01`–`04`), and 1 Governance observation (`GOV-01`). Prior to remediation, the Approver confirmed three policy decisions:
* **Decision A1 (`MIN-02`):** Restrict two-sided recto blank pages strictly to Heading 1 chapters and appendices (`E05 §5.8.7` verbatim; no `E05` revision).
* **Decision A2 (`MAJ-04`):** Raise a blocking Export Check in `TPL-E01-06` when a Heading 1 overflows the running-header `.secname` slot (`E01 §5.5.5`, `E05 §5.9.1`; no `E05` revision).
* **Decision A3 (`GOV-01` & `VER-01`):** Ship all `TPL-E01-06`, export-pipeline, and `PUB-04` remediations in one PR closed by `REC-A04-023`, leaving terminal `Closed` `REC-A04-022` untouched per `A04 §5.5.3` and deferring `GOV-01` codification of tool-only Export Blocks to a dedicated `E05 v2.2.0` release.

## 2. Method

* **Automated library & unit checks:** `python3 tools/library_checks.py --report-dir check-report`, `python3 -m unittest discover -s tools/tests -v` (including new `tools/tests/test_pdf_outline.py`), `node tools/tests/test_pdf_finish.mjs`, and `make build-check` (`build_tokens_css.py --check`, `build_document_master.py --check`, `build_readme.py --check`, `sync_pub01.py --check`).
* **Browser & E2E verification:** Live headless Google Chrome (`Playwright`) verification across all 17 remediated findings plus expanded `tools/e2e/verify_document_master.mjs` (`10/10` end-to-end checks run in GitHub Actions CI).
* **Vector geometry verification (`VER-01`):** Exact SVG path parsing (`M/L/H/V/Q/C/Z` Bézier bounding boxes) of Path 4 (`#5F6C7E`) in `Standards Design/02_Assets/AST-B01-03_Parent-Lockup.svg` (`viewBox="0 0 664 160"`) cross-checked against live Chromium bounding-box rendering at `72 mm` (running header) and `80 mm` (cover).

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 23 standard headers compared; 82 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.0.7) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 31 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 4 publications checked (72 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 24 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 23 standard review dates (0 due within 30d) and 23 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 45 files scanned, 1015 hex values against 46 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 201 tokens (96 colour, 2 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 182 --is-* references resolved across 4 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 73 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 134 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | Verified in GitHub Actions `library-checks` run `46217569269` (`PASS`, 15/15 checks, 0 failing, 0 known) and `e2e` run `46217569246` (`Preflight browser-finished digital PDF`) |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4`, `E05 §5.9.2` | Pass | Verified in GitHub Actions `library-checks` run `46217569269` (`TPL-E01-03` + `TPL-E01-06` `PDF/X-4` press exports + non-zero `H1`–`H3` bookmarks + `tools/tests/test_pdf_outline.py` pass) |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 2 HTML templates measured; 1 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `TPL-E01-06` (`CRIT-01`) | `E01-C5` / Security | Pass | Replaced raw `innerHTML` image rendering with `RASTER_DATA_URI_RE` (`^data:image/(png\|jpeg);base64,...`) + safe DOM API (`createElement('img')`, `.textContent`). Live Chromium payload `![Alt](data:image/png;base64," onerror="window.__xss1=1)` executed zero JS (`__xss1 === undefined`), injected zero `<img>`, and raised blocking Export Check. |
| `TPL-E01-06` (`CRIT-02`) | `E01-C5` / Security | Pass | Replaced case-sensitive `querySelectorAll` SVG denylist with canonical `http://www.w3.org/2000/svg` namespace allowlist tree-rebuilder (`SVG_ALLOWED_TAGS`, `SVG_ALLOWED_ATTRS`, `SVG_URL_ATTRS`). Live Chromium SVG carrying `<sCrIpT>`, `<FOREIGNOBJECT><iframe srcdoc=...></FOREIGNOBJECT>`, `<SET>`, and `<a xlink:href="javascript:...">` executed zero JS (`__xss2 === undefined`), stripped all active nodes/handlers, and raised blocking Export Check naming rejected items. |
| `TPL-E01-06` (`MAJ-01`) | `E01 §5.5.4` | Pass | `fieldErrors()` enforces declared `el.maxLength` across restored Filled Copies, autosaves, and programmatic edits without silently truncating stored data; `insertWithinLimit()` enforces `#f-body` `400,000`-character limit on paste and toolbar snippets. Live Chromium verified 120-char title and 400,027-char body both preserved and blocked export, while toolbar snippet insertion capped cleanly at `400,000` chars. |
| `tools/press_export.py` & `tools/pdf_finish.py` (`MAJ-02`, `MAJ-03`) | `E05 §5.9.2` / `E03-C3` | Pass | Added `display_outline()` extracting `H1` (`22 pt`), `H2` (`15 pt`), `H3` (`12.5 pt`), and appendices from Chromium PDFs into both `pdf_finish.py` and `press_export.py`; enforced non-zero bookmarks in `library_checks.py` (`press-export.no-bookmarks`) and unit-tested in `tools/tests/test_pdf_outline.py` (including `1.1.1 Lists and checklists`, `Appendix A`, and `Revision History`). Verified in GitHub Actions CI. |
| `TPL-E01-06` (`MAJ-04`) | `D03 §5.2.3`, `E01 §5.5.5`, `E05 §5.9.1` | Pass | Tagged `measureIssues()` layout checks (`layout: true`), merged them into `showFieldErrors()`, flushed pending render on field `blur`, and added running-header `.secname` overflow check (`scrollWidth > clientWidth + 1` → Export Block per Policy Decision A2). Live Chromium verified inline `#e-title` displays `"Document title runs onto more than 2 lines"` immediately on blur and a 95-char Heading 1 triggers the running-header Export Block. |
| `TPL-E01-06` (`MAJ-05`) | `B03 §5.2.2`, `E02 §5.1.1` | Pass | Wrapped `bannerText()` version strings in `<code class="bver">` (`font-family: var(--is-font-family-mono)`). Live Chromium confirmed computed `fontFamily` on `.cover .banner .bver` and `.run-banner .bver` resolves to `"Noto Sans Mono Local"`. |
| `TPL-E01-06` (`MAJ-06`) | `D04 §5.4.5` (clause number of an earlier D04 edition; the Live Regions requirement is `D04 §5.3.2` in `D04 v2.0.0`) | Pass | Removed `role="status" aria-live="polite"` from `#issues` and `#status-line`; routed summary announcements to dedicated `#live-polite` only when `(count, summary)` changes after initial render. Live Chromium verified unchanged re-renders do not mutate `#live-polite`. |
| `TPL-E01-06` (`MAJ-07`, `MAJ-09`) | `E05 §5.6.3`, `§5.1.4` | Pass | Enforced `ALLOWED_IMAGE_MIMES` (`image/png`, `image/jpeg`, `image/svg+xml`) at `addImageFile()`, `onPaste()`, and `buildDocument()`; wrapped per-image `fetch()` in `onPaste()` inside `try/catch`. Live Chromium verified pasted GIF is rejected with Export Block and a broken pasted `<img src="data:image/png;base64,!!!invalid!!!">` preserves surrounding pasted text cleanly. |
| `TPL-E01-06` (`MAJ-08`) | `D04-C3`, `E01-C5` | Pass | Boot-time dynamic harvest of all `[id]` elements into `RESERVED_IDS` automatically blocks `{#ui-theme}`, `{#h-ui-theme}`, `{#live-polite}`, and all authoring-shell IDs. Live Chromium verified `{#ui-theme}` and `{#h-ui-theme}` raise Export Blocks with `0` duplicate DOM IDs. |
| `TPL-E01-06` (`MAJ-10`) | `E05 §5.5.2` | Pass | Added `.doc blockquote p { orphans: 2; widows: 2; }`, `p:has(+ .attrib) { break-after: avoid; }`, and `.attrib { break-before: avoid; }`. Live Chromium sample render placed both blockquote paragraph and `— Irvantri Standards Design System, A01` together on Page 8 (`keptTogether: true`). |
| `REC-A04-022` / `REC-A04-023` (`MAJ-11`) | `A04 §5.1.5`–`§5.1.7`, `§5.5.3` | Pass | Terminal `Closed` `REC-A04-022` preserved unmodified (`A04 §5.5.3`); full remediation, `VER-01` proof, and exact post-CI run URL and head commit SHA are recorded in `REC-A04-023` via `--cite-ci`. |
| `AST-B01-03` (`VER-01`) | `B01 §5.3.2`, `B03 §5.2.5` | Pass (Not a Defect) | Exact SVG path Bézier parse of Path 4 (`#5F6C7E`, `viewBox="0 0 664 160"`) + live Chromium rendering (`.run-hdr-left svg` = `72.000 mm`, `.cover .chead svg` = `79.999 mm`) measured uppercase Endorsement Line cap height (`A`: `h = 23.661`, `I`: `23.562`, `G`: `24.250`) at **`6.46 pt` @ `64 mm`**, **`7.24`–`7.45 pt` (`A = 7.27 pt`) @ `72 mm`**, and **`8.08 pt` @ `80 mm`** — all strictly `≥ 6.0 pt`. Lowercase x-height (`m/r/n/u`, `h = 18.018`) measures `5.54 pt` @ `72 mm` and `6.15 pt` @ `80 mm`, resolving the audit discrepancy (`5.5 pt` measured x-height rather than uppercase cap height). |
| `TPL-E01-06` (`MIN-01`) | `E01 §5.5.6` | Pass | Per-tab `sessionStorage['tpl-e01-06-tab-id']` scopes `localStorage` autosave key (`tpl-e01-06-autosave:<tabId>`). Live Chromium verified two parallel tabs hold distinct storage keys and saving in Tab B preserves Tab A's autosave. |
| `TPL-E01-06` (`MIN-02`) | `E05 §5.8.7` | Pass | Removed `data-start="1"` from `.lead`, `.dist`, `.toc`, `.lot`, `.lof` so recto fillers apply solely to Heading 1 chapters and appendices (Decision A1). Live Chromium two-sided sample dropped from `28` to `24` pages (`6` recto fillers; all Heading 1 chapters/appendices on odd pages `7, 11, 17, 19, 21, 23`; back page on `24`; `0` issues). |
| `tools/document-master/master.src.html` & `PUB-04` (`MIN-03`, `MIN-04`) | `A01 §5.7.5`, `A02 §5.7.2` | Pass | Aligned `master.src.html` header comments (`AST-B01-01/02/03 (B01 v2.0)`, `C03 (v1.0.1)`, `AST-D01-01/02 (D01 v1.1)`); updated `PUB-04` to `v1.1.1` citing `Library-Index.md (v2.0.7)` and verified `pub-manifest` passes. |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

| ID | Audit Ref | Severity | Governing Standard | Status | Resolution / Disposition |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `F-01` | `CRIT-01` | Critical | `E01 §5.5`, Security | `Closed` | Strict `RASTER_DATA_URI_RE` allowlist + DOM API image rendering in `tools/document-master/app.js` + rebuilt `TPL-E01-06`; verified zero XSS in Chromium & E2E. |
| `F-02` | `CRIT-02` | Critical | `E01 §5.5`, Security | `Closed` | Canonical SVG namespace allowlist tree-rebuilder in `tools/document-master/app.js` + Export Block on rejected elements/attributes; verified zero XSS in Chromium & E2E. |
| `F-03` | `MAJ-01` | Major | `E01 §5.5.4` | `Closed` | Enforced `el.maxLength` in `fieldErrors()` (preserving over-length loaded/pasted content while blocking export) and `insertWithinLimit()` on paste/snippets; verified in Chromium & E2E. |
| `F-04` | `MAJ-02` | Major | `E05 §5.9.2`, `E03-C3` | `Closed` | Wired `pdf_finish.build_outline()` into `tools/press_export.py` and added `press-export.no-bookmarks` gate in `tools/library_checks.py`; verified via `test_pdf_outline.py` & CI. |
| `F-05` | `MAJ-03` | Major | `E05 §5.9.2` | `Closed` | Added `display_outline()` in `tools/pdf_finish.py` extracting `H1`–`H3` + appendices (with `contents_outline` fallback); verified via `test_pdf_outline.py` & CI. |
| `F-06` | `MAJ-04` | Major | `D03 §5.2.3`, `E01 §5.5.5`, `E05 §5.9.1` | `Closed` | Merged layout `measureIssues()` into inline `e-*` field errors on blur and added running-header `.secname` overflow Export Block (Decision A2); verified in Chromium & E2E. |
| `F-07` | `MAJ-05` | Major | `B03 §5.2.2`, `E02 §5.1.1` | `Closed` | Wrapped banner versions in `<code class="bver">` styled with `var(--is-font-family-mono)`; verified in Chromium & E2E. |
| `F-08` | `MAJ-06` | Major | `D04 §5.4.5` | `Closed` | Decoupled `#live-polite` status announcer from `#issues` list and deduplicated unchanged re-renders; verified in Chromium & E2E. |
| `F-09` | `MAJ-07` | Major | `E05 §5.6.3` | `Closed` | Enforced `image/png`, `image/jpeg`, `image/svg+xml` allowlist across upload, paste, and render (blocking GIF/WebP); verified in Chromium & E2E. |
| `F-10` | `MAJ-08` | Major | `D04-C3`, `E01-C5` | `Closed` | Dynamically harvested all DOM `[id]` values at boot into `RESERVED_IDS` (blocking `{#ui-theme}`, `{#h-ui-theme}`, etc.); verified in Chromium & E2E. |
| `F-11` | `MAJ-09` | Major | `E05 §5.1.4` | `Closed` | Wrapped per-image paste `fetch()` calls in `try/catch` so invalid image payloads never discard valid pasted text; verified in Chromium & E2E. |
| `F-12` | `MAJ-10` | Major | `E05 §5.5.2` | `Closed` | Added blockquote `orphans`/`widows` and `break-after`/`break-before: avoid` rules binding attribution to final paragraph; verified in Chromium & E2E. |
| `F-13` | `MAJ-11` | Major | `A04 §5.1.5`–`§5.1.7`, `§5.5.3` | `Closed` | Preserved terminal `Closed` `REC-A04-022` untouched (`A04 §5.5.3`) and closed full audit & exact post-CI commit SHA citation in `REC-A04-023`. |
| `F-14` | `MIN-01` | Minor | `E01 §5.5.6` | `Closed` | Scoped `localStorage` autosave keys per browser tab via `sessionStorage` tab ID; verified in Chromium & E2E. |
| `F-15` | `MIN-02` | Minor | `E05 §5.8.7` | `Closed` | Restricted two-sided recto fillers strictly to Heading 1 chapters and appendices (Decision A1); verified in Chromium & E2E. |
| `F-16` | `MIN-03` | Minor | `A02 §5.7.2` | `Closed` | Updated `tools/document-master/master.src.html` header comments to active pinned versions (`B01 v2.0`, `C03 v1.0.1`, `D01 v1.1`). |
| `F-17` | `MIN-04` | Minor | `A01 §5.7.5` | `Closed` | Released `PUB-04 (v1.1.1)` citing `Library-Index.md (v2.0.7)` and verified `pub-manifest` passes. |
| `V-01` | `VER-01` | Disputed | `B01 §5.3.2`, `B03 §5.2.5` | `Closed` (Not a Defect) | Verified `AST-B01-03` uppercase Endorsement Line cap height is `7.24`–`7.45 pt` (`A = 7.27 pt`) at `72 mm` (`≥ 6.0 pt`); earlier `5.5 pt` reading measured lowercase x-height (`5.54 pt`). |
| `U-01` | `GOV-01` | Observation | `E05` | `Deferred` (`E05 v2.2.0`) | Codification of tool-only Export Blocks (unrecognized fenced blocks, image MIME/security blocks, running-header overflow, reserved UI IDs) deferred to a dedicated `E05 v2.2.0` release per Approver Policy Decision A3. |

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass` (all 17 verified findings `F-01`–`F-17` closed; `V-01` verified conforming; `U-01` deferred to `E05 v2.2.0` by Approver decision).
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`46217569269`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46217569269) and `e2e` run [`46217569246`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46217569246) on commit `218a53c` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
