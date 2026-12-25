# H01 — Verification Gates & CI

| Field | Value |
| :--- | :--- |
| **Code** | `H01` |
| **Version** | `v3.1.0` |
| **Status** | `Approved` |
| **Effective Date** | `2026-12-25` |
| **Next Review** | `2027-06-05` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Supersedes** | `None` |
| **Governs** | `TPL-H01-01`, `TPL-H01-02` |

## 1. Purpose

This standard establishes the mechanical gates that every change passes before it reaches `main` in repositories where artificial intelligence (`AI`) agents author changes. It sets the `main` ruleset and the repository settings behind it, the Required Checks that run in continuous integration (`CI`) and what they verify, the additional checks for repositories that deploy to production, how scheduled and bot-opened work reaches the same gates, and the hygiene every workflow keeps. It applies the principle of `G01` that a rule that matters is enforced by a mechanism, not by prose: the gates are configured so that a change cannot merge without passing them, whichever platform wrote it.

## 2. Scope & Applicability

### 2.1 In Scope
This standard applies to every repository under the `haryirfantri` GitHub account or any Irvantri organization in which an AI agent creates branches, commits, or pull requests. It is a core-tier standard: it applies to every such repository, including the Authoring Repository (`A01 §5.9.1`), whatever its language or toolchain. Clauses that open with "Where the repository deploys to production, …" apply only to repositories in the Deployed-App Profile (`C02`). The ruleset clauses apply as written: a repository in scope is therefore public, or private on a GitHub plan that provides rulesets.

### 2.2 Out of Scope
This standard does not govern:
* Tool versions, platform choices and repository-specific thresholds, which are recorded in each repository's profile.
* The numeric budget and timeout values, which each repository sets in its Project Profile and its workflows.
* Roles, merge authority, Risk Classes, labels, issue and pull request templates, `CODEOWNERS`, and the conditions the doc checks test (governed by `G01`).
* Deployment, Preview Deployments, the Build Manifest's content, Live Smoke, the Merge Freeze, and rollback (governed by `G02`).
* Identity models, credentials, secret scanning, untrusted input, the general pinning policy, and changes to repository settings or rulesets by agents (governed by `H02`).
* The release and publication of controlled items in Standards Design (governed by `A01`).
* Step-by-step adoption checklists, tool click-paths, and reference implementations (`A01 §2.2`).

**2.3 Conformance Date.** Repositories in scope SHALL conform to this standard from `2027-03-05`. Before that date, nonconformity with this standard is not a finding under `A04`.

## 3. Normative References

The following documents are referenced in this standard. For undated references, the latest approved edition applies.
* `A01` — Document Control & Lifecycle.
* `A04` — Compliance, Reviews & Exceptions.
* `C02` — Terminology & Controlled Vocabulary.
* `G01` — Change Workflow & Roles.
* `G02` — Release, Deploy & Rollback.
* `H02` — Agent Access & Supply-Chain Security.

## 4. Terms & Definitions

