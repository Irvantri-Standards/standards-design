# REC-A04-074 — Retired Template Tooling Removal Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-074` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-13` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.1)`, `A04 (v1.3.0)`, `E01 (v2.7.2)`, `E05 (v2.2.2)`, `Library-Index.md (v2.5.31)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.31)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `tools/pdf-finish/pdf-finish.js`, `tools/fixtures/document_press-layout.pdf`, `tools/fixtures/cover_press-layout.pdf`, `pdf_finish.py`, `press_export.py` | Decoupled from the retired templates: the in-browser finisher moved out of `tools/document-master/`, the two press-layout samples (still used by the `press-export` check and the PDF tests) have neutral names, and wording refers to any `HTML` authoring master. No behaviour change. | Issue #216 |
| `tools/e2e/verify_cover_template.mjs`, `verify_document_master.mjs`, `verify_presentation_master.mjs`, `tools/build_document_master.py`, `tools/build_presentation_master.py`, `tools/document-master/`, `tools/presentation-master/`, generator hook in `tools/library_checks.py` | Removed: they served templates retired in `REC-A04-027`, the three scripts failed on their first assertion, and CI never ran them. | Issue #216 |
| `tools/tests/test_docs_paths.py`, `tools/README.md` | New guard: every repository path cited in `tools/README.md` and `AGENTS.md` must exist. README sections on the retired templates rewritten. | Issue #216 |

**Trigger.** Issue #216, finding 3 of the full repository evaluation (#211). `TPL-E01-03`, `TPL-E01-06` and `TPL-E04-02` were retired in `REC-A04-027`, yet three browser scripts still asserted their files exist (failing on the first assertion, never run by CI) and two generators kept feeding templates absent from `03_Templates/`, while the PDF tools still carried those templates' names. The Repository Owner decided to decouple the PDF tooling from the retired templates and remove the dead parts.

**Not changed.** The vendored Paged.js, marked and Turndown libraries in `06_Dependencies/Scripts/` remain registered in the Dependencies Manifest; they now serve no tool in this repository. Removing them changes a controlled item (`E01 §5.5.8`, `A02 §5.5.4` reference them) and is left to a separate Owner decision. The `html-master` check stays: `E01 §5.5` still governs any registered `HTML` master.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** `check-report.json` before and after is identical except the two `press-export` sample paths and the timestamp; `node tools/tests/test_pdf_finish.mjs` and `test_pdf_outline.py` pass on the moved files; `grep` finds no live reference to the removed files.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 151 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.31) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 71 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 189 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Press export samples after rename | `E01-C3`, `E03-C1` | Pass | `press-export` check measures both renamed samples with unchanged geometry, output condition and ink figures |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`49084140969`](https://github.com/Irvantri-Standards/standards-design/actions/runs/49084140969) on commit `5072b94` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
