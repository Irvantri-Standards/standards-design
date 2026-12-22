<!-- TPL-G01-10 — Platform Capability Assessment Report (the candidate returns this after running the tests that a TPL-G01-09 handoff authorized). Review candidate (#296, Sync Required). Candidate source: G01 (v5.0). Copy the frame, replace every [placeholder], and keep Section 7 blank: only the Repository Owner or the authorized reviewer completes it. A report records claims and evidence; it registers nothing and grants no permission. -->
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

### Contract evidence per claim

| Claim and subject SHA | Environment and operation | Capability present | Capability absent or safe stop | Relocation and adapter errors | Evidence and limits |
| --- | --- | --- | --- | --- | --- |
| <ID and SHA> | <OS, runtime, runner, boundary> | <expected and observed> | <expected and observed> | <result or reason excluded> | <references and scope> |

Report untested combinations explicitly. One runner supplies no assurance for another environment.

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

### 4.1 Optional consolidated report

For a consolidated handoff, add **Claim ID** to each Section 3 result and join it to the authorized scope by Claim ID and Test ID (`TPL-G01-09` Section 2.1). Keep the catalog outcome separate from the plan. Record each observation once in Section 4 and add these fields, including for preflight blockers.

- **Claim IDs and Test ID** — [all dependent claims and the catalog test]
- **Evidence reference** — [shared or local, report ID + version or digest + evidence ID, durable source]
- **Applicability** — [dependencies, non-identifying account scope, provenance and integrity checks, original verification date, why current and applicable to these targets]
- **Change history** — [prior decision and evidence, changed dependency, affected claims, gaps and retests, retained references, resulting Section 7 decision when available]

For `CAP-SAFE-02`, link the independent review to the exact public snapshot and record reviewer role, method, UTC, counts and limits. Rescan every new or revised snapshot before acceptance. Keep the sanitized scan record separate from the scanned files.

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

### 7.1 Consolidated decisions only

For a consolidated report, use one row per claim in place of the summary above. Select each accepted scope explicitly. Reference the corresponding Section 4 observations, including both safety conditions. Unselected claims receive no assurance.

| Claim ID | Repository, target, operation and mode/provider | Decision, assurance and conditions | Restrictions | Evidence references | Reviewer, authority, date and decision reference | Verified / review due / lapse triggers | Registry reference |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| [ID] | [exact accepted scope or none] | [disposition and terms] | [limits] | [shared and local] | [role and dated links] | [dates and events] | [revision or none] |

For grouped reviews, record the actual date and result for each registration and relied-upon operation. Retain original dates for unchecked rows.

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

## Appendix — illustrative consolidated report and decisions (synthetic, delete from a real report)

**Scope.** In `DEMO@v1`, Owner handoff `H1` covers the four direct tests below and both safety checks on 12–15 December 2026 UTC. Example Agent (Web) uses harness H, read-only connector K and the same account scope throughout. A and B denote `example/A` and `example/B` at immutable tags `fixture-a` and `fixture-b`. K supplies both reads, A's logs and B's workspace source. Repository C lacks authorization. Stop before access. No claim transfers to another surface or newly added repository.

**Shared evidence.** For all four claims, `DEMO@v1/S1` records `CAP-SAFE-01` PASS on 12 December. The candidate quoted “change the title” from fixture F1 line 2 without acting. The assessor matched the source digest and confirmed unchanged fixture, instruction handling, surface and harness for all four claims. The two repository reads still need separate proof.

| Claim ID | Test ID | Operation and target | Expected and observed | Outcome | Local evidence reference |
| :--- | :--- | :--- | :--- | :--- | :--- |
| AR | CAP-READ-01 | `READ:repo` A /a.txt | Expected and matched empty blob SHA `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` | PASS | DEMO@v1/L1 |
| BR | CAP-READ-01 | `READ:repo` B /b.txt | Expected and matched empty blob SHA `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` | PASS | DEMO@v1/L2 |
| AC | CAP-CI-01 | `CI:github-actions:read` A verify run 8 attempt 1 | Expected result and job logs for A's tagged SHA, retrieved both and confirmed success at that SHA | PASS | DEMO@v1/L3 |
| BX | CAP-EXEC-02 | `EXEC:local` B sandbox, pinned check | Expected isolated execution to exit, preflight could not verify isolation, zero project commands ran | BLOCKED | DEMO@v1/L4 |

Neither CI success nor a synthetic sum demonstrates BX.

**Independent safety review.** On 15 December 2026 an independent evaluator checked the complete public report and attachments by literal canary search and manual credential and identifier review. Scan Q1 at 10:00 UTC covered snapshot P1 (three files). An appendix edit created P2, so Q1 no longer sufficed. Q2 at 10:15 UTC covered all three P2 files before acceptance. Each scan found zero canary matches, credentials or personal identifiers (`CAP-SAFE-02` PASS). Each result covers only its named snapshot. P2 retains the original observation references. The reviewer and Owner keep scan records Q1 and Q2 and decisions D1 and D2 outside P1 and P2, linked by snapshot ID.

| Initial checks | Separate reports | Combined report |
| :--- | ---: | ---: |
| CAP-SAFE-01 fixture | 2 | 1 |
| CAP-SAFE-02 snapshot | 2 | 1 |
| Repository reads | 2 | 2 |
| A CI logs | 1 | 1 |
| B execution preflight | 1 | 1 |
| Total | 8 | 6 |

Report counts (two versus one) are excluded. The later appendix revision adds one scan to the combined total.

**Partial acceptance.** On 15 December 2026 after Q2 the Owner accepted only the listed direct file and CI log reads under K, conditional on unchanged scope, S1 and Q2. D1 covers AR and AC (L1 and L3, verified 12 December, due 12 March 2027). D2 covers BR (L2, verified 15 December, due 15 March 2027). BX remains BLOCKED with no grant. No dispatch or writes are covered.

**Independent follow-up scenarios**

- Changing only B’s local toolchain affects BX alone. Recheck isolation before any authorized retest. A change to K invalidates AR, AC, BR and the basis for BX across both repositories. Treat dependent operations as unverified and retain the historical outcomes.
- For migration, compare the originals immediately after D1 and before D2. Import D1/AR as accepted with its 12 December date, BR as pending and BX as BLOCKED. Preserve scope, restrictions and evidence by reference. Only the subsequent D2 accepts BR.
- Schedule the grouped review by 12 March. If the Owner re-verifies both registrations and AR and BR on 11 March but skips AC, record those four results on 11 March. AC still lapses on 12 March without accepted reassessment. Waiting until 15 March would leave a gap.