For *Repository Owner*, *Change Reviewer*, *Author*, *Automation*, *Risk Class*, *Required Check*, and *Deployed-App Profile*, refer to `C02`. For *Decision Record* and *Project Profile*, refer to `G01 §4`; for *Build Manifest*, *Live Smoke*, *Merge Freeze*, *Preview Deployment*, and *Regression Issue*, refer to `G02 §4`; for the *single-identity model*, *separate-identity model*, and *Owner Authorization*, refer to `H02 §4`. For the purposes of this standard, the following definitions apply:
* **Bundle Budget:** A maximum gzipped size, recorded in the Project Profile, for the scripts a browser loads at the initial entry or for each lazily loaded chunk of the build output (`5.5.2`).
* **E2E Check:** The Required Check, referred to as `e2e`, that runs end-to-end and automated accessibility tests (`5.5.3`); its actual name is recorded in the Project Profile.
* **Flaky Test:** A test that fails and then passes on retry against the same commit (`5.5.4`).
* **Frozen Install:** A dependency install that resolves exactly the versions in the committed lockfile and fails, rather than changing the lockfile, when they do not match the dependency manifest (`5.4.2`).
* **Incident Bypass:** A push or merge into `main` that the `main` Ruleset would otherwise block, made through the Repository Owner's account as a bypass actor, by the Repository Owner or by an agent on an Owner Authorization (`5.1.4`).
* **Incident Issue:** A GitHub issue in which the Repository Owner declares an incident and records each Incident Bypass made during it (`5.1.4`).
* **Independent Neutrality Check:** A check that a GitHub App publishes, separately from the workflows of the repository under test, after confirming the evidence of a neutrality scan for the exact head commit (`5.10.7`).
* **`main` Ruleset:** The active GitHub repository ruleset that targets the `main` branch (`5.1`).
* **Static Policy Gate:** The deterministic check, run by the check command, that reads the repository's files without running the application and enforces the repository's statically checkable rules, one check per rule (`5.4.6`).
* **Verify Check:** The Required Check, referred to as `verify`, that runs the repository's check command (`5.4`); its actual name is recorded in the Project Profile.

## 5. Requirements

### 5.1 The `main` Ruleset
**5.1.1** The repository SHALL have a `main` Ruleset with enforcement set to active that: requires a pull request before merging; blocks force pushes; restricts deletion of `main`; requires the Required Checks of `5.3.1` to pass, each with GitHub Actions as its expected source; requires the branch to be up to date with `main` before merging, or requires merging through a merge queue; and allows squash merge as the only merge method.

> **Informative Note:** The up-to-date rule re-runs the Required Checks against the latest `main`, which catches semantic conflicts between pull requests that touch different files (`G01 §5.9`). Naming GitHub Actions as the expected source stops any other integration from reporting a passing status under a Required Check's name. Squash-only merging enforces `G01 §5.6.3`.

**5.1.2** Under the separate-identity model, the `main` Ruleset SHALL require at least one approving review and review from code owners. Under the single-identity model, it MAY require no approving review.

> **Informative Note:** GitHub does not allow an account to approve its own pull request, so under the single-identity model a required approval would block every merge. There, the Repository Owner's merge stands in for the review (`G01 §5.1.4`) and `CODEOWNERS` only flags `R2` paths.

**5.1.3** The `main` Ruleset SHALL list no bypass actor other than the Repository Owner.

**5.1.4** An Incident Bypass SHALL be made only during an incident that the Repository Owner has declared in an Incident Issue opened no later than the bypass, and each Incident Bypass SHALL be recorded on that issue with the rule bypassed and the commit or pull request concerned. An agent SHALL NOT make an Incident Bypass except on an Owner Authorization that names the Incident Issue and the commit or pull request concerned (`H02 §5.8`). A Regression Issue (`G02 §5.5`) MAY serve as the Incident Issue for a bypass made during its incident.

> **Informative Note:** Only the Repository Owner's account is a bypass actor (`5.1.3`), so only under the single-identity model can an agent make an authorized Incident Bypass; under the separate-identity model the Repository Owner makes it.

> **Informative Note:** A Merge Freeze (`G02 §5.6.1`) is not itself an Incident Bypass and does not permit one: the revert pull request of `G02 §5.6.4` merges through the `main` Ruleset and its Required Checks like any other. The Production Rollback of `G02 §5.6.2` happens on the hosting platform and needs no bypass.

### 5.2 Repository Settings
**5.2.1** The repository SHALL allow squash merging as its only merge method and SHALL delete head branches automatically after merge.

**5.2.2** The default permission of the workflow token SHALL be read-only.

**5.2.3** The setting that allows GitHub Actions to create and approve pull requests SHALL be enabled only where a scheduled or event-driven workflow of the repository opens pull requests (`5.6.2`).

> **Informative Note:** The setting also lets a workflow approve a pull request. A workflow approval is not a Change Reviewer's review under `G01 §5.1.4`, and Automation never merges (`G01 §5.1.2`).

