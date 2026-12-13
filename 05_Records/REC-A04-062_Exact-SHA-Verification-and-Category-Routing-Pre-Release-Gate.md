# REC-A04-062 — Exact SHA Verification and Category Routing Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-062` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-12` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A04 (v1.3.0)`, `G01 (v3.0.0)`, `H01 (v2.0.0)`, `H02 (v2.0.0)`, `Library-Index.md (v2.5.21)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.21)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `.github/workflows/verify-full.yml`, `tools/tests/test_verify_full_workflow.py` | Dispatch-only full verification of one exact commit SHA; guard tests | PR `#151`, `564a7a5` (issue `#146`) |
| `tools/platform-registry/registry.py`, `tools/tests/test_platform_registry.py` | Optional fail-closed authoring-category gate for routing; 8 tests | PR `#152`, `5036c3a` (issue `#147`) |
| `tools/platform-registry/README.md`, `tools/ci-evidence/README.md` | Describe the two changes (`G01 §5.7.2`) | this pull request |
| `Library-Index.md`, `README.md` | Register this record | this pull request |

**Retrospective record.** `#151` and `#152` were merged before this record existed. `G01 §5.7.1` requires the record in the pull request that makes the change, so this record documents the decisions and does not cure that omission (finding `NC-01`).

**Trigger.** The Repository Owner directed the drafts ("Start drafts now"), authorized the merges ("Yes, update both. And merge them.") and then asked for this record ("Yes, draft it"), all on 2026-12-12 in a `Claude (Code / Web)` session and relayed here by the agent.

**Decisions recorded (`G01 §5.7.3`).**

1. **Full verification runner.** `verify-full.yml` runs `make check` on an explicit 40-character SHA, by `workflow_dispatch` from `main` only, with `contents: read`, no secrets and no persisted credentials. It is not a required check and does not replace `library-checks`. A dispatch made for a candidate is assisted, not an independent delegated pass. It has not been run.
2. **Category routing.** When `route` is given a category, an operation counts only if its acceptance record names that category. Routing without a category is unchanged, so conditional operations can still be returned there. Whether that default should also fail closed is undecided.
3. **Bootstrap route.** The waiver proposed on `#149` was not adopted. The Owner had `#150` closed unmerged ("Yes, close #150") and takes the implementation under Owner control. The ID `REC-A04-062` was provisionally named for that waiver on `#149` and `#150`; it was never registered, and this record is the first registered use of it.

Neither change grants a platform any capability, permission or authority. Issues `#146` and `#147` stay open.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** pull request and `main` `CI` results, and the registry entry for `Claude (Code / Web)` (see Section 4); no browser or PDF check applies.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 141 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.21) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 61 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 179 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `#151` pull request checks | `library-checks` | Pass | run [`48952280813`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48952280813), head `9dfe548`, 15 checks, 0 failing |
| `#152` pull request checks | `library-checks` | Pass | run [`48952783684`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48952783684), head `2758052` (after updating from `main`) |
| Full verification runner | `verify-full.yml` dispatch | Not run when written | no measured result when this record was written; see the next row |
| Full verification runner (update `2026-12-13`, issue `#214`) | `verify-full.yml` dispatch | Pass (`assisted`) | run [`48956174761`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48956174761), subject `7ca8740` (the merge of `#155`), jobs `admit`, `check` and `evidence` all `success`. Evidence for the Owner's inspection; it does not close `NC-01`–`NC-05` or change the Gate Verdict. |
| Change Reviewer | `G01 §5.1.4` | Pass | Owner Authorization to merge, recorded on `#151` and `#152`; no GitHub review was submitted |
| Author eligibility | `G01 §5.2.3` | Fail | every `Claude (Code / Web)` operation in `registry.json` is `unverified` (`claimed`) |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

| Finding ID | Affected Item | Violated Clause / Check ID | Severity | Assigned Owner | Due Date | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `NC-01` | `#151`, `#152` merged with no Decision Record | `G01 §5.7.1`, `§5.3.3` | Major | Hary Irfantri | `2027-01-01` | Closed |
| `NC-02` | `#151` merged before the Owner Authorization was recorded on it | `H02 §5.8.3` | Major | Hary Irfantri | `2027-01-01` | Closed |
| `NC-03` | `#151`, `#152` and this record authored by a platform without `verified` assurance | `G01 §5.2.3` | Major | Hary Irfantri | `2027-01-01` | Closed |
| `NC-04` | `#150` prepared by `ChatGPT (Web)` outside its accepted scope (closed unmerged) | `G01 §5.2.3` | Major | Hary Irfantri | `2027-01-01` | Closed |

| `NC-05` | `verify-full.yml` as merged in `#151` could record the wrong commit, took its verification tools from the subject and suppressed a verification failure; Decision 1 in §1 overstated it. Never dispatched; corrected by the change in `REC-A04-064` | `G01 §5.2.9` | Major | Hary Irfantri | `2027-01-01` | Closed |

