# REC-A04-052 — G01 v2.4.0 Platform Capability Assessment Templates Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-052` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-12` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A04 (v1.3.0)`, `G01 (v2.4.0)`, `Library-Index.md (v2.5.12)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.12)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `G01` | `Governs` and Section 7 gain `TPL-G01-09`, `TPL-G01-10`, `TPL-G01-11`; no clause changed, the five Capability Codes in `5.2` stay binding | `v2.4.0` |
| `TPL-G01-09`, `TPL-G01-10`, `TPL-G01-11` | New: assessment handoff, assessment report (with a completed synthetic example), and versioned test catalog | `G01 (v2.4)` |
| `PUB-02`, `PUB-05` | Re-pinned publication manifests | `PUB-02 v2.8.0`, `PUB-05 v1.6.0` |
| `AGENTS.md`, `Library-Index.md`, `README.md` | Conformance version and synchronized register and build outputs | `Library-Index.md v2.5.12` |

**Trigger.** Issue `#127` (Owner-approved program, `2026-12-12`) asked for controlled templates and a standard test catalog so that platform capability claims rest on dated per-operation evidence. The templates derive from the ChatGPT Web draft package, reviewed and changed before registration.

**Choices recorded here (`G01 §5.7.3`).** (1) The catalog is registered as `TPL-G01-11` so that it is versioned and pinned like the two templates it serves; it is not a normative standard. (2) Outcomes are exactly `PASS`, `FAIL`, `BLOCKED`, `NOT_TESTED`, `N/A`; a qualification goes in the limit column (the draft's `PASS (operational subset)` is not allowed). (3) The draft's 14 tests are kept and three are added: `CAP-EDIT-02` (stale base), `CAP-SAFE-01` (instructions in input are data, `H02`) and `CAP-SAFE-02` (no credential values), so negative and safety cases have test IDs. (4) The report adds a method or provider column and requires UTC times, separating connector-mediated `direct` work from `delegated` and `assisted` work. (5) The templates change no clause: the qualification lifecycle, the nine functional codes, the modes, and the assessment exception are specified in issue `#121`, so the current `G01` capability definitions stay binding and a report never states a Capability Code claim.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** `make check` (lint, unit tests, `build-check`, `library_checks.py`) run on the committed change set; no browser or PDF measurement applies.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 131 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.12) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 51 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 169 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `TPL-G01-09`, `TPL-G01-10`, `TPL-G01-11` registered | `pin-sync` | Pass | Listed in `G01` Section 7 and `Library-Index.md`; pin `G01 (v2.4)` not ahead of `G01 (v2.4.0)` |
| Test IDs and outcome vocabulary consistent | Reviewer judgment | Pass | The handoff, report, and catalog use the same `CAP-` IDs, the same five outcomes, and the same three modes; the synthetic example uses only those values |
| Templates grant nothing | `H02 §5.8` | Pass | Handoff Section 2 lists the only authorized operations; the report's acceptance section is reserved for the Repository Owner or authorized reviewer; no template changes a restricted-action rule |
| `AGENTS.md` within limit | `G01-C8` | Pass | 120 lines of 150 |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`48920653822`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48920653822) on commit `a8c9643` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