**5.2.4** The repository SHALL have dependency-update automation configured for the actions its workflows use and for each package ecosystem whose lockfile it commits, opening its updates as pull requests.

> **Example:** Dependabot configured monthly for `github-actions` and for the repository's package ecosystem. Its pull requests pass through the same Required Checks as any other change (`5.6.1`).

### 5.3 Required Checks
**5.3.1** The `main` Ruleset SHALL require the Verify Check. Where the repository deploys to production, it SHALL also require the E2E Check.

**5.3.2** Every workflow that provides a Required Check SHALL be triggered by every pull request into `main`, with no `paths` or `paths-ignore` filter on its pull-request trigger. Where the repository merges through a merge queue, it SHALL also be triggered by merge-group events.

**5.3.3** A Required Check job that skips its work for some pull requests SHALL decide this within the job, from whether the pull request changes a relevant file, and when it skips SHALL pass and state in its log that the work was skipped.

> **Informative Note:** A required workflow skipped by a path filter never reports, and the pull request waits for it indefinitely. `TPL-H01-01` shows the in-job detection. For a Required Check other than the Verify Check, a path filter on the push trigger is allowed, and is kept in step with the in-job list of relevant paths; the Verify Check runs on every push to `main` (`5.4.1`).

**5.3.4** In addition to the fields required by `G01 §5.8.4`, the Project Profile SHALL record the name of each Required Check; for type checking and for linting, the tool the check command runs or `none` with its reason; and the paths that hold vendored third-party content, or `none`.

### 5.4 Verify Check
**5.4.1** The Verify Check SHALL run on every pull request into `main` and on every push to `main`, and SHALL run the check command recorded in the Project Profile (`G01 §5.8.4`), after the Frozen Install of `5.4.2`. The check command SHALL fail when any check of `5.4.3`–`5.4.7` fails.

> **Informative Note:** One command run both locally (`G01 §5.5.4`) and in `CI` means that a change which passes on the Author's machine passes the same checks in `CI`.

**5.4.2** For each package ecosystem whose dependencies the repository installs, the repository SHALL use exactly one package manager, pinned to an exact version in a committed file. Every `CI` install of that ecosystem's dependencies, including the Verify Check's, SHALL be a Frozen Install from the lockfile committed in the repository, using the pinned version. The Verify Check SHALL fail when a lockfile of a different package manager for the same ecosystem is present outside the vendored paths recorded in the Project Profile (`5.3.4`).

> **Informative Note:** This clause is written for any toolchain and for repositories that use several ecosystems. A JavaScript repository pins its package manager in the manifest's package-manager field and commits that manager's lockfile. A Python repository pins its installer, for example the pip or uv version fixed in a committed requirements or tool-version file, and commits a lockfile: a requirements file that pins every direct and transitive dependency exactly with hashes, or the lockfile of the pinned tool. Lockfiles inside vendored third-party content, such as a copied skill, belong to that content, not to the repository. The foreign-lockfile rejection enforces the lockfile part of `G01 §5.6.2`.

**5.4.3** The check command SHALL run a type checker and a linter, each where the repository's language provides one, as recorded under `5.3.4`.

**5.4.4** The check command SHALL run the repository's automated tests other than end-to-end tests.

**5.4.5** Where the repository has a build step, the check command SHALL run the build.

**5.4.6** The check command SHALL run a Static Policy Gate that fails when:
1. For any package ecosystem of `5.4.2`, the package-manager version is not pinned exactly in a committed file, or a `CI` step that installs that package manager states a version of its own instead of reading the pin.
2. Where the repository deploys to production, the deploy tool is not pinned to an exact version as `G02 §5.1.3` requires.
3. A project rule (`G01 §5.8.3`) whose `Enforced by` cell names the Static Policy Gate, or a check within it, is broken. The failure message SHALL name the rule.
4. Neutrality verification in enforcing mode meets a failure condition in `5.10.5`.

