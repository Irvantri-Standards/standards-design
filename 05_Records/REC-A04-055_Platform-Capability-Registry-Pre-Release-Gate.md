# REC-A04-055 — Platform Capability Registry Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-055` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-12` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A04 (v1.3.0)`, `G01 (v3.0.0)`, `Library-Index.md (v2.5.15)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.15)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `tools/platform-registry/` | New `registry.json` (14 platforms, schema `1.0.0`), validator, router, table generator, `AGENTS.md` drift check, README with contract, migration state and adoption design | issue `#125` |
| `tools/tests/test_platform_registry.py` | 22 tests: committed-registry validity and drift, names, qualifiers, modes, evidence, promotion, self-acceptance, review window, secrets, routing | n/a |
| `Library-Index.md`, `README.md` | Register this record | `Library-Index.md v2.5.15` |

**Trigger.** Issue `#125` under the Owner-approved program (`2026-12-12`; "I approve. Proceed."): a versioned registry and deterministic checks against `G01 (v3.0.0) §5.2.13`. No standard, template, or pin changes, so no version is gated.

**Choices recorded here (`G01 §5.7.3`).** (1) Every existing platform row is migrated as claimed and `unverified` through the `G01 §5.2.14` mapping; nothing is promoted. (2) `verified` and `conditional` require an accepted-basis entry with a complete acceptance record (report ID, catalog test IDs, accepter other than the candidate, baseline SHA, fixture and evidence digests, Standards GitHub evidence URL, scope, and a review date within three months). (3) `AGENTS.md` is checked against the registry, not regenerated from it: the table prose carries role details that are not yet structured, and `tools/tests/test_platform_surface_transition.py` and the PR-body validators depend on its current text. (4) `Gemini (Task: Linux sandbox + GitHub MCP)` is not a canonical name (`G01 §5.2.5`); the registry uses `Gemini (Task)` and keeps `table_label` so the drift check reports the difference without a silent rename. (5) Routing matches qualifiers exactly and treats a bare code as covering only itself (`G01 §5.2.6`). (6) The reusable-workflow contract and the Pageworks adoption path are documented as design; no reusable workflow is added, and the existing validators stay in force.

**Not built.** Branch and issue linkage, risk-label and protected-path checks as a workflow; a JSON Schema file; in-place generation of the `AGENTS.md` table; CI-evidence and controlled-diff validation (`#122`); the downstream Pageworks adoption issue (to be opened once schema `1.0.0` is merged).

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** *List any browser, PDF, or manual checks performed.*

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 134 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.15) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 54 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 172 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Committed registry validates and matches `AGENTS.md` | Unit tests | Pass | 14 platforms; zero findings; drift check covers name, entry file, last-verified date and historical marking |
| No claim promoted | Unit test | Pass | Every committed operation is `unverified` and `claimed` |
| Historical dates preserved | Unit test | Pass | `Codex`, `Codex (Multica)` retire from `2026-12-11`; the combined row from `2026-12-19` |
| Existing validators intact | `make check` | Pass | No existing validator, workflow, or `AGENTS.md` text changed |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`48923446381`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48923446381) on commit `1b0ba30` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