`NC-02` detail: the authorization was given before the merge at 2026-12-12 08:32:07 UTC, but the comment meant to record it failed on shell quoting and the merge command ran anyway. It was posted [afterwards and marked late](https://github.com/Irvantri-Standards/standards-design/pull/151#issuecomment-7648310468). The record for `#152` was posted before its merge.

Due dates count 15 weekdays from 2026-12-12 with no holiday allowance. Closure needs Approver inspection (`A04 §5.2.3`); the author closes none of these. `NC-03` continues for further authoring by this platform until it is assessed or covered by a registered waiver.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass` (Approver, 2026-12-13 10:42 UTC; see the decision below).
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`48953327357`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48953327357) on commit `4333ceb` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri

### Closure dossier (prepared `2026-12-13` for Approver inspection, issue `#220`; not an Approver decision)

Prepared by `Claude (Code / Web)`. It sets out objective evidence and a proposal for each finding. No finding `Status`, `Gate Verdict` or record `Status` has been changed by it (`A04 (v1.3.0) §5.2.3`). The Approver decides each row.

| Finding | Objective evidence | What it does not show | Proposed disposition |
| :--- | :--- | :--- | :--- |
| `NC-01` | This record and `REC-A04-064` now document the decisions of `#151`, `#152` and `#155`. Later changes carried their record in the same pull request: `REC-A04-073` in [`#213`](https://github.com/Irvantri-Standards/standards-design/pull/213), `REC-A04-074` in [`#217`](https://github.com/Irvantri-Standards/standards-design/pull/217). | The omission for `#151` and `#152` cannot be undone; this record says so itself. | `Closed` on the evidence of the decisions recorded and the practice since, or `Waived` if the Approver does not accept that as remediation. |
| `NC-02` | The late authorization comment on `#151` is marked late ([comment](https://github.com/Irvantri-Standards/standards-design/pull/151#issuecomment-7648310468)). Authorizations for `#152`, `#213`, `#215`, `#217` and `#219` were posted before their merges. | The merge of `#151` preceded its recorded authorization; that stays true. | `Closed` as remediated by practice, or `Waived`. |
| `NC-03` | `G01 (v4.0.0) §5.2.3` (issue `#157`, `REC-A04-066`) replaced the author-eligibility rule cited here: any active registered platform may undertake supported operations after a Capability Preflight. Waivers `REC-A04-063` and `REC-A04-067` are `Closed`. | The authoring in `#151`, `#152` and this record happened under `G01 (v3.0.0)`, when the rule applied. `G01 (v4.1.0) §5.2.15` leaves every `R2` safeguard in force. | `Closed` because the cited clause no longer exists in that form, or `Waived` retrospectively. |
| `NC-04` | [`#150`](https://github.com/Irvantri-Standards/standards-design/pull/150) was closed unmerged on `2026-12-12` at 08:29 UTC; no change from it reached `main`. | Nothing further to remediate. | `Closed`. |
| `NC-05` | The defects were corrected by [`#155`](https://github.com/Irvantri-Standards/standards-design/pull/155) (`REC-A04-064`). `verify-full.yml` run [`48956174761`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48956174761) on `7ca8740` completed with `admit`, `check` and `evidence` all `success`, recorded as `assisted`. Behaviour tests replaced the text-matching guards. | One run only; the run is `assisted`, not an independent delegated pass. | `Closed` on the run and the tests, or `Open` until a second run or independent review. |

**Gate Verdict.** Proposed: `Pass` once the five rows above are decided and each `Closed` or `Waived` row is recorded, since every automated check passes and the `CI` runs cited in Sections 4 and 6 succeeded. `Fail` would apply only if the Approver keeps a finding `Open` past `2027-01-01`. `Pending` stays until the Approver states the verdict.

**Approver decision (`A04 (v1.3.0) §5.2.3`), `2026-12-13` 10:33 UTC.** The Approver, Hary Irfantri, inspected the dossier above and answered, in the `Claude (Code / Web)` session, for `NC-01` to `NC-05` in order: "Closed, Closed, Closed, Closed, Closed". Entered by `Claude (Code / Web)`. Each finding is `Closed` in Section 5, on the objective closure evidence in the row of the dossier above (decisions recorded and practice since for `NC-01` and `NC-02`; the superseded clause and closed waivers for `NC-03`; the unmerged `#150` for `NC-04`; `#155` and run `48956174761` for `NC-05`). The proposals in the dossier were the author's; the dispositions are the Approver's.

The Approver stated no `Gate Verdict` for this record, so Section 6 stays `Pending` and the record `Status` stays `Open`. The `NC-03` sentence in Section 5 about further authoring by this platform no longer applies, because `NC-03` is `Closed` and `G01 (v4.1.0) §5.2.3` applies.

**Gate Verdict decision, `2026-12-13` 10:42 UTC.** Asked for the verdicts of `REC-A04-062` and `REC-A04-064` (proposal: `Pass` for both), the Approver, Hary Irfantri, answered "Pass. Merge." in the `Claude (Code / Web)` session. Entered by `Claude (Code / Web)` as `Pass` for this record. All five findings are `Closed` (decision above). 

**Record Status, `2026-12-13` 10:54 UTC.** Asked whether the record `Status` should move to `Closed`, the Approver answered "Closed". Entered by `Claude (Code / Web)`: the record `Status` is `Closed`.