> **Informative Note:** Item 1 makes `CI` use the same package-manager version as the Authors. Item 2 is the `CI` check behind the deploy-tool pin of `G02 §5.1.3`.

**5.4.7** The check command SHALL run the doc checks of `G01 §5.8.9`.

**5.4.8** A project rule that can be verified by reading the repository's files, without running the application, SHOULD be enforced by the Static Policy Gate rather than by `review`. Each check in the Static Policy Gate SHOULD have a test that breaks its rule and confirms that the check fails.

### 5.5 Deployed-App Checks
**5.5.1** Where the repository deploys to production, the build run by the Verify Check SHALL emit a Build Manifest (`G02 §5.3.1`), and the Verify Check SHALL fail when the Build Manifest is missing or lacks a field required by `G02 §5.3.1`.

**5.5.2** Where the repository deploys to production and its build output includes scripts that browsers load, the Project Profile SHALL record a Bundle Budget for the total of the scripts and preloads that the entry document loads and a Bundle Budget for each lazily loaded chunk, and the Verify Check SHALL fail when the gzipped build output exceeds either.

> **Informative Note:** Explicit numbers make growth visible in the pull request that causes it. Choosing the numbers is a project decision (`2.2`).

**5.5.3** Where the repository deploys to production, the E2E Check SHALL run the repository's end-to-end tests against the pull request's Preview Deployment (`G02 §5.2`) or against a production build of the pull request's head commit served locally, and, where the interface is rendered in a browser, SHALL run automated accessibility checks on the pages the tests visit.

> **Example:** Playwright tests with axe-core accessibility scans against the preview address.

> **Informative Note:** Automated accessibility checks find only some accessibility failures, which is why `5.8.1` adds a manual spot check.

**5.5.4** Where the repository deploys to production, the E2E Check SHALL retry a failed test once and no more than once. For each Flaky Test, a GitHub issue naming the test SHALL be open by the time the pull request whose run revealed it merges.

> **Informative Note:** One retry absorbs a transient failure without hiding a real one. The issue keeps the flakiness visible until it is fixed, instead of letting retries mask it.

### 5.6 Scheduled and Bot-Opened Work
**5.6.1** Any job that does not run on pull requests into `main`, such as a job triggered only by a schedule or another event, SHALL NOT be a Required Check.

> **Example:** Dependency updates, upstream syncs, full security audits, and full accessibility audits run on a schedule or on demand, not as Required Checks.

> **Informative Note:** A scheduled job reports through the pull request or issue it opens. As a Required Check it would block unrelated pull requests whenever an upstream source changed.

**5.6.2** A scheduled or event-driven job that commits changes to files of the repository SHALL do so only by opening or updating a pull request into `main`.

> **Informative Note:** Such a pull request carries a Risk Class label (`G01 §5.3.1`). A job that only creates a tag, a release, or an issue commits no file change and is outside this clause; for example, the Authoring Repository's register tag (`A01 §5.9`).

**5.6.3** A workflow that pushes a branch or opens a pull request using the workflow's built-in token SHALL then start, by manual dispatch on that branch, every workflow that provides a Required Check. Every workflow that provides a Required Check SHALL accept manual dispatch.

> **Informative Note:** Pushes and pull requests made with the built-in token do not trigger pull-request workflows, so the Required Checks would never report and the pull request could not merge. Runs started by manual dispatch attach to the branch's head commit, where the pull request reads them. `TPL-H01-02` implements this step.

### 5.7 Workflow Hygiene
**5.7.1** Every workflow SHALL declare top-level `permissions` that grant no scope other than read access to contents. A job that needs more SHALL declare its own `permissions`, granting only the scopes it uses.

**5.7.2** Every action or reusable workflow that a workflow uses from another repository SHALL be referenced by a full-length commit SHA, with the version it corresponds to in a comment on the same line.

> **Informative Note:** A tag can be moved to different code after review; a commit SHA cannot. This clause applies the pinning policy of `H02` to workflows; the version comment lets dependency-update automation (`5.2.4`) and reviewers read what is pinned.

