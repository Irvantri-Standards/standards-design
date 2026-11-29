# REC-A04-024 — E05 v2.2.0 Export Block Codification Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-024` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-11-29` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A02 (v2.0.0)`, `A04 (v1.2.1)`, `B02 (v2.1.0)`, `B05 (v1.2.0)`, `C04 (v1.0.2)`, `D04 (v1.3.0)`, `E01 (v2.6.2)`, `E02 (v1.1.1)`, `E03 (v1.1.1)`, `E05 (v2.2.0)`, `Library-Index.md (v2.0.8)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for `E05 (v2.2.0)` (`MINOR` revision) and its companion manifest updates, released together with `Library-Index.md (v2.0.8)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `E05` (`01_Standards/E_Documents-and-Print/E05_Document-Body-Elements.md`) | Codified tool-enforced `TPL-E01-06` Export Blocks and input-safety rules across Clauses `5.2.4`, `5.6.2`–`5.6.4`, `5.7.1`–`5.7.2`, `5.8.3`, `5.9.1`, and `5.9.3` (allowed link schemes, `PNG`/`JPEG`/`SVG` allowlist and valid `data:` URIs, active/external `SVG` rejection, `300 ppi` raster width capping, reserved `DOM` anchor IDs, `26`-appendix cap `A`–`Z`, running-header Heading 1 overflow block, and `v0.0.0`/`REC-A04-000` placeholder rejection), and aligned Section 6 criteria (`E05-C2`, `E05-C6`–`E05-C9`). Outgoing `E05_Document-Body-Elements_v2.1.0.md` snapshot archived to `99_Archive/` on Google Drive publish (`A01 §5.7.2`). | `v2.2.0` (`Minor`) |
| `PUB-01`, `PUB-02`, `PUB-03`, `PUB-04` | Errata manifest refreshes citing `E05 (v2.2.0)` and `Library-Index.md (v2.0.8)` (`A01 §5.7.5`). | `PUB-01 (v2.2.1)`, `PUB-02 (v2.1.4)`, `PUB-03 (v1.4.1)`, `PUB-04 (v1.1.2)` |
| `Library-Index.md` & `README.md` | Bumped `Library-Index.md` to `v2.0.8`, synced Section 4 `E05` (`v2.2.0`), Section 5 `TPL-E01-06` note (`E05 (v2.2)`), Section 6 `PUB-01`–`PUB-04`, Section 7 `REC-A04-024`, and rebuilt `README.md`. | `v2.0.8` (`Errata`) |

**Trigger.** Closes deferred Governance Observation `GOV-01` (`REC-A04-022 §4` owner follow-up and `REC-A04-023 U-01`), converting undocumented tool-only safeguards already enforced in `TPL-E01-06` into normative, auditable `E05` requirements per Approver Policy Decision A3 (`2026-11-29`).

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report`, `make test`, `make build-check`, and GitHub Actions CI (`library-checks` + Chromium `e2e`).
* **Clause-to-implementation trace:** Audited every newly codified clause in `E05 (v2.2.0)` directly against `tools/document-master/app.js` and existing `verify_document_master.mjs` runtime assertions.

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 23 standard headers compared; 83 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.0.8) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 31 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 4 publications checked (72 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 24 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 23 standard review dates (0 due within 30d) and 24 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 45 files scanned, 1015 hex values against 46 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 201 tokens (96 colour, 2 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 182 --is-* references resolved across 4 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 73 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 135 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | Verified in GitHub Actions `library-checks` run `46237773825` (`PASS`, 15/15 checks, 0 failing, 0 known) |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | Verified in GitHub Actions `library-checks` run `46237773825` (`TPL-E01-03` + `TPL-E01-06` `PDF/X-4` press exports + bookmarks + `test_pdf_outline.py` pass) |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 2 HTML templates measured; 1 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `E05 (v2.2.0)` & `TPL-E01-06` | `E05-C2` (`§5.2.4`) | Pass | Verified `app.js` link renderer enforces `https:`, `http:`, `mailto:`, and `#` schemes only, stripping disallowed schemes (such as `javascript:`) to plain label text. |
| `E05 (v2.2.0)` & `TPL-E01-06` | `E05-C6` (`§5.6.2`–`§5.6.4`) | Pass | Verified `app.js` enforces `image/png`, `image/jpeg`, and `image/svg+xml` allowlist (blocking GIF/WebP and invalid `data:` URIs), caps `300 ppi` rasters cleanly (`Math.min(maxMm, (rw / 300) * 25.4)`), blocks inline/oversized/multi-image figures, and strips active/external/off-palette SVG elements with blocking Export Checks (`REC-A04-023`). |
| `E05 (v2.2.0)` & `TPL-E01-06` | `E05-C7` (`§5.7.1`–`§5.7.2`) | Pass | Verified `app.js` raises Export Blocks for missing/unused/circular footnotes, missing cross-reference targets, and duplicate or dynamically harvested reserved DOM shell IDs (`RESERVED_IDS`). |
| `E05 (v2.2.0)` & `TPL-E01-06` | `E05-C8` (`§5.8.3`) | Pass | Verified `app.js` enforces the `Appendix A`–`Appendix Z` (`26`-appendix) limit and raises an Export Block for out-of-order lettering or a 27th appendix. |
| `E05 (v2.2.0)` & `TPL-E01-06` | `E05-C9` (`§5.9.1`, `§5.9.3`) | Pass | Verified `app.js` blocks on `.secname` overflow in the running header, rejects `v0.0.0` version/history entries and `REC-A04-000` waiver placeholders, and announces Export Blocks cleanly via ARIA Live Regions. |
| `PUB-01`–`PUB-04` | `A01-C10` (`§5.7.5`) | Pass | All 4 compiled publications updated to cite `E05 (v2.2.0)` and `Library-Index.md (v2.0.8)`; `pub-manifest` verified all `72` source standard references with `0` stale citations. |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None (closes `REC-A04-023` deferred observation `U-01` / `GOV-01`).

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`46237773825`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46237773825) on commit `81ec013` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
