# G02 — Release, Deploy & Rollback

| Field | Value |
| :--- | :--- |
| **Code** | `G02` |
| **Version** | `v2.0.1` |
| **Status** | `Approved` |
| **Effective Date** | `2026-12-24` |
| **Next Review** | `2027-06-05` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Supersedes** | `None` |
| **Governs** | `TPL-G02-01`, `TPL-G02-02`, `TPL-G02-03` |

## 1. Purpose

This standard establishes how a repository whose `main` branch deploys automatically to production releases a change, confirms that the change works in production, and recovers when it does not. It sets where deploys come from, what every build reports about itself, how the live smoke test finds and tests the exact deployed commit, how a failure is reported, and the incident sequence that follows: merge freeze, rollback by the Repository Owner, verification, revert, and fix forward. It applies the principle of `G01` that humans own decisions and Automation reports: Automation deploys, tests, and opens the regression issue, while the rollback of production is a human decision.

## 2. Scope & Applicability

### 2.1 In Scope
This standard applies to every repository under the `haryirfantri` GitHub account or any Irvantri organization in which an AI agent creates branches, commits, or pull requests. The whole standard is the deployed-app profile: every clause in Section 5 applies only to repositories in the Deployed-App Profile (`C02`) and is read as opening with "Where the repository deploys to production, …". A repository outside the profile marks `G02` `N/A` in its Conformance block (`G01 §5.8.5`) with its reason and needs no waiver. The Authoring Repository (`A01 §5.9.1`) does not deploy: its release, a merge into `main` with the matching register tag, is governed by `A01 §5.9`, not by this standard.

### 2.2 Out of Scope
This standard does not govern:
* Tool versions, platform choices and repository-specific thresholds, which are recorded in each repository's profile.
* Roles, Risk Classes, the issue-to-merge workflow, Decision Records, and the manual preview check of `R2` pull requests (governed by `G01`).
* Rulesets, Required Checks, end-to-end testing of pull requests, the ruleset bypass during a declared incident, and general workflow hygiene such as permissions, action pinning, timeouts, and concurrency (governed by `H01`).
* Agent identities, credential storage and expiry, and the general pinning of tools (governed by `H02`).
* The release and publication of controlled items in Standards Design (governed by `A01`).
* Step-by-step deploy-platform commands, dashboard click-paths, and reference implementations (`A01 §2.2`), which belong in each repository's Rollback Runbook and in templates.

**2.3 Conformance Date.** Repositories in scope SHALL conform to this standard from `2027-03-05`. Before that date, nonconformity with this standard is not a finding under `A04`.

## 3. Normative References

The following documents are referenced in this standard. For undated references, the latest approved edition applies.
* `A01` — Document Control & Lifecycle.
* `A04` — Compliance, Reviews & Exceptions.
* `C02` — Terminology & Controlled Vocabulary.
* `G01` — Change Workflow & Roles.
* `H01` — Verification Gates & CI.
* `H02` — Agent Access & Supply-Chain Security.

## 4. Terms & Definitions

For *Repository Owner*, *Change Reviewer*, *Author*, *Automation*, *Risk Class*, *Required Check*, and *Deployed-App Profile*, refer to `C02`. For *Decision Record* and *Project Profile*, refer to `G01 §4`; for *Owner Authorization*, refer to `H02 §4`. For the purposes of this standard, the following definitions apply:
* **Build Manifest:** A JSON file published with every build at a fixed path, recording at least the full commit SHA built (`sha`), the branch it was built from (`branch`), and the build time (`builtAt`) (`5.3`).
* **Live Smoke:** The workflow job that, after a push to `main`, waits until production serves the pushed commit and then runs the repository's smoke tests against production (`5.4`).
* **Merge Freeze:** The period, from the opening of a Regression Issue until its revert pull request merges, during which no other pull request merges into `main` (`5.6.1`).
* **Preview Deployment:** A deployment of a pull request's head commit at its own address, separate from production (`5.2`).
* **Production Paths:** The repository paths recorded in the Project Profile whose change can alter what production serves (`5.1.4`).
* **Production Rollback:** Restoring production, on the hosting platform, to an earlier deployment without a new build from `main` (`5.6.2`).
* **Regression Issue:** A GitHub issue labeled `regression` that reports a failed Live Smoke on `main` (`5.5`).
* **Rollback Runbook:** The repository file, based on `TPL-G02-03`, that gives the exact steps of the incident sequence and lists what a Production Rollback cannot undo (`5.7`).

## 5. Requirements

### 5.1 Deploy Source
**5.1.1** Production SHALL be deployed automatically from `main`, and only from `main`, except by a Production Rollback under `5.6.2` or `5.8`.