**5.7.3** Every workflow job that runs steps SHALL declare a job timeout. The Live Smoke job's timeout and concurrency are set by `G02 §5.4.4`.

**5.7.4** No workflow SHALL expose a secret or a write-scoped token to code from a pull request opened from a fork. A workflow triggered by the `pull_request_target` or `workflow_run` event SHALL NOT check out, build, or run a fork pull request's code, and, where the repository offers that setting, the setting that sends secrets to workflows from fork pull requests SHALL be off.

**5.7.5** A workflow whose newer run makes an older in-progress run of the same branch pointless SHOULD declare a concurrency group that cancels the older run.

### 5.8 Manual Checks & Check Design
**5.8.1** Where the repository deploys to production, every `R1` or `R2` pull request that changes the user interface SHALL record in its body the result of a manual keyboard and screen-reader spot check on its Preview Deployment or on a locally served production build.

**5.8.2** A check SHOULD verify a rule completely rather than match text that only some instances carry, and SHOULD NOT repeat a check that the compiler or type checker already makes.

> **Example:** A global `:focus-visible` style together with an end-to-end keyboard walk covers visible focus completely; searching each `<button>` for a focus class does not.

### 5.9 File Maintainability

**5.9.1** Repositories SHALL compare physical lines and Git blob bytes for changed authored text against the pull request base. Count a final unterminated line. Use the higher severity across both measurements. The thresholds below are advisory. The existing `AGENTS.md` limit remains binding under `G01 §5.8.1`.

| File role | Preferred lines | Review above |
| :--- | ---: | ---: |
| Agent instructions | 100 | 150 |
| README | 150 | 250 |
| Register | 250 | 400 |
| Normative standard | 400 | 600 |
| Master specification | 600 | 1,000 |
| Architecture or design guide | 300 | 500 |
| Source module | 300 | 500 |
| UI component | 250 | 400 |
| Test | 500 | 800 |

**5.9.2** Report a warning from 30,000 bytes, a review finding from 60,000 bytes and a critical finding above 100,000 bytes. A line count above the preferred value triggers a warning. A line count above the review value triggers review. Apply byte thresholds to unclassified authored text. Document exclusions for binary, generated, vendored and immutable evidence files. Report generated sizes separately.

**5.9.3** Inventory existing review and critical findings when adopting this check. Preserve the comparison across renames and retire resolved excesses. Review touched files with excessive size. Record a rationale, owner and follow-up in the pull request for critical files. A recorded rationale may cover mandatory register maintenance. Show missing comparison data in check output. Keep advisory findings separate from existing required checks and preserve coherent specifications and historical evidence.

### 5.10 Platform Neutrality Verification

**5.10.1** The Verify Check (`5.4.1`) SHALL run the organization-approved neutrality policy within the Static Policy Gate (`5.4.6`) for every repository in scope. The repository SHALL pin the checker and policy to immutable revisions and supply a machine-readable profile containing the policy version, mode, environment and path mappings, dependency decisions and waiver references (`G01 §5.12`). Verify SHALL select the mode under `5.10.2` from an independently approved, immutable policy revision outside the proposed change before reading the proposed profile. The profile declares the expected mode for comparison only. Verify SHALL treat a mode mismatch as an invalid profile and retain the trusted mode even if the profile is absent or invalid. A change under test SHALL NOT authorize its own exclusion, policy downgrade or mode change.

**5.10.2** Before the Conformance Date (`2.3`), pilots MAY run in report-only mode. In that mode Verify SHALL report findings and incomplete scans separately without changing existing gate outcomes. Verify SHALL mark a pilot incomplete for an invalid or expired waiver, missing or invalid profile, unsupported policy version, incomplete required coverage, absent report or checker error. If the checker cannot report, Verify SHALL record the failed stage independently. A completed scan with an unwaived blocking finding SHALL report the finding without marking the scan incomplete solely for that reason. From the Conformance Date the mode SHALL be enforcing unless covered by an applicable `A04 §5.4` waiver. A pilot report SHALL NOT serve as a conformance pass.

