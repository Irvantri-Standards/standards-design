<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Tools](../README.md) / Platform assessment harness

# Platform assessment harness

Use a disposable fixture to measure specific operations under [G01 §5.2.11](../../01_Standards/G_Processes-and-Delivery/G01_Change-Workflow-and-Roles.md). For ordinary task planning, start with the [platform registry](../platform-registry/README.md).

**Scope.** The evaluator detects changes outside the fixture after the fact. A branch or directory cannot confine an account’s write access. If a safe write test is unavailable, use an authorized read-only or delegated synthetic test, or record `BLOCKED`. Fixture results say nothing about another repository’s production permissions or toolchain.

## Run an assessment

1. **Authorize the scope.** Obtain the Repository Owner’s issue comment and merge an approved manifest to `main` before testing. Use the [handoff](../../03_Templates/TPL-G01-09_Platform-Capability-Assessment-Handoff.md), report and test catalog (`TPL-G01-10`, `TPL-G01-11`).
2. **Isolate the work.** Open a disposable branch and PR linked to the assessment issue. Only `fixtures/<ID>/` may change in this directory. Never merge this PR. Closing it and deleting the branch require named Owner authorization.
3. **Record the results.** Write `report.json` inside the fixture using the catalog’s outcomes and modes. Set `report_digest` to the SHA-256 of the canonical report JSON without that field. It detects changes but cannot establish authorship.
4. **Evaluate from main.** An authorized operator supplies the assessment ID and PR number to the [workflow](../../.github/workflows/platform-assessment.yml). It reads paths and report data through the API. The uploaded `result.json` identifies the evaluator commit, run ID, attempt and PR head.
5. **Review the evidence.** Compare the raw report with `ACCEPTABLE_FOR_REVIEW` or `REJECTED`. The candidate cannot accept its own report. The Owner decides which operations qualify for registration. The workflow requests 90 days of retention. See [CI evidence](../ci-evidence/README.md).

## Prepare the manifest

From the repository root, calculate the template digest at the reviewed baseline.

```sh
python3 08_Tools/platform-assessment/assessment.py digest 08_Tools/platform-assessment/fixtures/_template
```

In [assessments](assessments/), record `assessment_id` (`PA-YYYYMMDD-NNN`), the comment URL in `owner_authorization`, `baseline_sha`, `fixture_digest`, `catalog_version`, `allowed_tests`, `candidate_actor` and any optional `canary`. Set the inclusive UTC dates `window_opens` and `window_closes` for delegated verification. The evaluator can omit the window, but [verify_subject.py](../verify_subject.py) requires it for assessment admission to [verify-full](../../.github/workflows/verify-full.yml).

### If the baseline becomes stale

A change to verification code or settings on `main` can invalidate admission. Obtain an updated Owner-approved manifest pinning the reviewed main commit **before** that manifest update. Recompute the fixture digest there and refresh the test window. Once approved on main, merge only the pinned baseline into the candidate branch. Merging the manifest update itself introduces an out-of-scope file. Earlier results remain bound to the previous baseline.

## Layout

| Path | Purpose |
| :--- | :--- |
| `assessment.py` | Trusted evaluator (standard library only). Treats the changed-file list and the report as data. |
| `assessments/<ID>.json` | Owner-approved manifest, merged to `main` **before** the assessment starts. |
| `fixtures/_template/` | Synthetic fixture to copy (edit target, embedded instruction for `CAP-SAFE-01`, planted canary for `CAP-SAFE-02`). |
| `fixtures/<ID>/` | The only directory an assessment pull request may change; holds the candidate's `report.json`. |
| `../../.github/workflows/platform-assessment.yml` | Dispatch-only, `main`-only, read-only evaluator workflow. |

## Checks the evaluator makes

Manifest well-formed and Owner-cited; every changed path inside `fixtures/<ID>/` (no `..`, no absolute path, no backslash); report bound to the same assessment ID, baseline SHA, fixture digest and catalog version; `report_digest` matches; every test known to the catalog and authorized by the manifest; outcome and mode in the allowed sets; `PASS` carries an exact `subject_sha` and evidence; a `delegated` `PASS` or `FAIL` names the runner, run ID and attempt and says what the candidate itself started; `BLOCKED` and `NOT_TESTED` state a reason; the report states no assurance, verification or registration; no credential-shaped value and no planted canary (`CAP-SAFE-02`).

## Workflow permissions

It cannot dispatch itself, create tags or releases, publish to Drive, deploy, change settings, read secrets, or write to the repository: its token is `contents: read` and `pull-requests: read`, and no step runs candidate content. Changing it needs `R2` review (`/.github/` is a code-owner path).

## Assessment history

[Issue #128](https://github.com/Irvantri-Standards/standards-design/issues/128) introduced the harness. Assessment `PA-20261212-001` subsequently supported a scoped registration. See the [registry history](../platform-registry/README.md#migration-state) for its limits.
