# REC-A04-064 — Exact SHA Verification Trust Boundary Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-064` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-12` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A04 (v1.3.0)`, `G01 (v3.0.0)`, `H01 (v2.0.0)`, `H02 (v2.0.0)`, `Library-Index.md (v2.5.21)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

Pre-Release Gate (`A04 (v1.3.0) §5.1.5`) for the first change under issue `#146` made under waiver `REC-A04-063` (expires `2026-12-31`): the correction of `verify-full.yml`.

| Item | Change |
| :--- | :--- |
| `.github/workflows/verify-full.yml` | Separate admit, check and evidence jobs; exact Python and Node versions |
| `tools/verify_subject.py` | New: refuses subjects that change what `make check` executes |
| `tools/ci_evidence.py` | Optional subject SHA and dispatch attribution |
| `tools/tests/test_verify_full_workflow.py` | Behaviour tests replace most text checks |
| `tools/ci-evidence/README.md` | Describes the change |

## 2. Decisions (`G01 §5.7.3`)

1. A subject differs from `main` in library content and assessment data alone, and is either merged into `main` or covered by an approved assessment manifest that authorizes `CAP-EXEC-02`, within its fixture directory. Executable changes are verified separately (`tools/ci-evidence/README.md`).
2. Evidence is built in a separate job from `main`. It records the actual `make check` exit code, and a `pass` also needs a successful check job and a report naming the subject.
3. Every run is recorded as `assisted`. With one shared identity, the GitHub actor cannot show which platform started a run, so no delegated pass is claimed.
4. The raw artifact is downloaded by ID with digest verification. The manifest names the uploaded evidence artifact; its ID and digest go to the run summary, since a file cannot contain its own artifact digest.
5. `GITHUB_SHA` and `GITHUB_REF` are removed from the `make check` process so the report names the subject.

## 3. Evidence

Local, Windows, Python `3.12.10` and Node `26`, not a pinned `make check`: 239 unit tests run, 238 passed; `test_uncited_current_citation_only_and_stale` fails here, as it did before this change, and passes in `CI`. `ruff` and `mypy` passed and the workflow parsed as YAML. The evidence step's script was run locally with stand-in run values for exit codes `0`, `2` and none. The workflow itself has **not been run**: it dispatches only from `main`.

Self-re-review (`G01 §5.5.9`), one pass by the author: the existing manifest `PA-20261212-001` cannot admit a current subject because verification files changed after its baseline, so a qualification run needs a new manifest.

## 4. Open Items for `#146`

* Demonstrate a complete run on an approved subject after merge. *Update `2026-12-13` (issue `#214`):* run [`48956174761`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48956174761) on `7ca8740` (the merge of `#155`, this record's change) completed with `admit`, `check` and `evidence` all `success`, recorded as `assisted`. Whether that satisfies this item, and the Gate Verdict, is the Approver's decision.
* `CAP-EXEC-02` delegated stays unclaimed until runs can be attributed to a candidate and a candidate-started trigger is decided.
* Reconcile the `full` mode claim of `library-checks`, and clarify `G01 §5.5.4`.
* Manifests have no expiry field, so admission does not enforce the assessment window. It also does not check the fixture digest.
* An assessment branch is refused once `main` changes verification files after its baseline.

## 5. Findings

The defects this change corrects are recorded as `NC-05` in `REC-A04-062`. This record raises no new finding.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass` (Approver, 2026-12-13 10:42 UTC; see the decision below; no independent review took place, and one successful run of the workflow is cited in Section 4).
* **Automated Check:** the `library-checks` run [`48955036116`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48955036116) on commit `cab0e6b` completed with `success` (`A04 §5.1.7`).
* **Approver:** Hary Irfantri

### Closure dossier (prepared `2026-12-13` for Approver inspection, issue `#220`; not an Approver decision)

Prepared by `Claude (Code / Web)`. No `Gate Verdict` or record `Status` has been changed by it.

| Item | Objective evidence | Limit |
| :--- | :--- | :--- |
| Correction of `verify-full.yml` (`NC-05` in `REC-A04-062`) | [`#155`](https://github.com/Irvantri-Standards/standards-design/pull/155) merged `2026-12-12` at 09:09 UTC; `library-checks` run [`48955036116`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48955036116) passed; `verify-full.yml` run [`48956174761`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48956174761) passed with `admit`, `check` and `evidence` all `success`. | One run, `assisted`; no independent review (the Section 4 open items still stand). |
| Open items in Section 4 | Delegated `CAP-EXEC-02`, manifest expiry, fixture digest and the `full` mode claim of `library-checks` remain open by design. | They are follow-ups for `#146`, not conditions of this gate. |

**Gate Verdict.** Proposed: `Pass` for the corrected workflow as released, with the Section 4 items carried as open follow-ups; or `Pending` while the Approver wants an independent review. The Approver decides. The record `Status` can move to `Closed` when its verdict and the findings it relies on (`REC-A04-062`) are decided.

**Update `2026-12-13`.** The Approver closed `NC-05`, the finding this change corrects, in `REC-A04-062` (decision recorded there, 10:33 UTC). The Approver stated no `Gate Verdict` for this record, so Section 6 stays `Pending`.

**Gate Verdict decision, `2026-12-13` 10:42 UTC.** Asked for the verdicts of `REC-A04-062` and `REC-A04-064` (proposal: `Pass` for both), the Approver, Hary Irfantri, answered "Pass. Merge." in the `Claude (Code / Web)` session. Entered by `Claude (Code / Web)` as `Pass` for this record. The Section 4 items remain open follow-ups for `#146`. 

**Record Status, `2026-12-13` 10:54 UTC.** Asked whether the record `Status` should move to `Closed`, the Approver answered "Closed". Entered by `Claude (Code / Web)`: the record `Status` is `Closed`.
