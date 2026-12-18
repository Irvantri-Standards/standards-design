# REC-A04-085 — G03 v1.2.0 Platform-Neutral Execution Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-085` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-16` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v4.0.0)`, `A04 (v1.3.0)`, `G01 (v4.3.0)`, `G03 (v1.2.0)`, `H02 (v2.0.0)`, `Library-Index.md (v2.6.7)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.6.7)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `G03` | Codify platform-neutral `Inspector` execution under Approver run authorization with per-batch attribution and per-finding `5.7.5` closure independence (`5.3.5`, `5.7.7`), opaque restricted-evidence CI handoff with public CI fail-closed guard (`5.6.5`), and additive check `G03-C13` | `v1.2.0` (`Minor`) |
| `TPL-G03-01` | Add multi-platform `Inspector` placeholder (`§1`) and optional per-batch attribution and opaque restricted-evidence handle bullets (`§2`); re-pin to `G03 (v1.2)` while preserving `G03 (v1.0)` compatibility | `G03 (v1.2)` |
| `PUB-05` | Synchronize `G03 (v1.2.0)` and `Library-Index.md (v2.6.7)` and add platform-neutral execution and off-repository evidence handoff guidance in Section 11 | `v1.12.0` (`Minor`) |
| `PUB-02` | Synchronize `G03 (v1.2.0)` and `Library-Index.md (v2.6.7)` in header, Table 6, Revision History, and colophon | `v2.14.0` (`Minor`) |
| `Library-Index.md`, `README.md`, `AGENTS.md` | Synchronize register (`v2.6.7`), regenerated `README.md`, and repo Conformance block (`G03 (v1.2.0)`, `122/150` lines) | `Library-Index.md (v2.6.7)` |

**Trigger.** Repository Owner approval (`2026-12-16 22:55:20+08:00` / `2026-12-16T14:55:20Z`) of the `#277` platform-neutral `G03` execution design and standalone `G03 (v1.2.0)` release scope (`#278`), informed by Pilot 1 (`Irvantri-Standards/standards-pageworks#200`, `ADR 0036`, `ADR 0041`).

## 2. Method

* **Automated check:** Windows verification alternative (`G01 §5.5.4`, GNU `make`/WSL unavailable on host): `.venv\Scripts\python.exe 08_Tools\library_checks.py --report-dir check-report`, `build_tokens_css.py --check`, `build_readme.py --check`, `sync_pub01.py --check`, `sync_skills.py --check`, `ruff check 08_Tools`, `mypy --platform linux 08_Tools`, and `unittest` across `test_agent_shims.py`, `test_lockfiles.py`, `test_platform_registry.py`, `test_consolidated_registry.py`, and `test_pr_body_check.py`. Full Linux `make check` runs on Ubuntu `CI` (`library-checks`).
* **Additional measurements:** `A01-C4` normative verb and testability audit of `G03 §5.3.5`, `§5.6.5`, `§5.7.7`, and `G03-C13`; `A01 §5.5.4` non-breaking `MINOR` compatibility review; confidentiality scan confirming zero private storage identifiers, personal emails, or bearer `URL`s (`G01 §5.5.11`, `H02 §5.3.2`). Section 3 records the pre-registration `library_checks.py` snapshot; post-registration re-verification confirmed 0 failing findings.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 164 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.6.7) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 82 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 81 files scanned, 1053 hex values against 72 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 116 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 422 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 18 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `G03 (v1.2.0)` | `A01-C4`, `A01-C5` | Pass | Uppercase normative keywords only (`SHALL`, `SHALL NOT`, `SHOULD`), zero prohibited synonyms (`MUST`/`WILL`/`REQUIRED`), objectively testable clauses (`5.3.5`, `5.6.5`, `5.7.7`, `G03-C13`). Qualifies as `MINOR` under `A01 §5.5.4`: zero existing `SHALL`/`SHALL NOT` clauses altered or removed, zero renumbering (`5.1`–`5.11` and `G03-C1`–`G03-C12` preserved), `5.7.5`–`5.7.6` unchanged, and `5.7.7` reconciles cleanly with `G01 §5.2.15`/`§5.2.21` (Approver run authorization confers the role; preflight checks technical readiness only). |
| `TPL-G03-01` | `A01-C10`, `G03-C5` | Pass | Additive `§1` `Inspector` placeholder and optional `§2` per-batch attribution and opaque restricted-evidence handle bullets preserve all ten fixed sections and YAML frontmatter keys; pinned to `G03 (v1.2)` across template, `G03 §7`, and `Library-Index.md §5` while remaining backward-compatible with `G03 (v1.0)` reports. |
| `PUB-05 (v1.12.0)`, `PUB-02 (v2.14.0)`, `AGENTS.md` | `A01-C10`, `G01-C8` | Pass | Precedence notices, Source Manifests, Revision Histories, `PUB-05 §11`, and colophons synced to `G03 (v1.2.0)` and `Library-Index.md (v2.6.7)`; `AGENTS.md` stays `122/150` lines with `G03 (v1.2.0)` Conformance; zero private storage identifiers or credentials present (`G01 §5.5.11`, `H02 §5.3.2`). |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`49829462066`](https://github.com/Irvantri-Standards/standards-design/actions/runs/49829462066) on commit `0920b2d` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
