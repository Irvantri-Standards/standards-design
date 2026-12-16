# REC-A04-084 — Context Window Standardization Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-084` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-16` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v4.0.0)`, `A04 (v1.3.0)`, `G01 (v4.3.0)`, `H02 (v2.0.0)`, `Library-Index.md (v2.6.6)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.6.6)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `G01` | Standardize full permissible context window utilization, completion-boundary compaction, `90%` manual Checkpoint safety net, `H02` session boundaries, shared-file coverage, and `G01-C13` (`§5.10.1`–`§5.10.6`) | `v4.3.0` (`Minor`) |
| `TPL-G01-01`, `TPL-G01-07` | Add aligned `G01 §5.10` context-window and post-compaction rules and re-pin to `G01 (v4.3)` | `G01 (v4.3)` |
| `TPL-G01-02`–`06`, `TPL-G01-08`–`11` | Re-pin headers and `G01 §7` links to `G01 (v4.3)` | `G01 (v4.3)` |
| `PUB-05` | Synchronize `G01 (v4.3.0)`, annotate historical `§9.2` `400K` example, and add Section 12 (`Sessions & Context Window Utilization`) | `v1.11.0` (`Minor`) |
| `PUB-02` | Synchronize `G01 (v4.3.0)` and `Library-Index.md (v2.6.6)` in header, Table 6, and colophon | `v2.13.0` (`Minor`) |
| `Library-Index.md`, `README.md`, `AGENTS.md`, `08_Tools/tests/test_agent_shims.py` | Synchronize register, regenerated `README.md`, repo operating rules (`122/150` lines), and automated `§5.10` alignment tests | `Library-Index.md (v2.6.6)` |

**Trigger.** Repository Owner decision on Issue `#271` to standardize AI context window utilization across all Irvantri Standards developments and retire the legacy sub-ceiling compaction cap (`G01 §5.10.2`).

## 2. Method

* **Automated check:** Windows verification alternative (`G01 §5.5.4`, GNU `make`/WSL unavailable on host): `.venv\Scripts\python.exe 08_Tools\library_checks.py --report-dir check-report`, `ruff check 08_Tools`, `mypy --platform linux 08_Tools`, `08_Tools\build_readme.py`, and `unittest` across `test_agent_shims.py`, `test_lockfiles.py`, `test_platform_registry.py`, `test_consolidated_registry.py`, and `test_pr_body_check.py`. Full Linux `make check` runs on Ubuntu CI (`library-checks`).
* **Additional measurements:** Stale-text search across the repository (`G01 §5.7.2`) and `A01-C4` normative verb/testability inspection of `G01 §5.10` and `G01-C13`. Section 3 reports the automated check snapshot taken immediately before registering `REC-A04-084` (post-registration re-verification confirmed 0 failing findings across 164 registered paths, 82 governance records, and 422 relative links).

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 163 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.6.6) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 81 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 81 files scanned, 1053 hex values against 72 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 116 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 421 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 18 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `G01 (v4.3.0)` | `A01-C4`, `A01-C5` | Pass | Uppercase normative verbs only (`SHALL`, `SHALL NOT`, `SHOULD`, `SHOULD NOT`), zero prohibited synonyms (`MUST`/`WILL`/`REQUIRED`), objectively testable `SHALL`/`SHALL NOT` clauses (`5.10.2`, `5.10.4`, `5.10.6`). Qualifies as `MINOR` under `A01 §5.5.4`: prior `5.10.2` was `SHOULD` (no existing `SHALL`/`SHALL NOT` altered or removed), zero clauses renumbered (`5.10.1`–`5.10.5` preserved, `5.10.6` appended), `5.10.4` restates invariants already binding under `H02 §5.4.2`–`§5.4.3` and `§5.8.2`–`§5.8.3`, new repository-artifact requirements (`5.10.2`, `5.10.6`) apply prospectively from adoption of `G01 (v4.3.0)`, and `G01 §2.3` Conformance Date (`2027-03-05`) governs mandatory conformance. |
| `AGENTS.md`, `TPL-G01-01`, `TPL-G01-07` | `G01-C8`, `G01-C13` | Pass | `AGENTS.md` stays `122/150` lines (`<= 150`), includes `G01 §5.10`, `90%`, `H02 §5.4.2`, and `H02 §5.8.3` invariants; embedded `Gemini (Task)` block incorporates `§2` via line 79 preface; standalone `TPL-G01-01` and `TPL-G01-07` verified by `test_agent_shims.py::test_context_window_policy_alignment`. |
| `PUB-05 (v1.11.0)`, `PUB-02 (v2.13.0)` | `A01-C10` | Pass | Precedence notice, Source Manifest, Revision History, and colophon synced to `G01 (v4.3.0)` and `Library-Index.md (v2.6.6)`; historical `5aa7537` `400K` example in `PUB-05 §9.2` preserved verbatim with explicit supersession annotation. |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`49779815710`](https://github.com/Irvantri-Standards/standards-design/actions/runs/49779815710) on commit `34a7949` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
