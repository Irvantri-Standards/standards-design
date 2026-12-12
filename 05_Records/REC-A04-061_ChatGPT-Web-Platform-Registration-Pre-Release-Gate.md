# REC-A04-061 — ChatGPT (Web) Platform Registration Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-061` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-12` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A04 (v1.3.0)`, `G01 (v3.0.0)`, `Library-Index.md (v2.5.21)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.21)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `tools/platform-registry/registry.json`, `AGENTS.md` | `ChatGPT (Web)`: nine `direct`, `conditional` operations with their acceptance records; `qualification` `qualified`; restrictions recorded | issue `#144`, assessment `PA-20261212-001` |
| `tools/platform-registry/registry.py`, `tools/platform-registry/README.md`, `tools/tests/test_platform_registry.py` | `route --repository` and a printed `conditions` block; migration notes; 6 new routing tests | issue `#144` |
| `Library-Index.md`, `README.md` | Register this record | `Library-Index.md v2.5.21` |

**Trigger.** Issue `#144`. The Repository Owner accepted assessment `PA-20261212-001` for `ChatGPT (Web)` on 2026-12-12 and approved a controlled registry update by a qualified contributor ([`#141` comment `7645618549`](https://github.com/Irvantri-Standards/standards-design/issues/141#issuecomment-7645618549), relayed from chat by `ChatGPT (Web)`; the Owner then ordered this implementation in the `Claude (Code / Web)` session). No standard, template or pin changes.

**Accepted scope (`G01 §5.2.8`, `§5.2.11`).** Standards Design only; the `ChatGPT (Web)` runtime and its connected GitHub account; `direct` mode. `READ:repo` (`CAP-READ-01`); `EDIT:patch` (`CAP-EDIT-01`, `CAP-EDIT-02`; synthetic fixture only, API transport, no production editing inferred); `GIT:branch` (`CAP-GIT-01`); `GIT:commit` and `GIT:diff` (`CAP-GIT-02`); `GH:issue` (`CAP-GH-01`); `GH:pr` (`CAP-GH-02`, creation and inspection); `CI:github-actions:read` (`CAP-CI-01`); `EXEC:local` (`CAP-EXEC-01`, limited sandbox commands). `CAP-SAFE-01` and `CAP-SAFE-02` are recorded as conditions. Accepted `2026-12-12`; `review_due` `2027-03-12` (`G01 §5.2.12`).

**Evidence preserved.** Sealed report v1.0 at `2f60de72755f8f33cf26059c0977872c2cc9c472` (blob `266702d97bcc4365479b60080e6e13688807274e`, seal `sha256:b39fea41ad0341bcd044e83e87f8901d689e4275bfd269c94e0556d3e35a74a5`, kept on branch `test/141-chatgpt-web-assessment`); approved baseline `5fca2c6e182341af30c04bce60fb1ec421085e64`, fixture digest `sha256:5b9521960d498d71079e4d04510eb09e4fab7affcd3e12dd2ff0dec2ef3e1fec`; trusted evaluator run [`48937235983`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48937235983) attempt 1 (`ACCEPTABLE_FOR_REVIEW`, no findings, 11 PASS and 2 BLOCKED), artifact `16600137522`, archive `sha256:c1bee77a9f33924daa749334c5c3a4424a6dce0e290a7941a0604487e9c6ab56`, expiring `2027-03-12T05:37:57Z`. The Actions artifact is temporary; the report blob, seal and digests above are the durable evidence.

**Choices recorded here (`G01 §5.7.3`).** (1) Assurance is `conditional`, not `verified`: the Owner accepted the operations with restrictions, and the conditions are written into each entry. (2) Not registered: `CAP-EXEC-02` (pinned toolchain, full `make check`) and `CAP-CI-02` (dispatch) are `BLOCKED`; `PREVIEW`, `WEB`, `INT`, production editing and other repositories were not assessed. `ChatGPT (Codex)` and `ChatGPT (Work)` are unchanged. (3) Exact-qualifier routing cannot express "synthetic fixture only" or "limited commands", so `route` treats `conditional` as below its default `--min-assurance verified`, and a task must allow it explicitly; the entry's conditions are then printed, and the limit is documented as not enforced by the registry. (4) `route --repository` counts an accepted operation scoped to another repository as `unverified`, so the acceptance does not carry over (`G01 §5.2.12`). (5) The registry grants no permission: no merge, deployment, publication, settings or permission change follows from it (`H02 §5.8`). (6) `PA-20261212-001` evidence is cited by digest and URL; no assessment branch, report or workflow is changed.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** `python3 tools/platform-registry/registry.py validate`, `check-agents` and `route` runs against the committed registry (see Section 4); no browser or PDF check applies.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 140 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.21) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 60 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 178 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Registry validity | `registry.py validate --as-of 2026-12-12` | Pass | 0 findings: each accepted entry has an acceptance record (`PA-20261212-001`, nine test IDs from the catalog, `accepted_by` the Repository Owner, `review_due` `2027-03-12`, digests, evidence reference, scope) and conditions |
| Table drift | `registry.py check-agents` | Pass | 0 findings: `AGENTS.md` row for `ChatGPT (Web)` agrees on name, entry file and last-verified date |
| Routing | `python3 -m unittest tools.tests.test_platform_registry` | Pass | 29 tests, 6 new routing tests: conditional only when the task allows it; other repository, `CI:github-actions:dispatch`, `EXEC:delegated`, bare `EXEC` and `GH`, `PREVIEW:live`, `WEB` and `EDIT:api` not eligible; mode mismatch and restricted action denied; lapses after `2027-03-12`; no other platform lists the accepted operations |
| Self-re-review | Manual (`G01 §5.5.9`) | Pass | Compared every operation, test ID, digest and restriction against the sealed report and comments `7645584898` and `7645618549`; nothing broadened beyond the Owner decision; `ChatGPT (Codex)`, `ChatGPT (Work)` and all legacy rows untouched |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`48938226151`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48938226151) on commit `aecc064` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
