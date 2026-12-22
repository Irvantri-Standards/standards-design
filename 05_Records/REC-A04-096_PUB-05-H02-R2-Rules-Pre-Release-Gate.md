# REC-A04-096 — PUB-05 H02 R2 Rules Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-096` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-22` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.0)`, `A04 (v2.0.0)`, `G01 (v5.0.0)`, `H02 (v3.0.0)`, `Library-Index.md (v2.8.6)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v2.0.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.8.6)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `PUB-05` | Covered `H02 (v3.0.0)` rules for `R2` confirmation comments, two-step warning and repeated instruction, and `R0`/`R1` relayed comments and merge by issue (`§5.4.5`–`§5.4.8`, `§5.8.6`–`§5.8.7`) in Sections 3, 4, and 14; synced source manifest to `Library-Index.md (v2.8.6)` | `v1.18.0` |
| `Library-Index.md` | Section 6 `PUB-05` row, header version (`v2.8.6`), and Section 10 Revision History synced; `v2.8.1` rotated to `07_Documentation/Library-Revision-History.md` | `v2.8.6` |
| `05_Records/Records-Index.md`, `README.md` | Registered `REC-A04-096` and refreshed generated counts/version | — |

**Trigger.** Issue `#315`. `PUB-05` revision history recorded `v1.16.0` as synchronizing `H02 (v3.0.0)`, but the guide body still omitted `H02 §5.4.5`–`§5.4.8` and `§5.8.6`–`§5.8.7`. No file under `01_Standards/` is modified. The version increment for `PUB-05` is `Minor` (`v1.17.0` → `v1.18.0`, clarifying informative guidance) and for `Library-Index.md` is `Errata` (`v2.8.5` → `v2.8.6`, `A01 §5.5.6`).

## 2. Method

* **Automated checks (Windows host, `make` not installed; ran `Makefile` commands directly with `.venv\Scripts\python.exe` `3.12.10` and `node` `v26.14.0`):** `ruff check` (pass), `mypy` (51 source files, pass), `unittest discover -s 08_Tools/tests -v` (359 tests, OK, skipped=4 due to Windows symlink/tooling limits), `node 08_Tools/tests/test_pdf_finish.mjs` (7/7 pass), `node --test 08_Tools/platform-neutrality/*.test.mjs` (152 pass / 5 pre-existing Windows-only failures: `cli.test.mjs`, `source.test.mjs`, and 3 tests in `step.test.mjs`), `build_tokens_css.py --check`, `build_readme.py --check`, `sync_pub01.py --check`, `sync_skills.py --check` (all pass), and `library_checks.py --report-dir check-report` (pass, 0 failing, 0 known).
* **Additional measurements:** Line-by-line review of every new `PUB-05` sentence against `H02 (v3.0.0) §5.4.5`–`§5.4.8`, `§5.8.6`–`§5.8.7`, `H02-C5`, and `H02-C8`. No browser or PDF check was run: no layout or export asset changed.

## 3. Automated Library Check Evidence (`A04 (v2.0.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 175 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.8.6) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 93 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 84 files scanned, 1053 hex values against 72 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 116 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 353 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 17 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | Not applicable: no active HTML templates, so nothing was tested |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `R2` confirmation authorship & exceptions | `H02 §5.4.5`, `H02-C5` | Pass | `PUB-05` Sections 3, 4, and 14.1 state that the Repository Owner writes the confirming comment themselves except as `H02 §5.4.7`–`§5.4.8` permit |
| Two-step warning & repeated instruction | `H02 §5.4.7`–`§5.4.8`, `§5.8.7`, `H02-C5`, `H02-C8` | Pass | Covers warning even when named by PR number, required warning elements, chat-only post-warning repeated instruction, one-action/re-warn on change, and quoting both instructions with times and platform |
| `R0`/`R1` relayed comments & merge by issue | `H02 §5.4.6`, `§5.8.6` | Pass | Covers delegated comment attribution/quoting and pre-PR merge authorization naming the action and closed issue once for one PR |
| No requirement restated beyond `H02` | `A01 §5.7.5`, `PUB-05` Precedence Notice | Pass | No new `SHALL`/`MUST` obligations introduced; `01_Standards/` untouched |
| Version, manifest, and index sync | `A01-C10`, `A01 §5.5.6`, `§5.8.1` | Pass | `PUB-05` header, colophon, Section 1.1, Section 1.2, and `Library-Index.md` Section 6 agree on `v1.18.0`, `2026-12-22`, and `Library-Index.md (v2.8.6)` |

## 5. Non-Conformity Register (`A04 (v2.0.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v2.0.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 08_Tools/library_checks.py` measured base commit `3d21dfc` (with the local working tree changes for `#315`) with verdict `PASS` (0 failing, 0 known); re-run after registering this record passed with `176` registered paths resolved, `94` governance records checked, `353` relative references resolved, `0` failing, `0` known. Cite the `CI` run URL once pull request checks pass (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