**5.10.3** The checker SHALL inventory tracked paths, count scanned and excluded paths with a reason for each exclusion, and apply content checks to shared instructions and implementation checks to shared code, build commands and configuration. It SHALL classify confirmed undeclared mandatory host configuration, fixed machine paths in shared commands, out-of-bound host imports and missing declared contract tests as blocking findings. A name match alone SHALL be advisory. Questions of meaning or dependency scope SHALL be routed to review under `G01 §5.12.8`.

**5.10.4** Each run SHALL emit a machine-readable report with the exact subject commit, policy and checker revisions, mode, environment, coverage counts, completion state and decision. Each finding SHALL include a rule identifier, path, location, severity, disposition and evidence reference. Reports SHALL omit credentials and restricted evidence. Each waived finding SHALL cite a verified approval matching the rule, repository, path, operation and validity interval.

**5.10.5** In enforcing mode the Verify Check SHALL fail on an unwaived blocking finding, invalid or expired waiver, missing or invalid profile, unsupported policy version, incomplete required coverage, absent report or checker error. A baseline SHALL NOT suppress a finding. Failure evidence SHALL identify the failed rule or execution stage. A valid waiver affects only its recorded scope.

**5.10.6** Each deterministic blocking rule SHALL have a failing fixture and a permitted control. Regression tests SHALL exercise every failure condition in `5.10.5` under both modes, including profile deletion, mode mismatch, failed execution, incomplete coverage, waiver scope and expiry. Pilot tests SHALL preserve both passing and failing outcomes of existing checks. Each claimed environment SHALL run its applicable contract tests against the subject commit, including relocated paths and missing optional capabilities where applicable. A single runner result SHALL NOT establish support for another environment.

**5.10.7** A repository MAY meet the enforcement required by `5.10.1` and `5.10.5` through an Independent Neutrality Check. The duties that `5.10.1`, `5.10.2` and `5.10.5` place on the Verify Check then apply to the approved scan workflow and that check together. Where a repository uses it:

1. A ruleset that targets `main` SHALL require the check, with the publishing GitHub App as its expected source. The check SHALL be additional to the Required Checks of `5.3.1` and SHALL NOT replace any of them. The Project Profile SHALL record the check's name and App.
2. The App's code, revision pins and trusted mode SHALL be held where the change under test cannot alter them.
3. In enforcing mode the App SHALL conclude the check as success only when the approved workflow ran at its pinned revision on the exact head commit, that run finished successfully, and its complete report shows no unwaived blocking finding. In every other case the App SHALL conclude the check as failure or leave it missing. It SHALL NOT conclude the check as neutral or skipped.
4. The check MAY be required by a ruleset of its own. Only the Repository Owner SHALL disable that ruleset, and only during an incident declared in an Incident Issue opened no later than the change. The Incident Issue SHALL list each pull request merged while the ruleset is disabled. When the App reports again, the Repository Owner SHALL enable the ruleset, and a complete scan SHALL confirm that `main` holds no unwaived blocking finding.

> **Informative Note:** A pull request can edit the workflows it runs, so a scan that lives only in those workflows can be removed by the change it should test. An App outside the repository notices the missing evidence. GitHub accepts a neutral or skipped conclusion as passing for a required check, and blocks the merge while a required check is missing. A ruleset of its own lets the Repository Owner suspend this one check during an outage while the `main` Ruleset stays active.

## 6. Conformance & Verification

From the Conformance Date (`2.3`), a repository conforms to `H01` if and only if all of the following objective checks pass. A repository outside the Deployed-App Profile records the E2E Check of `5.3.1`, item 2 of `5.4.6`, `5.5`, and `5.8.1` as `N/A` in its Conformance block (`G01 §5.8.5`).