**5.1.2** The deploy configuration SHALL be committed in the repository. A deploy setting that the deploy platform accepts from a configuration file SHALL be set in the committed configuration and SHALL NOT exist only in the platform's dashboard. Where the platform accepts a runtime compatibility date or runtime version, the configuration SHALL fix it to a stated value.

> **Informative Note:** A dashboard-only setting cannot be reviewed, reverted, or reproduced, and changes without a pull request. The deploy configuration is an `R2` path (`G01 §5.3.2`), so every change to it is reviewed by the Repository Owner.

> **Example:** A Cloudflare Workers project commits `wrangler.jsonc` with a fixed `compatibility_date` and its preview settings.

**5.1.3** A deploy tool run from the repository SHALL be pinned to an exact version in the repository's committed dependency manifest, and SHALL appear with that version in the Project Profile's list of pinned tools (`G01 §5.8.4`).

> **Informative Note:** `H02` sets the general pinning policy; this clause names the deploy tool because an unpinned deploy tool can change what production receives without any change in the repository. For example, a project pins `wrangler` exactly in `package.json`.

**5.1.4** In addition to the fields required by `G01 §5.8.4`, the Project Profile SHALL record: the production address; the Build Manifest path; the Production Paths; the Live Smoke workflow file; the smoke wait timeout (`5.4.2`); and the Live Smoke job timeout (`5.4.4`).

### 5.2 Previews
**5.2.1** The repository SHOULD build a Preview Deployment of every pull request that changes a Production Path, from the pull request's head commit, with its settings in the committed deploy configuration (`5.1.2`).

**5.2.2** A Preview Deployment SHALL publish its own Build Manifest (`5.3`), recording the pull request's head commit.

> **Informative Note:** A preview lets the Change Reviewer and the end-to-end checks of `H01` exercise the exact change on the deploy platform before it reaches production.

### 5.3 Build Manifest
**5.3.1** Every build deployed to production SHALL publish a Build Manifest at the path recorded in the Project Profile, containing at least `sha` (the full commit SHA built), `branch`, and `builtAt` (an ISO 8601 date-time in `UTC` or with a time-zone offset), with values taken from the build itself.

**5.3.2** The Build Manifest SHALL be readable without any credential and SHALL NOT contain a secret or a credential.

> **Informative Note:** The Build Manifest lets Live Smoke confirm which commit production serves without asking the deploy platform, so the smoke job needs no deploy-platform credential.

### 5.4 Live Smoke
**5.4.1** The repository SHALL contain a Live Smoke workflow that runs on every push to `main` that changes a Production Path. A push to `main` that changes no Production Path MAY skip Live Smoke. Live Smoke MAY also be started manually, with an option to skip the wait of `5.4.2`.

> **Example:** A commit that changes only documentation can skip Live Smoke because it cannot change what production serves.

**5.4.2** In a run started by a push to `main`, Live Smoke SHALL, before running any smoke test, poll the production Build Manifest, with every request bypassing caches, until its `sha` equals the pushed commit. Live Smoke SHALL fail if that commit is not served within the smoke wait timeout recorded in the Project Profile.

> **Informative Note:** `TPL-G02-01` implements the wait. Without it, the smoke tests can pass against the previous deployment and report a change as working before it is live. A no-cache request header together with a unique query string defeats caches between the job and production.

**5.4.3** In such a run, once production serves the pushed commit, Live Smoke SHALL run the repository's smoke tests against the production address.

**5.4.4** The Live Smoke job SHALL belong to a concurrency group that cancels an older in-progress Live Smoke run when a newer one starts, and SHALL declare a job timeout equal to the value recorded in the Project Profile.

> **Informative Note:** A newer push makes the older wait pointless, because the older commit will never be served. `H01` governs concurrency and timeouts for workflows in general; this clause sets them only for the Live Smoke job.

**5.4.5** The Live Smoke job SHALL be granted no repository permission other than reading contents and writing issues, and SHALL use no deploy-platform credential.

### 5.5 Regression Reporting
**5.5.1** When Live Smoke fails on `main`, it SHALL open a Regression Issue for the failed commit, or, where a Regression Issue for that commit is already open, SHALL comment on it. A new Regression Issue SHALL link the failed run and identify the Rollback Runbook; a comment on an open Regression Issue SHALL link the failed run.

> **Informative Note:** `TPL-G02-02` implements this step. Reporting from the smoke job, rather than relying on a notification, puts the failure where the backlog and its evidence live (`G01`).

**5.5.2** A Regression Issue SHALL be closed only by the merge of the fix-forward pull request (`5.6.5`).

### 5.6 Incident Sequence
**5.6.1** From the opening of a Regression Issue until the revert pull request of `5.6.4` merges, no other pull request SHALL merge into `main`. The Repository Owner SHALL record the start and the end of the Merge Freeze in comments on the Regression Issue.

