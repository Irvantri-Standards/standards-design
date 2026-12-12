# REC-A04-056 — CI Evidence and Artifact Retention Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-056` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-12` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A04 (v1.3.0)`, `H01 (v2.0.0)`, `Library-Index.md (v2.5.16)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.16)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `tools/ci_evidence.py`, `tools/tests/test_ci_evidence.py` | New SHA-bound evidence manifest builder and verifier; 14 tests | issue `#122` |
| `tools/ci-evidence/README.md` | Measured artifact expiry, evidence policy, manifest contract, modes, proposed workflow changes | issue `#122` |
| `Library-Index.md`, `README.md` | Register this record | `Library-Index.md v2.5.16` |

**Trigger.** Issue `#122` under the Owner-approved program (`2026-12-12`) and the 2026-12-12 retention finding in its comments. No standard, template or pin changes.

**Observed.** Artifacts requested for 400 days expire after 90 (four listed artifacts, `created_at` to `expires_at`); `standards-pageworks` lists none. The retention setting is not readable from this session, so the cause, the maximum, and cost are unverified.

**Choices recorded here (`G01 §5.7.3`).** (1) No retention guarantee is claimed anywhere; the manifest records `guarantee: "none"` and the validator rejects anything else. (2) Durable evidence is the governance record in git with the SHA, run URL and copied results (`A04 §5.1.7`). (3) Modes `full` and `browser` only; `quick` and `print` are declined with reasons. (4) **No workflow is changed**: required check names, triggers, permissions and pins stay exactly as they are, and the two proposed edits (honest `retention-days`, manifest step) wait for the Owner's decision. (5) An archive beyond 90 days is left as an Owner decision with two options; none is built.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** *List any browser, PDF, or manual checks performed.*

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 135 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.16) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 55 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 173 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Manifest binds SHA, run and files | Unit tests | Pass | 14 tests: wrong SHA, wrong run, tampered, missing and extra files, unknown verdict, pass with failure, URL mismatch, retention claim, unsafe path, expired artifact |
| Real report round trip | Manual | Pass | Built and verified a manifest for a local `library_checks.py` report |
| Workflow facts pinned | Unit tests | Pass | `library-checks` name and triggers unchanged; every workflow action pinned to a full SHA |
| Artifact expiry | `GET /actions/artifacts` | Observed | 90 days for four artifacts; settings endpoint blocked (403), so cause unverified |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`48923894098`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48923894098) on commit `dac8cc7` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
