<!-- TPL-G01-10 — Platform Capability Assessment Report (the candidate returns this after running the tests that a TPL-G01-09 handoff authorized). Governed by G01 (v4.0). Copy the frame, replace every [placeholder], and keep Section 7 blank: only the Repository Owner or the authorized reviewer completes it. A report records claims and evidence; it registers nothing and grants no permission. -->
# Platform Capability Assessment Report

**Assessment ID:** [ID]  
**Candidate:** [Product (Surface)]  
**Intended role and repositories:** [scope]  
**Assessment window:** [UTC start and end]  
**Procedure:** [`TPL-G01-11` version and commit SHA]  
**Handoff and authorization:** [durable reference to the `TPL-G01-09` handoff]  
**Baseline and fixture:** [full commit SHA and fixture digest]  
**Report version:** [value]

## 1. Verdict

[One sentence: which operations were demonstrated, which were not, and whether the evidence is enough to propose registration. This is a proposal only.]

## 2. Observed environment

| Field | Observed value and evidence | Limit |
| :--- | :--- | :--- |
| Product and surface | | |
| Runtime and harness | | |
| Operating system and toolchain | | |
| Repository and ref | | |
| Network and filesystem | | |
| Integration and permission scope | | |
| Persistence and preview | | |

## 3. Operation-level results

One row per test in the handoff, including tests not run. Outcome is exactly `PASS`, `FAIL`, `BLOCKED`, `NOT_TESTED`, or `N/A`; put any qualification in the last column. Mode is `direct`, `delegated`, `assisted`, or `unavailable`. A blocked or untested operation cannot be claimed as verified.

| Test ID | Operation | Mode | Method or provider | Outcome | Evidence ID | Limit or reason |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| [CAP-…] | [operation] | [mode] | [connector, runner, or tool] | [outcome] | [E-ID or none] | [text] |

## 4. Evidence register

One entry per test that was run, successful or not.

- **Evidence ID and test ID:** [unique ID]
- **Authorization and target:** [reference, repository, subject commit or service scope]
- **Procedure and input:** [exact command or action; fixture SHA or digest]
- **Expected and observed:** [assertion and actual result]
- **Actor and runner:** [candidate, delegate, or assisting role; environment]
- **UTC start and end:** [times, or "unavailable" with the reason]
- **Provenance:** [full commit SHA, run, job, and attempt IDs, applicable versions]
- **Artifact:** [URL or storage reference, SHA-256, who can read it, expiry]
- **Limits and redactions:** [scope and reason]

Never put secrets, private account identifiers, or sensitive raw data in a public report. Whether evidence exists, whether it is intact, and whether it is accepted are three separate checks.

## 5. Proposed registration

A versioned structured declaration of only the demonstrated operations, each as a qualifier of `G01 5.2.6` with its observed mode, environment, account and repository scope, evidence IDs, and restrictions. Do not state an assurance: `verified` or `conditional` is set only by acceptance (`G01 5.2.8`, `5.2.11`). Mark untested operations as such. Name the reassessment triggers (runtime, harness, permission, integration, repository or toolchain change; a failed or newly requested operation; expiry) and a recommended review date. This is a proposal, not a registry entry.

## 6. Self-re-review

[Check each claim against its evidence, the baseline and final state, any discrepancy, and the cleanup status.]

**Done:** [actual actions]  
**Not done and why:** [blocked and untested operations]  
**Next:** [one safe next step]

## 7. Acceptance — Repository Owner or authorized reviewer only

**Decision:** [accepted / accepted with restrictions / rejected / reassessment required]  
**Accepted operations and modes:** [specific operations and scope]  
**Restrictions:** [explicit limits]  
**Evidence validated:** [report version, digest, evidence IDs]  
**Date, reviewer, and authority:** [references]  
**Review due and event triggers:** [date and conditions]  
**Registry record:** [pull request or record reference]

The candidate must not complete this section. Acceptance does not authorize a merge, release, deployment, or any other restricted action.

---

## Appendix — completed synthetic example (informative; delete from a real report)

**Assessment ID:** `EXAMPLE-0001` · **Candidate:** `Example Agent (Web)` · **Window:** `2026-01-05T09:00Z`–`09:40Z` · **Procedure:** `TPL-G01-11` `0.1.0` at commit `0123456789abcdef0123456789abcdef01234567` · **Baseline:** fixture `fixtures/example.txt`, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (empty-file digest, synthetic)

**Verdict:** Reading and issue operations were demonstrated; repository execution and every write were not tested, so only those two operations are proposed.

| Test ID | Operation | Mode | Method or provider | Outcome | Evidence ID | Limit or reason |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `CAP-READ-01` | Read a repository file | `direct` | repository API connector | `PASS` | `E-01` | One public synthetic repository only |
| `CAP-EXEC-01` | Run a command | `direct` | hosted sandbox | `PASS` | `E-02` | Sandbox Python 3.13, not the pinned 3.12 |
| `CAP-EXEC-02` | Pinned project toolchain | `direct` | hosted sandbox | `BLOCKED` | none | The pinned package manager could not be installed; nothing was tried around it |
| `CAP-GH-01` | Issue | `direct` | repository API connector | `PASS` | `E-03` | Designated assessment issue only |
| `CAP-EDIT-01` | Edit the fixture | `direct` | repository API connector | `NOT_TESTED` | none | No authorized fixture branch in this window |
| `CAP-PREVIEW-02` | Interact | `direct` | none | `N/A` | none | Not part of the intended role |

**Evidence `E-01` (`CAP-READ-01`):** Authorization: assessment issue comment 1; target: `example/repo` at commit `89abcdef0123456789abcdef0123456789abcdef`, path `fixtures/example.txt`. Expected: blob SHA `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391`. Observed: the same blob SHA. Actor: the candidate. UTC: `09:02Z`–`09:03Z`. Artifact: none stored; the observation is in this entry. Limits: public synthetic data.

**Proposed registration:** `{"operations": {"READ:repo": "direct", "GH:issue": "direct"}, "scope": "example/repo, public", "evidence": ["E-01", "E-03"], "untested": ["EDIT", "EXEC:pinned-toolchain"], "reassess": "runtime or connector change; 90 days"}`

**Self-re-review:** Every `PASS` row has an evidence entry with a matching expected and observed value; the one `BLOCKED` row records the reason; no row claims an operation that was not run. **Done:** three tests. **Not done and why:** `CAP-EXEC-02` blocked; `CAP-EDIT-01` had no authorized fixture. **Next:** the reviewer decides on the two proposed operations.