> **Informative Note:** Every merge redeploys `main`, which still contains the failed change, so a merge during the freeze would undo the rollback. The ruleset bypass for a declared incident is set in `H01`.

**5.6.2** A Production Rollback SHALL restore the previous production deployment and SHALL be performed by the Repository Owner, manually or through an automatic-rollback mechanism adopted under `5.8`, or by an agent on an Owner Authorization (`H02 §5.8`). The deployment rolled back to SHALL be recorded on the Regression Issue. An agent SHALL NOT perform or trigger a Production Rollback except on an Owner Authorization that names the Regression Issue and the deployment to roll back to.

> **Informative Note:** An agent performs an authorized rollback only through hosting-platform access it already holds. Giving it new access for the purpose is a credential change that the Repository Owner makes (`H02 §5.7.1`).

> **Informative Note:** Rolling back on the hosting platform is the fast fix: it restores a build that is already known to work, without waiting for a new build.

**5.6.3** After the Production Rollback, the Repository Owner SHALL confirm from the Build Manifest that production serves the commit rolled back to, run Live Smoke against production without the wait of `5.4.2`, and record the passing run on the Regression Issue.

**5.6.4** A pull request that reverts the failed commit SHALL then merge into `main`, referencing the Regression Issue as `Refs #<n>`, so that `main` again matches production. The Merge Freeze ends when it merges.

**5.6.5** The cause SHALL be fixed forward through the workflow of `G01`, in a pull request that adds or changes an automated test that the pull request body states would have failed on the reverted commit. That pull request SHALL close the Regression Issue with a closing keyword.

### 5.7 Rollback Runbook
**5.7.1** The repository SHALL contain a Rollback Runbook, based on `TPL-G02-03`, at the location recorded in the Project Profile (`G01 §5.8.4`). It SHALL contain a section for each step of `5.6.1`–`5.6.5` and a section titled "What a rollback cannot undo".

**5.7.2** Each step section SHALL give the exact command or dashboard path to use, not only a description, including how to identify the deployment to roll back to (`5.6.2`).

**5.7.3** The "What a rollback cannot undo" section SHALL list each kind of effect that the Repository Owner has identified a Production Rollback cannot reverse, or SHALL state `none`.

> **Example:** Client-side data already written in a new format, a cached service worker or a content-delivery cache still serving the failed version, and a storage migration already applied are effects that a rollback cannot undo.

> **Informative Note:** A pull request that changes a storage schema, a persisted data format, or caching or service-worker behavior is the usual source of a new kind of effect. Stating in its body whether a Production Rollback undoes the change, and updating this section where it does not, keeps the list current.

### 5.8 Automatic Rollback
**5.8.1** Production Rollback SHALL be performed manually, by the Repository Owner or by an agent on an Owner Authorization (`5.6.2`), unless the Repository Owner adopts an automatic-rollback mechanism through an `Accepted` Decision Record that the Project Profile records. A rollback performed by such a mechanism is a Production Rollback by the Repository Owner under `5.6.2`; `5.6.2` continues to bar agents from any rollback without an Owner Authorization.

> **Informative Note:** `C02` defines *Automation* as never rolling back. An adopted mechanism does not change that: the rollback it performs carries out a decision the Repository Owner made in advance and recorded, and it is attributed to the Repository Owner.

**5.8.2** A Decision Record that adopts automatic rollback SHALL state the condition that triggers the rollback, the deploy-platform credential used and the permissions it carries, and how `5.6.1`, `5.6.3`, `5.6.4`, and `5.6.5` still apply after it. The credential SHALL be available only to the job that performs the rollback.

> **Informative Note:** Automatic rollback needs a deploy-platform credential stored in `CI`, which widens what a compromised workflow can do (`H02`). That cost is why rollback stays manual unless a recorded decision accepts it.

## 6. Conformance & Verification

From the Conformance Date (`2.3`), a repository in the Deployed-App Profile conforms to `G02` if and only if all of the following objective checks pass. A repository outside the profile records `G02` as `N/A` in its Conformance block (`G01 §5.8.5`) with its reason.