| Check ID | Verification Criterion | Method |
| :--- | :--- | :--- |
| `H01-C1` | An active `main` Ruleset requires a pull request, blocks force pushes and deletion, requires the Required Checks from GitHub Actions, requires an up-to-date branch or a merge queue, and allows squash merge only (`5.1.1`); under the separate-identity model it requires an approving review and code-owner review (`5.1.2`). | Ruleset audit |
| `H01-C2` | The Repository Owner is the only bypass actor (`5.1.3`); every bypass in the ruleset's bypass history was made by the Repository Owner, or by an agent with an Owner Authorization recorded on the Incident Issue before the bypass (`H02 §5.8.3`), and has an entry on an Incident Issue that the Repository Owner opened no later than the bypass, naming the rule bypassed and the commit or pull request (`5.1.4`). | Ruleset audit, PR sample |
| `H01-C3` | Squash is the only merge method and head branches are deleted on merge (`5.2.1`); the default workflow token is read-only (`5.2.2`); Actions may create and approve pull requests only where a workflow opens them (`5.2.3`); and dependency-update automation covers workflow actions and every committed lockfile's ecosystem (`5.2.4`). | Repository audit |
| `H01-C4` | The ruleset requires the Verify Check and, in the Deployed-App Profile, the E2E Check (`5.3.1`); their workflows run on every pull request into `main` without path filters, and on merge-group events where a merge queue is used (`5.3.2`); jobs that skip their work decide in the job and pass with a logged skip (`5.3.3`); and the profile records each Required Check name, the type-check and lint tools or `none` with reasons, and the vendored paths or `none` (`5.3.4`). | Ruleset audit, Repository audit, Profile review |
| `H01-C5` | The Verify Check ran on every sampled pull request and push to `main`, running the profile check command after a Frozen Install and failing on any failed check (`5.4.1`); each installed ecosystem uses one package manager pinned exactly in a committed file, every `CI` install is a Frozen Install with that version, and the Verify Check fails on a same-ecosystem foreign lockfile outside the vendored paths (`5.4.2`); and the check command runs the recorded type checker and linter, the non-end-to-end tests, the build where one exists, and the doc checks (`5.4.3`–`5.4.5`, `5.4.7`). | CI log review, Repository audit |
| `H01-C6` | The Static Policy Gate fails on an inexact package-manager pin for any ecosystem or a `CI` step that states its own version, on an inexact deploy-tool pin in the Deployed-App Profile, and on a broken project rule that names it, with a message naming the rule (`5.4.6`). | Repository audit, CI log review |
| `H01-C7` | In the Deployed-App Profile: the Verify Check fails without a complete Build Manifest (`5.5.1`); the profile records both Bundle Budgets and the Verify Check enforces them gzipped (`5.5.2`); the E2E Check tests a Preview Deployment or locally served production build with automated accessibility checks (`5.5.3`); and it retries once, with an issue open for each Flaky Test by merge (`5.5.4`). | CI log review, Profile review, PR sample |
| `H01-C8` | Every Required Check runs on pull requests into `main`, and no job that does not is required (`5.6.1`); scheduled or event-driven jobs commit file changes only through pull requests into `main` (`5.6.2`); and every workflow that opens pull requests with the built-in token dispatches the Required Check workflows, which accept manual dispatch (`5.6.3`). | Repository audit, CI log review |
| `H01-C9` | Every workflow sets top-level `permissions` granting at most contents read and widens them only per job (`5.7.1`); every external action and reusable workflow is pinned to a full commit SHA with a version comment (`5.7.2`); every job that runs steps declares a timeout (`5.7.3`); and no workflow exposes secrets or write tokens to fork code, with the fork-secrets setting off where offered (`5.7.4`). | Repository audit |
| `H01-C10` | In the Deployed-App Profile, every sampled `R1` or `R2` pull request that changes the user interface records a manual keyboard and screen-reader spot check (`5.8.1`). | PR sample |
| `H01-C11` | Verify uses pinned checker and policy revisions, records their identities and selects the trusted mode before reading the proposed profile. Deleting the profile or changing its mode produces an incomplete pilot or a failed enforcing check, according to that trusted mode. Proposed changes cannot disable checks. Pilot evidence is identified separately (`5.10.1`–`5.10.2`). | Workflow and policy review |
| `H01-C12` | Inventory reconciles to the subject tree and each exclusion, finding and waiver is traceable. Name-only matches are advisory (`5.10.3`–`5.10.4`). | Report and source comparison |
| `H01-C13` | Negative fixtures demonstrate every failure condition in enforcing mode and no new blocks in pilot mode. Each rule has a permitted control and each supported environment supplies applicable test evidence (`5.10.5`–`5.10.6`). | Regression and environment results |
| `H01-C14` | Where `5.10.7` is used: a ruleset that targets `main` requires the check from the recorded App, and the Required Checks of `5.3.1` remain required; the App's code, pins and mode are held outside the change under test; recorded tests show that a removed scan, an incomplete scan, an unwaived blocking finding, a cancelled run and a missing check each block a merge; and each period in which the ruleset was disabled has an Incident Issue that lists the pull requests merged and the scan that followed (`5.10.7`). | Ruleset audit, Regression results |

