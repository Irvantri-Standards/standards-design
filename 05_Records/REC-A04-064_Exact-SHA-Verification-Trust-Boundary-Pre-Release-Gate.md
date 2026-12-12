# REC-A04-064 — Exact SHA Verification Trust Boundary Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-064` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-12` |
| **Status** | `Open` |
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

1. A subject is admitted only if it is on a branch of this repository and differs from `main` in library content and assessment data alone. Changes to tools, workflows, the `Makefile` or dependencies cannot be verified by this runner.
2. Evidence is built in a separate job from `main`. The result comes from the check job's status, so the recorded exit code is `0` or `1`, not the raw `make` code.
3. `GITHUB_SHA` and `GITHUB_REF` are removed from the `make check` process so the report names the subject.

## 3. Evidence

Local, Windows, not a pinned `make check`: the new and `ci_evidence` tests (33) passed, `ruff` and `mypy` passed, the workflow parsed as YAML. The workflow itself has **not been run**: it dispatches only from `main`.

## 4. Open Items for `#146`

* Demonstrate a complete run on an approved subject after merge.
* Decide whether a candidate-started trigger is added; dispatch-only leaves delegated `CAP-EXEC-02` blocked for platforms that cannot dispatch.
* Reconcile the `full` mode claim of `library-checks`, and clarify `G01 §5.5.4`.
* Admission does not require an approved pull request: any branch of this repository qualifies.

## 5. Findings

The defects this change corrects are recorded as `NC-05` in `REC-A04-062`. This record raises no new finding.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pending` (no run of the workflow, no independent review).
* **Automated Check:** the `library-checks` run [`48955036116`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48955036116) on commit `cab0e6b` completed with `success` (`A04 §5.1.7`).
* **Approver:** Hary Irfantri