| Check ID | Verification Criterion | Method |
| :--- | :--- | :--- |
| `G02-C1` | Production deploys only from `main` or by a Production Rollback (`5.1.1`); deploy settings the platform accepts from a file are committed, not dashboard-only, with a fixed runtime date or version (`5.1.2`); the deploy tool is pinned exactly and listed in the profile (`5.1.3`); and the profile records every value of `5.1.4`. | Repository audit, Profile review |
| `G02-C2` | Each sampled Preview Deployment publishes a Build Manifest recording its pull request's head commit (`5.2.2`). | PR sample, Repository audit |
| `G02-C3` | The production Build Manifest is served at the profile path without a credential, holds `sha`, `branch`, and `builtAt` matching the deployed build, and holds no secret or credential (`5.3.1`, `5.3.2`). | Repository audit |
| `G02-C4` | Live Smoke ran for every sampled push to `main` that changed a Production Path (`5.4.1`); it waited for the pushed SHA with cache bypass and the profile timeout before testing (`5.4.2`) and then tested production (`5.4.3`); and its job declares the concurrency group, the profile job timeout, contents-read and issues-write permissions only, and no deploy-platform credential (`5.4.4`, `5.4.5`). | CI log review, Repository audit |
| `G02-C5` | Every failed Live Smoke run on `main` opened a Regression Issue that links the run and identifies the Rollback Runbook, or commented with the run link on the open one (`5.5.1`), and each closed Regression Issue was closed by the merge of its fix-forward pull request (`5.5.2`). | CI log review, PR sample |
| `G02-C6` | For each sampled Regression Issue: the freeze start and end are recorded and only the revert merged during it (`5.6.1`); the rollback restored the previous production deployment and was made by the Repository Owner, manually or through a mechanism adopted under `5.8`, or by an agent with an Owner Authorization naming the Regression Issue and the deployment, recorded on that issue before the rollback (`5.6.2`, `H02 §5.8.3`); the rollback was verified and re-smoked (`5.6.3`); a revert pull request referencing the issue merged (`5.6.4`); and the fix-forward pull request adds a test and closes the issue (`5.6.5`). | PR sample, CI log review |
| `G02-C7` | The Rollback Runbook exists at the profile location with a section for each incident step and a "What a rollback cannot undo" section (`5.7.1`), gives exact commands or dashboard paths (`5.7.2`), and lists each kind of effect identified as not reversible by a rollback, or `none` (`5.7.3`). | Repository audit, Profile review |
| `G02-C8` | No automatic-rollback mechanism exists unless the Repository Owner adopted it through an `Accepted` Decision Record recorded in the profile (`5.8.1`); any such Decision Record states the trigger, credential, permissions, and remaining incident steps, and the credential is limited to the rollback job (`5.8.2`). | Repository audit, Profile review |

Exceptions to any requirement in this standard require a formal, time-boxed waiver approved and logged in accordance with `A04`.

## 7. Linked Artifacts

| Code | Artifact | File | Pinned Version | Status | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TPL-G02-01` | Wait-for-Deploy Script | `03_Templates/TPL-G02-01_Wait-for-Deploy.sh` | `G02 (v2.0)` | `Approved` | Saved as `scripts/wait-for-sha.sh`; polls the Build Manifest for the merged SHA with cache bypass and a timeout (`5.4.2`) |
| `TPL-G02-02` | Regression Issue Script | `03_Templates/TPL-G02-02_Regression-Issue.sh` | `G02 (v2.0)` | `Approved` | Saved as `scripts/report-regression.sh`; opens or comments on the Regression Issue when Live Smoke fails (`5.5.1`) |
| `TPL-G02-03` | Rollback Runbook Skeleton | `03_Templates/TPL-G02-03_Rollback-Runbook.md` | `G02 (v2.0)` | `Approved` | Saved as `docs/rollback.md` (`5.7`) |

## 8. Revision History

| Version | Date | Type | Summary of Changes | Approver |
| :--- | :--- | :--- | :--- | :--- |
| `v2.0.1` | `2026-12-24` | Errata | Issue #368: removed the retired Distribution Mirror from 2.1 (F-102-08). | Hary Irfantri |
| `v2.0.0` | `2026-12-05` | Major | Owner Authorization (issue `#64`): an agent may perform a Production Rollback on an Owner Authorization naming the Regression Issue and the deployment to roll back to (`5.6.2`, `5.8.1`); `G02-C6` updated; templates re-pinned to `v2.0`. | Hary Irfantri |
| `v1.0.0` | `2026-12-05` | Major | Initial approved baseline of `G02` (Release, Deploy & Rollback), the deployed-app profile of Series `G`: deploy source, Preview Deployments, Build Manifest, Live Smoke, regression reporting, the incident sequence with manual Production Rollback by the Repository Owner, the Rollback Runbook, and automatic rollback only by Decision Record, ported from Part A5 Stage 4, A6, C7, and C10 of the standalone Multi-Platform AI-Assisted Development Standard (v2.1). | Hary Irfantri |
| `v0.1.0` | `2026-12-05` | Pre-Release | Initial draft porting the deploy, smoke, and rollback rules of the standalone development standard into `A01` anatomy, with checks `G02-C1`–`G02-C8` and templates `TPL-G02-01`–`TPL-G02-03`. | Hary Irfantri |