Exceptions to any requirement in this standard require a formal, time-boxed waiver approved and logged in accordance with `A04`.

## 7. Linked Artifacts

| Code | Artifact | File | Pinned Version | Status | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TPL-H01-01` | CI Workflow Skeletons | `03_Templates/TPL-H01-01_CI-Workflow.yml` | `H01 (v3.0)` | `Approved` | Saved as `.github/workflows/ci.yml` (Verify Check) and `.github/workflows/e2e.yml` (E2E Check with in-job change detection) (`5.3`–`5.5`) |
| `TPL-H01-02` | Scheduled Sync Job | `03_Templates/TPL-H01-02_Scheduled-Sync-Job.yml` | `H01 (v3.0)` | `Approved` | Job fragment that opens or updates a sync pull request and dispatches the Required Checks (`5.6.2`, `5.6.3`) |

## 8. Revision History

| Version | Date | Type | Summary of Changes | Approver |
| :--- | :--- | :--- | :--- | :--- |
| `v3.1.0` | `2026-12-25` | Minor | Add §5.10.7 and `H01-C14`: a repository may enforce neutrality through an Independent Neutrality Check published by a GitHub App, in addition to its Required Checks (issue `#419`) | Hary Irfantri |
| `v3.0.0` | `2026-12-22` | Major | Define staged neutrality verification, regression evidence and failure handling (#296) | Hary Irfantri |
| `v2.1.0` | `2026-12-20` | Minor | Define advisory file maintainability thresholds and review. | Hary Irfantri |
| `v2.0.0` | `2026-12-05` | Major | Owner Authorization (issue `#64`): an agent may make an Incident Bypass on an Owner Authorization naming the Incident Issue and the commit or pull request concerned (`5.1.4`); the Incident Bypass term and `H01-C2` updated; templates re-pinned to `v2.0`. | Hary Irfantri |
| `v1.0.0` | `2026-12-05` | Major | Initial approved baseline of `H01` (Verification Gates & CI), the first standard of Series `H`: the `main` Ruleset with the Incident Bypass, repository settings, Required Checks that always report, the toolchain-neutral Verify Check with Frozen Install, Static Policy Gate, and doc checks, deployed-app Build Manifest, Bundle Budget, and E2E checks, scheduled and bot-opened work, workflow hygiene, and manual UI checks, ported from Parts A7, A8, C6, C11, and C13 of the standalone Multi-Platform AI-Assisted Development Standard (v2.1). | Hary Irfantri |
| `v0.1.0` | `2026-12-05` | Pre-Release | Initial draft porting the enforcement and `CI` rules of the standalone development standard into `A01` anatomy, with checks `H01-C1`–`H01-C10` and templates `TPL-H01-01`–`TPL-H01-02`. | Hary Irfantri |
