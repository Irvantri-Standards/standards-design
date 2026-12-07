# REC-A04-045 — G03 v1.0.0 and A04 v1.3.0 Promotion Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-045` |
| **Record Type** | Pre-Release Gate |
| **Activity** | `Gate` (`G03 (v1.0.0) §5.1`) |
| **Date** | `2026-12-07` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A02 (v4.0.0)`, `A04 (v1.3.0)`, `C01 (v1.1.2)`, `C02 (v1.4.0)`, `C04 (v1.0.2)`, `G01 (v2.0.0)`, `G03 (v1.0.0)`, `H01 (v2.0.0)`, `H02 (v2.0.0)`, `Library-Index.md (v2.5.0)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the promoted **G03 — Inspection, Audit & Review** release wave below, released together with `Library-Index.md (v2.5.0)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `G03` | Promoted from `Draft` (`v0.1.0`) to `Approved` (`Major`), set Conformance Date `2027-03-07`, `Next Review` `2027-06-07`, updated `TPL-G03-01` & `A04` notes, and added `§5.8.2` Authoring Repository / Draft Pilot note | `v1.0.0` |
| `TPL-G03-01` | Promoted from `Planned` to `Approved`, pinned to `G03 (v1.0)`, and added `A04 §5.5.1` header mapping note for `05_Records/REC-G03-` files | `G03 (v1.0)` |
| `A04` | Aligned `§3`, `§5.2.1`, `§5.2.3`, `§5.4.1`, `A04-C2`, and `A04-C9` (`Minor`) so routine product-local inspection findings live and close in `G03` reports while `Critical` findings, waivers, conflicts, and qualifying baselines live in `05_Records/`, separating pre-existing periodic-inspection `Major` `SLA`s from newly introduced release-blocking deviations | `v1.3.0` |
| `TPL-G01-01` & `AGENTS.md` | Added `G03 (v1.0.0)` and `Inspection cadence` row to Conformance block template and `standards-design/AGENTS.md` (`semi-annually`) | `G01 (v2.0)` / `G03 (v1.0.0)` |
| `tools/` | Added `tools/product-inspections.json`; extended `tools/governance_watch.py` (`G03 §5.2.3` cadence checks & `G03 §5.1` `Audit` label); fixed `tools/build_readme.py` multi-prefix `REC-` range formatting; extended `tools/library_checks.py` (`check_pub_manifests`) to cross-check internal `PUB-` manifests and `Library-Index.md` versions; expanded `tools/tests/` | `tools` (`main`) |
| `PUB-01` | Synchronized Table 6 build manifest to `A04 (v1.3.0)` and `Library-Index.md (v2.5.0)` (`Errata`) | `v2.2.12` |
| `PUB-02` | Updated Series `G` coverage (`28` `Approved`, `G01`–`G03`) and synchronized Table 6 manifest to `A04 (v1.3.0)`, `G03 (v1.0.0)`, `PUB-01 (v2.2.12)`, and `Library-Index.md (v2.5.0)` (`Minor`) | `v2.4.0` |
| `PUB-03` | Synchronized Source Standards, Precedence Notice, and Table 5 manifest to `A04 (v1.3.0)` and `Library-Index.md (v2.5.0)` (`Errata`) | `v1.6.1` |
| `PUB-05` | Added Section 11 (`G03` three-step adoption guide per `A01 §2.2`), synced `§1.1` Source Manifest (`A04 v1.3.0`, `C01 v1.1.2`, `C04 v1.0.2`, `G03 v1.0.0`, `Library-Index.md v2.5.0`), updated `§2.2`–`§2.3`, and fixed `SD-INSP-20261207-F01`–`F05` and `O01`–`O02` (`Minor`) | `v1.2.0` |
| `REC-G03-001` | Promoted Draft Pilot 2 (`PUB-05 v1.1.1` baseline inspection at `633440d`) to conforming Governance Record (`Open`, pending Owner confirmation per `G03 §5.7.5`) | `REC-G03-001` |
| `Library-Index.md` & `README.md` | Registered `G03 (v1.0.0)`, `TPL-G03-01` (`Approved`), `A04 (v1.3.0)`, `PUB-01` (`v2.2.12`), `PUB-02` (`v2.4.0`), `PUB-03` (`v1.6.1`), `PUB-05` (`v1.2.0`), `REC-A04-044`–`045`, and `REC-G03-001` (`28` `Approved`, `0` `Draft`) | `v2.5.0` |

**Trigger.** Completion of both non-binding `Draft` pilots (`standards-pageworks` UI report `PW-INSP-20261207-01` and `PUB-05` non-UI report `SD-INSP-20261207-01`) required by `REC-A04-044 §4` before promoting `G03` to `v1.0.0`.

## 2. Method

* **Automated check:** `.venv\Scripts\python.exe -m ruff check`, `.venv\Scripts\python.exe -m mypy`, `.venv\Scripts\python.exe -m unittest discover -s tools/tests -v`, `node tools/tests/test_pdf_finish.mjs`, drift checks (`build_tokens_css.py --check`, `build_readme.py --check`, `sync_pub01.py --check`, `sync_skills.py --check`), `.venv\Scripts\python.exe tools/governance_watch.py`, and `.venv\Scripts\python.exe tools/library_checks.py --report-dir check-report`.
* **Additional measurements:** Verified all `PUB-05` `[CODE] §X.Y(.Z)` clause citations against `01_Standards/`, verified `en-US` spelling across modified standards, templates, publications, and records, and verified YAML frontmatter, 10-section order, and Markdown tables in `REC-G03-001`.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

`python3 tools/library_checks.py --report-dir check-report` measured commit `633440d` (working tree) with verdict `PASS` (`0` failing findings, `0` known issues):

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 121 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.0) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 43 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified, including internal manifest tables and `Library-Index.md` versions) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 45 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 57 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 155 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `G03` & `TPL-G03-01` | `G03-C1`–`G03-C12` | Pass | Verified across Draft Pilot 1 (`PW-INSP-20261207-01`, UI product) and Draft Pilot 2 (`SD-INSP-20261207-01` / `REC-G03-001`, non-UI `PUB-05`); `TPL-G03-01` carries YAML frontmatter, 10 numbered sections, 18-field schema, `§5.2` compact table, and `A04 §5.5.1` header mapping note |
| `A04 (v1.3.0)` | `A04-C2`, `A04-C9`, `A04-C10` | Pass | `§5.2.1`–`§5.2.3`, `§5.4.1`, `A04-C2`, and `A04-C9` updated with zero alteration to `Critical`/`Major`/`Minor` tier definitions or non-waivable `Critical` rules (`§5.4.3`) |
| `tools/` & cadence | `G03-C11`, `A01 §5.8.1`, `A01 §5.7.5` | Pass | `build_readme.py`, `library_checks.py`, and `governance_watch.py` verified via unit tests and live runs against `tools/product-inspections.json` |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`47737531338`](https://github.com/haryirfantri/standards-design/actions/runs/47737531338) on commit `bf067ad` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
