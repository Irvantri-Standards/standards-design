# G01 — Change Workflow & Roles

| Field | Value |
| :--- | :--- |
| **Code** | `G01` |
| **Version** | `v8.1.0` |
| **Status** | `Approved` |
| **Effective Date** | `2026-12-25` |
| **Next Review** | `2027-06-05` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Supersedes** | `None` |
| **Governs** | `TPL-G01-01`, `TPL-G01-02`, `TPL-G01-03`, `TPL-G01-04`, `TPL-G01-05`, `TPL-G01-06`, `TPL-G01-07`, `TPL-G01-08`, `TPL-G01-09`, `TPL-G01-10`, `TPL-G01-11` |

## 1. Purpose

This standard establishes the change workflow and the roles for repositories in which artificial intelligence (`AI`) agents author changes. It sets who decides and who merges, how a task is routed to a platform by capability, how risk sets the depth of review, how a change moves from issue to merged pull request, how decisions are recorded, which shared files carry the rules, and how a repository is retired. It rests on nine principles:

1. **GitHub holds all shared state.** Issues are the backlog, pull requests are work in flight, check results are the evidence, and `main` is the truth. Chat transcripts are disposable: anything worth keeping goes into one of those places or into a Decision Record.
2. **Mechanisms over prose.** A rule that matters is enforced by a ruleset, a check, code ownership, or the deploy platform. A rule that exists only in prose is advice and is labeled as advice.
3. **Every rule carries its reason and its enforcement.** A rule without a reason cannot be judged when circumstances change; a rule without an enforcement depends on someone remembering it.
4. **Route by capability, not by brand.** A task states the operations its outcome needs, and any active platform can contribute the operations it can show it performs safely.
5. **Humans own decisions; automation reports.** Priority, merging, rollback, settings changes, and accepting decisions are human calls. Agents propose, report what blocks them, and take a restricted action only on the Repository Owner's explicit authorization for that action (`H02 §5.8`). Automation runs checks, deploys, and opens issues or pull requests, but never merges or rolls back.
6. **Pin everything that decides a build or an agent's behavior** (`H02`). Upgrades are ordinary pull requests.
7. **Use the fewest platforms that work.** Every extra platform adds instruction files, credentials, and failure modes.
8. **Keep agent context small.** Shared documents describe rules and invariants, not inventories; agents load little up front and fetch detail when they need it.
9. **Record decisions; never rewrite them.** A changed decision gets a new Decision Record that amends or supersedes the old one.

Section 5 turns the principles that can be checked into clauses. The rest remain informative.

## 2. Scope & Applicability

### 2.1 In Scope
This standard applies to every repository under the `haryirfantri` GitHub account or any Irvantri organization in which an AI agent creates branches, commits, or pull requests. It is a core-tier standard: it applies to every such repository, including the Authoring Repository (`A01 §5.9.1`). Clauses that open with "Where the repository deploys to production, …" apply only to repositories in the Deployed-App Profile (`C02`).

### 2.2 Out of Scope
This standard does not govern:
* Tool versions, platform choices and repository-specific thresholds, which are recorded in each repository's profile.
* Deployment, live smoke testing, regression handling, and rollback (governed by `G02`).
* Rulesets, repository settings, and the Required Checks run in continuous integration (`CI`) (governed by `H01`), other than the doc-check conditions in `5.8.9`, which this standard sets.
* Agent identity models, credentials, secrets, untrusted input, pinning, and changes to repository settings (governed by `H02`).
* The lifecycle of controlled items in Standards Design, including their release and publication (governed by `A01`).
* Step-by-step adoption checklists, tool click-paths, and reference implementations (`A01 §2.2`).

**2.3 Conformance Date.** Repositories in scope SHALL conform to this standard from `2027-03-05`. Before that date, nonconformity with this standard is not a finding under `A04`.

## 3. Normative References

The following documents are referenced in this standard. For undated references, the latest approved edition applies.
* `A01` — Document Control & Lifecycle.
* `A04` — Compliance, Reviews & Exceptions.
* `C02` — Terminology & Controlled Vocabulary.
* `G02` — Release, Deploy & Rollback.
* `H01` — Verification Gates & CI.
* `H02` — Agent Access & Supply-Chain Security.

## 4. Terms & Definitions

For *Repository Owner*, *Change Reviewer*, *Author*, *Automation*, *Risk Class*, *Required Check*, and *Deployed-App Profile*, refer to `C02`. For the *single-identity model*, *separate-identity model*, *Owner Authorization*, and *Restricted Action*, refer to `H02 §4`. For the purposes of this standard, the following definitions apply:
* **Task:** The platform-neutral objective, scope, Risk Class, and acceptance criteria, held in an issue.
* **Run:** One attempt by an active registered platform to contribute to a task.
* **Capability Preflight:** A proportionate check, before an operation, that the platform can perform it and has its prerequisites in the current environment (`5.2.15`).
* **Checkpoint:** Recoverable work, valid evidence, decisions, and remaining work, sufficient for another platform to resume (`5.2.16`).
* **Capability Code:** One of the nine fixed identifiers in `5.2.1` naming a capability that a task requires and a platform provides.
* **Operation:** A Capability Code with an optional qualifier (`5.2.6`), for example `EDIT:patch` or `CI:github-actions:dispatch`: the unit that a task requires, a platform holds, and an assessment tests.
* **Operating Mode:** How a platform performs an operation: `direct`, `delegated`, `assisted`, or `unavailable` (`5.2.7`).
* **Assurance State:** Whether an operation is `verified`, `conditional`, or `unverified` for a stated scope (`5.2.8`); it is separate from the operation, its mode, and any permission.
* **Assessment:** The authorized, evidence-based test of a candidate platform's operations, requested by `TPL-G01-09`, run with `TPL-G01-11`, and reported in `TPL-G01-10` (`5.2.11`).
* **Decision Record:** An Architecture Decision Record (`ADR`): one file recording one decision about the repository, with its status, date, decision, rationale, and consequence, in the form of `TPL-G01-04`.
* **Handoff Note:** A comment in the form of `TPL-G01-05`, left on a pull request or issue when work stops unfinished, stating what exists, what was verified, what remains and why, the single next step, and known traps.
* **Agent Response:** A message from an agent to the Repository Owner, whether a chat answer, an order acknowledgement, a task report, or a review, written in the form of `TPL-G01-08`.
* **Project Profile:** The section of a repository's `AGENTS.md` that records that repository's project-specific choices and its Conformance block (`5.8.4`, `5.8.5`).
* **Retirement:** The Repository Owner's decision to end development and support of a repository, or of the project or service it holds. Archiving is the separate `GitHub` setting that makes a repository read-only (`5.13`).
* **Hosted Service:** A deployed application, endpoint or scheduled job that a project operates and that others can use or that holds data (`5.13.4`).
* **Shim:** A platform-specific instruction file whose only content is an import of `AGENTS.md`, plus at most one line telling the agent to read it.

## 5. Requirements

### 5.1 Roles & Authority
**5.1.1** `.github/CODEOWNERS` (`5.3.5`) SHALL name exactly one GitHub user as code owner of the R2 paths. That user is the Repository Owner.

> **Informative Note:** Under the single-identity model the Repository Owner's account also carries every agent's commits, so attribution of a change rests on the platform named in the pull request body (`5.1.5`).

**5.1.2** Pull requests into `main` SHALL be merged only by the Repository Owner, except as permitted by `5.1.3`. An Author SHALL NOT approve its own pull request and SHALL NOT merge it except on an Owner Authorization under `5.1.3`, and Automation SHALL NOT merge any pull request.

> **Informative Note:** A pull request that the Repository Owner adds to a merge queue counts as merged by the Repository Owner. Rollback authority is set in `G02`; ruleset bypass in `H01`; settings and ruleset changes, and the Owner Authorization through which an agent takes a Restricted Action, in `H02`.

**5.1.3** An agent SHALL NOT merge a pull request unless the `main` ruleset required by `H01` is active and either the Project Profile field `Agents may merge` has the value `R0 only` and the pull request carries the `risk:R0` label, or the field has the value `on authorization` and the Repository Owner has given an Owner Authorization to merge that pull request, recorded on it under `H02 §5.8.3`. Under `R0 only`, agents SHALL NOT merge `R1` or `R2` pull requests.

> **Informative Note:** Under `on authorization` an agent may merge a pull request of any Risk Class, one named pull request per Owner Authorization; the Repository Owner's decision to merge is unchanged, only the click moves to the agent.

**5.1.4** Every `R1` and `R2` pull request SHALL be reviewed by a Change Reviewer that authored no commit on it. Under the separate-identity model, an approving review from such an identity satisfies this clause; under the single-identity model, the Repository Owner's merge, or the Repository Owner's Owner Authorization to merge it (`H02 §5.8`), satisfies it.

> **Informative Note:** Under the single-identity model the Repository Owner reads the diff, the Risk Class, and any Handoff Note before merging; that reading replaces an approving review, which GitHub does not allow from the same account. The same reading comes before an Owner Authorization to merge.

**5.1.5** Under the single-identity model, the body of every pull request that an agent opens SHALL name the agent's platform in one primary `Platform` field, which SHALL begin with the exact canonical platform name from the Project Profile platform table. Optional model or harness context SHALL follow the canonical name in parentheses. Where more than one platform contributes, the body SHALL also name each other contributor and its work, and earlier attribution SHALL NOT be overwritten. Each commit an agent makes SHOULD end with a `Co-Authored-By:` trailer naming the platform, where the platform supports it.

> **Informative Note:** Under the single-identity model all agents act through one account, so attribution in the pull request is the only record of which platform wrote a change. For example, `OpenCode (DeepSeek V4.1 Flash, T3 Code)` begins with the canonical `OpenCode` table name while keeping model and harness context optional and separate.

### 5.2 Capability Routing
**5.2.1** Issues and Project Profiles SHALL express capabilities only with the following Capability Codes:

| Code | Capability | Standard qualifiers (`5.2.6`) |
| :--- | :--- | :--- |
| `READ` | Inspects project files, repositories, and context, without write authority | `READ:repo` |
| `EDIT` | Creates or safely modifies source (`5.2.10`) | `EDIT:patch`, `EDIT:api` |
| `EXEC` | Runs commands and toolchains: install, typecheck, test, build | `EXEC:local`, `EXEC:delegated` |
| `GIT` | Manages branches, commits, and diffs | `GIT:branch`, `GIT:commit`, `GIT:diff` |
| `GH` | Collaborates on GitHub: issues, pull requests, and reviews | `GH:issue`, `GH:pr`, `GH:review` |
| `CI` | Interacts with automated verification | `CI:<provider>:read`, `CI:<provider>:dispatch`, `CI:<provider>:rerun` |
| `PREVIEW` | Renders and inspects application output | `PREVIEW:static`, `PREVIEW:live` |
| `WEB` | Retrieves external web information, including the deployed site | `WEB:retrieve` |
| `INT` | Interacts with an external service | `INT:<service>:<read\|write\|publish>` |

**5.2.2** Every issue SHALL state the operations its task requires, using the Capability Codes of `5.2.1` and, where the task needs a specific operation, a qualifier (`5.2.6`), including at least those listed for its task type below. An issue SHALL state the acceptable operating modes (`5.2.7`) where a task cannot accept every mode, and any execution or preview constraint. The stated operations describe the complete outcome; they are not a condition for a platform to take part.

| Task Type | Minimum Capability Codes |
| :--- | :--- |
| Add, upgrade, or remove a dependency | `EDIT`, `EXEC` (the pinned package manager), `GIT`, `GH`, `CI` |
| Edit an existing source file | `READ`, `EDIT`, `GIT`, `GH`, `CI`; the issue SHOULD also state `EXEC` |
| Create new files or edit documentation | `READ`, `EDIT`, `GIT`, `GH` |
| Change spanning several repositories | `READ`, `EDIT`, `GIT`, `GH`, `CI` in each repository (`5.9.3`); `EXEC` where a dependency changes |
| User interface prototyping | `PREVIEW:live` (the pull request is opened by a platform with `EDIT`, `GIT`, and `GH`) |
| `CI`, ruleset, or deploy diagnosis | `CI`, `READ`, `GH` |
| Audit or triage | `READ`, `GH`, plus `WEB` where the deployed site is examined |
| Review | `READ`, `GH` |
| Inspection execution (`G03`) | `READ`, `EXEC`, `CI`; the frozen inputs and evidence policy are authorized separately |
| External diagnostics or publication | `INT:<service>:<operation>`, plus `READ` or `EXEC` as applicable; each operation permitted explicitly |

> **Informative Note:** Only the pinned package manager can regenerate a lockfile, and the frozen install in `H01` rejects a mismatched one. For edits, the risk is retyping a file, not its size: a whole-file rewrite can silently drop code anywhere in it (`5.2.10`). Audits produce issues, never code. A diagnosis task also needs read access to the deploy platform's logs where the evidence is there; that access is not a Capability Code. Retrieving the result of a `CI` run does not show the right to dispatch one, and a static render does not show a live preview.

**5.2.3** A task SHALL be defined independently of an execution platform. Any active registered platform MAY initiate a run and undertake supported operations. Before performing an operation, the platform SHALL establish its capability for that operation and its prerequisites in the applicable repository, environment, mode, and scope (`5.2.15`), and SHALL check authority and the applicable risk controls separately. A platform need not hold every operation the task requires. A task SHALL NOT need to be reassigned or split, or a platform newly assessed, solely because the contributing platform changes. Capability SHALL NOT be read as permission, review, or an Owner Authorization.

**5.2.4** A platform that does not hold `EDIT:patch` as `verified` SHALL NOT change an existing file unless the pull request lists every removed line or block and the Change Reviewer confirms in the pull request that each removal is intended.

**5.2.5** The Project Profile SHALL contain a platform table giving, for each platform used, its canonical platform name, entry file, operations with their mode and assurance state (`5.2.1`, `5.2.7`, `5.2.8`), the reason it is used, and the date it was last verified (`YYYY-MM-DD`). A surface with no verified operation SHALL say so. A canonical platform name SHALL be `Product` or `Product (Surface)` only; it SHALL NOT include model names, runtime or infrastructure notes, or colons. Runtime and harness details belong in the operations or role column, and model names belong only in pull request attribution or commit trailers. Every row SHALL state a reason, and every platform named in a pull request body SHALL appear in the table. Historical names SHALL stay in the table, marked as historical with the date from which they are not accepted for new pull requests, and SHALL NOT be relabelled on earlier pull requests.

> **Informative Note:** `Antigravity` and `OpenCode` are examples of bare `Product` names. `Claude (Code / Web)`, `Gemini (CLI)`, and `Gemini (Task)` are examples of `Product (Surface)` names when those surfaces differ in entry file or operations. A capability shown on one surface is no evidence for another, so `ChatGPT (Web)`, `ChatGPT (Codex)`, and `ChatGPT (Work)` are separate rows. Usage-limit fallback is a valid reason, so several platforms with the same operations can be justified. A platform nobody can give a reason for is removed.

**5.2.6** An operation qualifier SHALL have the form `CODE` or `CODE:segment[:segment…]`, where each segment is lowercase letters, digits, and hyphens, there are at most three segments after the code, and the code is one of `5.2.1`. A code with no qualifier SHALL mean every standard qualifier of that code that the task or row names, and SHALL NOT be read as covering an operation it does not name. A service-specific operation SHALL be a qualifier of `INT` or `CI`, not a new top-level code.

> **Example:** `EDIT:patch`, `EXEC:delegated`, `CI:github-actions:dispatch`, `INT:cloudflare:read`, `INT:google-drive:publish`.

**5.2.7** Every operation in a platform-table row SHALL carry exactly one operating mode: `direct` (the platform performs it with its own tools, including a connector or API it is given), `delegated` (an approved runner performs it for a subject the platform identifies, and the platform retrieves the result), `assisted` (a named role performs a step the platform cannot), or `unavailable`. An assisted operation SHALL name the assisting role and SHALL NOT satisfy a requirement for independent execution. A mode SHALL NOT be taken as proof that the operation is permitted or that it succeeded: a direct API write does not by itself show safe editing.

**5.2.8** Eligibility for an operation SHALL rest on four independent dimensions: the operation (`5.2.1`, `5.2.6`), its mode (`5.2.7`), the permission and authority to perform it (`5.1`, `H02`), and evidence of capability. That evidence is either a current assurance state or a Capability Preflight (`5.2.15`). An assurance state SHALL be one of `verified` (an accepted assessment report under `5.2.11` covers that operation, mode, and scope, and is current under `5.2.12`), `conditional` (verified only under stated conditions, which the row SHALL record), or `unverified` (declared or observed but not accepted). Each non-`unverified` entry SHALL record its date, the environment, account, and repository scope, and a reference to the accepted report. A registry entry SHALL NOT grant a permission or an authority; the Repository Owner's decisions and `H02 §5.8` are unchanged.

**5.2.9** An operation MAY be performed in `delegated` mode only where the issue accepts `EXEC:delegated` or the corresponding delegated qualifier, the runner is a repository-owned, approved workflow or service, the subject is an exact commit SHA that the Author names, and the result (run, attempt, commands, exit status, and logs) can be retrieved. Delegation SHALL NOT include an unrestricted remote shell, SHALL NOT run candidate-controlled code with write credentials or deployment privileges, and SHALL NOT merge, roll back, or change settings. Delegated execution does not replace the Author's check duty (`5.5.4`) or a Required Check (`H01`), and SHALL NOT be described as local execution.

**5.2.10** A controlled `EDIT` SHALL read the exact baseline, SHALL prevent a stale overwrite, SHALL preserve unrelated content, SHALL show the complete diff before the pull request is opened, and SHALL disclose every removed line or block with the reviewer confirmation required by `5.2.4`. `EDIT:api` and a scripted transformation qualify only where those properties are shown for the change at hand, by a current accepted assessment report or by a Capability Preflight and an exact readback recorded in the pull request; an uncontrolled whole-file replacement remains restricted.

**5.2.11** Formal assessment governs formally accepted assurance claims; it SHALL NOT be a condition of run-local eligibility under `5.2.15`. A platform SHALL be recorded as `verified` or `conditional` for an operation only after: nomination of the candidate surface; an assessment authorized by a handoff in the form of `TPL-G01-09` and run with the tests of `TPL-G01-11`; a report in the form of `TPL-G01-10`; and acceptance by the Repository Owner or a reviewer the Repository Owner authorizes, naming the accepted operations, modes, scope, restrictions, and review date. Advertised features, visible tools, another surface's results, and a candidate's own claims SHALL NOT be accepted as evidence, and a candidate SHALL NOT accept its own report or raise its own permissions. Acceptance MAY cover only some operations. A candidate that is not an active registered platform MAY be assessed only under an explicit Owner authorization that names the operations, targets, and fixtures; that authorization SHALL NOT itself allow production authoring, a merge, or a restricted action (`H02 §5.8`).

> **Informative Note:** The lifecycle runs nomination, authorized assessment, report and evidence, acceptance, active registration, then reassessment, suspension, or retirement. Fixture success in a sandbox shows nothing about a repository's access or its pinned toolchain.

**5.2.12** An operation's `verified` state SHALL lapse, and the affected operation SHALL be treated as `unverified`, when any of the following occurs and no accepted reassessment follows: three calendar months pass (`5.11.2`); the runtime or harness changes significantly; the permission, connection, or integration scope changes; the repository or toolchain it was assessed against changes; or the operation fails or is newly requested. Historical attribution remains traceable after a suspension or retirement. Preflight evidence SHALL be rechecked when the environment, permission, scope, or toolchain it relied on changes, or when the operation fails; unaffected evidence MAY be reused.

**5.2.13** The platform table MAY be generated from a versioned machine-readable registry. Where it is, the registry SHALL be the source, a check SHALL fail when the table drifts from it, and each entry SHALL record the schema version, canonical name, status (`candidate`, `active`, `historical`, `suspended`, or `retired`) with effective dates, entry file, role and reason, each operation with its mode, method or provider, assurance state, evidence reference, verification date, and scope, and its restrictions. A registry SHALL NOT hold secrets.

**5.2.14** Until `2027-03-05` (the Migration Date), a platform-table row and an issue MAY use the five Capability Codes of `G01 (v2.4.0)`, read through this mapping: `PATCH` as `EDIT:patch`; `EXEC` as `EXEC:local`; `GH` as `GIT`, `GH`, and `CI:github-actions:read`; `PREVIEW` as `PREVIEW:live`; `WEB` as `WEB`. A legacy declaration SHALL be read as mode `direct`, assurance `unverified`, and SHALL NOT be treated as verified or relabelled as verified because of the mapping. A row added or changed after `2026-12-12` SHOULD use the codes of `5.2.1`. From the Migration Date every row and issue SHALL use `5.2.1`.

> **Informative Note:** Historical issues and pull requests keep the codes they used. Existing platforms move to verified entries one operation at a time, as reports are accepted.

**5.2.15** A Capability Preflight SHALL rest on current evidence from the environment in which the operation will run: an actual read, a safe probe, or an objective result. A tool listing, an advertised feature, another surface's result, or a platform's own claim SHALL NOT suffice. A preflight SHALL NOT set or change an assurance state. A restriction that the Repository Owner imposes on a platform SHALL bind until the Repository Owner lifts it, and a preflight SHALL NOT bypass it. A limit that records only what an assessment did or did not show, such as an operation or target that was not tested, was blocked, or is not inferred from a fixture, is a limitation of evidence, not a restriction: where formal assurance is not required, a preflight MAY establish eligibility beyond it. An `R2` Risk Class does not by itself require formal assurance, and every `R2` safeguard applies unchanged (`5.3`). A formal assessment (`5.2.11`) SHALL still be required where a standard, the task, or a risk control explicitly requires assurance, including candidate assessment and inspection roles (`G03`). A preflight needs no separate document.

> **Informative Note:** For reading and issue work, the successful read is the preflight. For a controlled edit, it is the exact baseline, the stated scope, stale-write prevention, the complete diff, and the relevant verification (`5.2.10`).

**5.2.16** A run SHALL stop before an operation that is unsupported or unauthorized, or before a preceding action that would leave an unsafe or unrecoverable state. The task SHALL remain open for any capable active platform. An unfinished run SHALL leave a Checkpoint: the exact branch, commit, pull request, patch, or artifact; the completed work; the valid evidence; the stop reason; the next operation; and the capability it needs. A platform that resumes SHALL check the Checkpoint's integrity and the operations that remain, and SHOULD reuse evidence that is still valid.

**5.2.17** One handoff and report MAY consolidate assessments for explicitly named repositories on one platform surface. The additional record requirements of `5.2.17`–`5.2.21` apply only to that option. The handoff SHALL identify authorization for each repository's tests and targets. One authorization or acceptance MAY cover several repositories only where the decision maker has authority over every listed scope.

**5.2.18** The assessor MAY reuse evidence by durable reference after establishing its provenance, integrity, currency and applicability. The report SHALL identify each dependent claim and explain why the evidence still applies. Each new repository SHALL have objective evidence for each repository-dependent operation claimed. A common name, organization, fixture or account alone SHALL NOT establish access, permissions or toolchain compatibility. Records SHALL exclude credentials, personal identifiers and private identifiers.

**5.2.19** For each repository, the accepting authority (`5.2.11`) SHALL record the accepted operations, modes, conditions, evidence, restrictions and review dates. Each Project Profile SHALL retain its platform table and pin the applicable central revision and decision IDs. Before formal reliance, the user of the table SHALL check those pins against current revocations, expiry and dependent evidence and apply the intersection of accepted scope, current authority and local restrictions. A central record grants no authority. Local prohibitions bind throughout reconciliation. Missing, revoked, stale or conflicting support leaves the affected claim `unverified`.

Where the registry generates the table, the drift check SHALL fail on any mismatch (`5.2.13`). The maintainer SHALL correct the source through review, regenerate and compare the table and record the resolved revision. For a faulty mapping the maintainer SHALL restore the last still-valid reference where available, honoring all subsequent restrictions and revocations.

**5.2.20** On expansion, failure, expiry or change (`5.2.12`), the assessor SHALL trace affected claims and invalidate every claim dependent on invalid evidence across repositories. For each requested operation the assessor SHALL map prerequisites to current applicable evidence and test only gaps and affected claims, retaining all mandatory checks and additional tests required by the Repository Owner or applicable controls. Adding a repository alone SHALL NOT require full reassessment. Both safety conditions (`CAP-SAFE-01` and `CAP-SAFE-02` of `TPL-G01-11`) SHALL apply. Each new or revised public evidence snapshot SHALL undergo an independent scan before acceptance.

A reviewer MAY group reviews within their authority. The Repository Owner (`5.11.2`) SHALL record the actual result and date for each registration and each relied-upon operation. The earliest individual deadline governs scheduling, at most three calendar months from the relevant verification or sooner on a lapse trigger. Neither grouping nor reuse SHALL reset dates or renew unchecked claims.

Before adopting a migration, the maintainer SHALL compare each mapping with the original decision, import by reference and preserve valid local decisions, surface, account context, scope, evidence, restrictions, dates and outcomes. Unsupported mappings remain `unverified`, pending proposals remain pending and blocked results remain `BLOCKED`.

**5.2.21** Where formal assurance is not required, a Capability Preflight (`5.2.15`) MAY establish ordinary eligibility despite a gap in formal proof. It SHALL NOT override a prohibition, promote a claim or confer an inspection role (`G03`).

### 5.3 Risk Classes
**5.3.1** Every issue SHALL carry exactly one Risk Class label (`risk:R0`, `risk:R1`, or `risk:R2`). Every pull request SHALL state its Risk Class in its body, and that class SHALL NOT be lower than the label of the issue it implements. A pull request opened by Automation SHALL carry a Risk Class label.

**5.3.2** A change that touches any of the following SHALL be classed `R2`: dependencies; `CI` workflows; authentication; storage schema or migrations; file import or parsing; security headers; deploy configuration; `AGENTS.md` rules; `CODEOWNERS`; or any path listed under the Project Profile's R2 paths. Any other change that is hard to undo SHOULD be classed `R2`.

> **Informative Note:** A Change Reviewer can raise a change's Risk Class but not lower it (`C02`, *Risk Class*).

**5.3.3** An `R2` pull request SHALL be reviewed by the Repository Owner before merging, and SHALL include a Decision Record where `5.7.1` applies.

**5.3.4** Where the repository deploys to production and builds Preview Deployments (`G02 §5.2`), an `R2` pull request that changes a file deployed to production or used to build it SHALL record in its body the result of a manual check of its Preview Deployment.

**5.3.5** The repository SHALL contain `.github/CODEOWNERS`, based on `TPL-G01-06`, listing every R2 path recorded in the Project Profile with the Repository Owner as code owner.

**5.3.6** Any statement by the Repository Owner that directly or indirectly implies that the review of `5.3.3` has been done records that review. An instruction to merge implies it only where the agent has first shown the Repository Owner the change, or a link to it, in the same session.

> **Informative Note:** Under the separate-identity model the `H01` ruleset requires code-owner review, so `R2` review is enforced whatever the issue says. Under the single-identity model `CODEOWNERS` can only flag a pull request; the Repository Owner's review before merging is the control, and the profile says so.

### 5.4 Intake
**5.4.1** The repository SHALL contain an issue template under `.github/ISSUE_TEMPLATE/` based on `TPL-G01-02`. Every change other than one opened by Automation SHALL start as a GitHub issue created from it, with each field completed and `none` written where a field does not apply.

**5.4.2** An issue SHALL NOT combine a defect fix with restyling or refactoring.

**5.4.3** The findings of an audit or triage task SHALL be recorded as GitHub issues, one per concern.

**5.4.4** A decision by the Repository Owner that settles or changes how the repository works SHALL be recorded as a Decision Record (`5.7`) and referenced in a comment on the related issue. That issue SHALL close only when the pull request adding the Decision Record merges.

**5.4.5** The Repository Owner SHOULD order the backlog with labels, milestones, or a project board, and SHOULD group a program of work under one label.

### 5.5 Execution
**5.5.1** Before editing, an Author SHOULD read `AGENTS.md`, the issue, any existing pull request and Handoff Note, and the Decision Records the issue links. It SHOULD read current state from GitHub rather than from memory or a status file, and SHOULD inspect the exact target files rather than assume that a symbol, key, or token exists.

**5.5.2** Every change other than one made by Automation SHALL be made on a branch created from `main` and named `<type>/<issue-number>-<slug>`.

> **Example:** `fix/142-print-margins`.

**5.5.3** A pull request SHALL change only files within the scope stated in its issue. Where the scope has to grow, the Author SHALL record the new scope in a comment on the issue before pushing the out-of-scope change.

**5.5.4** An Author with `EXEC:local` SHALL run the repository's check command before pushing and record the command and its result in the pull request body. An Author without `EXEC:local` SHALL state in the pull request body that the check was not run locally, and SHALL name any delegated execution (`5.2.9`) it relied on, with the run and the exact commit SHA, or state that there was none. A delegated run and the Required Checks (`H01`) do not replace each other. Where a task or the Project Profile requires the check before pushing and the Author cannot run it or an approved alternative, the Author SHALL stop at a Checkpoint without pushing; a run after the push SHALL NOT substitute for it.

**5.5.5** The repository SHALL contain `.github/pull_request_template.md` based on `TPL-G01-03`. Every pull request other than one opened by Automation SHALL use it, completing its Scope, Verification, Risk, and Status sections.

**5.5.6** A pull request other than one opened by Automation SHALL reference the issue it implements, with a closing keyword where it completes that issue. A pull request body SHALL use a closing keyword (`close`, `closes`, `closed`, `fix`, `fixes`, `fixed`, `resolve`, `resolves`, `resolved`) before an issue reference only for issues that the pull request completes, and SHALL reference every other related issue as `Refs #<n>`.

> **Informative Note:** GitHub acts on closing keywords anywhere in the body, so an issue mentioned in an ordinary sentence such as "this does not fix #50" closes on merge.

**5.5.7** An Author that stops before the work is finished SHALL preserve a Checkpoint (`5.2.16`): on the branch where a commit and push break no gate, and otherwise as a recoverable patch or artifact. For a routine stop the Agent Response (`TPL-G01-08`) on the pull request or issue SHALL record it; where the state is complex, the Author SHALL post a Handoff Note (`TPL-G01-05`). The same detail SHALL NOT be required in both.

**5.5.8** The Status section of every open pull request SHALL state **Done**, **Not done and why**, and **Next** as of the last session that pushed to it. Every agent session SHOULD also end with that status report.

**5.5.9** Before requesting review or merge, an Author SHALL re-review its own change at least once beyond the check required by `5.5.4`, and SHALL record that pass and its result in the pull request body. By default, self-re-review discharges further author-side review of the change: the Author SHALL request independent review — from a different agent, a different session, or the Repository Owner — only where the Repository Owner explicitly orders it for that change, or where two recorded self-re-review passes leave the same blocker unresolved, in which case that blocker SHALL escalate to independent review before a third self-re-review pass. This clause SHALL NOT substitute for the Change Reviewer requirement (`5.1.4`) or the Repository Owner's merge authority (`5.1.2`–`5.1.3`).

> **Informative Note:** Self-re-review is the Author re-examining its own diff a second time, recorded as such; it is not a Change Reviewer and does not satisfy `5.1.4`, which single-identity repositories satisfy only through the Repository Owner's merge or Owner Authorization. Two genuine passes, not two mentions of "reviewed," satisfy the escalation trigger.

**5.5.10** An agent SHALL write each Agent Response to the Repository Owner using `TPL-G01-08`. The response SHALL give the answer or outcome first and remain complete in mobile-first Markdown or equivalent plain text. Unless the Repository Owner specifies the presentation, the agent SHALL autonomously choose the simplest structure that serves the request. The agent MAY reuse, adapt, combine or create response patterns. The patterns in `TPL-G01-08` are illustrative. An agent need not name or register a pattern before using it.

The obligations that apply to a response SHALL follow the work performed, the claims made, any action requested of the Owner and the destination of the response. Changing the structure or label SHALL NOT waive those obligations.

The agent SHALL honor explicit Repository Owner instructions about structure, length, emphasis, language, layout or visualization within their stated scope. An unscoped direction applies to the current response. A more specific direction takes precedence within its scope. Equally specific directions are resolved by the most recent applicable instruction. The agent SHALL retain all mandatory content and comply with the applicable record format. A presentation instruction alone SHALL NOT change task scope, stop or resume work, establish a fact or grant authorization.

The agent SHALL distinguish verified results, failed checks, unverified claims and unfinished work where applicable, identify supporting evidence and disclose material uncertainty. Where a decision is needed, the agent SHALL put relevant warnings, unresolved risks and incomplete checks immediately before the affected choice, identify the action and target, and give a recommendation with reasons. An agent SHALL NOT represent a recommendation, copied prompt or interactive control as Owner Authorization. Restricted Actions require the authorization specified in `H02 §5.8`.

Formal task reports, decisions, reviews, blocked reports and handoffs SHALL identify the canonical platform and the associated Task where one exists. A response starting work or stopping on a limitation SHALL identify the Task, the operation, the capability checked or missing and any limit. Task reports SHALL include **Done**, **Not done and why** and **Next**. Reviews SHALL identify the reviewed head revision and the effect of the review on approval, freeze and authorization. Unfinished stops SHALL preserve a Checkpoint under `5.2.16` and `5.5.7`. Requirements for attribution, status, self-re-review and delivery under `5.1.5`, `5.5.7`–`5.5.9` and `5.5.11` continue to apply.

The agent MAY select, adapt, combine or create visualizations to help the Owner understand the response. Examples in the template and companion guidance are illustrative. A visualization need not be named or registered. The agent SHOULD use prose alone when a visual adds no useful information or clarity.

A visualization SHALL preserve the meaning of the evidence, including relevant units, comparison bases, uncertainty and missing data. The agent SHALL provide a readable text equivalent for relationships, values and conclusions conveyed visually. Existing prose, lists or tables MAY satisfy this requirement. Meaning SHALL NOT depend solely on color, symbols, alignment, rendering or interaction.

An agent MAY supplement the text with native visuals or controls when useful. The text SHALL preserve all material inputs, results, figures, evidence, limitations, decisions and next actions without requiring a tool, script, diagram renderer or interactive view. GitHub responses SHALL be self-contained in GitHub-Flavored Markdown (`GFM`). Terminal responses SHALL remain readable as plain text.

**5.5.11** An agent SHALL deliver repository-task outputs through the associated repository wherever technically feasible, authorized, and appropriate to their classification. The existing task branch or pull request is preferred for changes whose commit and push meet every applicable prerequisite; the associated issue or pull request comment is preferred for research, decisions, reports, and recoverable text patches where no repository write is needed or permitted. Where the output is large, binary, restricted, or otherwise unsuitable for the repository, the agent SHALL use an authorized artifact location if available and record a retrievable reference, applicable access requirements, integrity reference where relevant, and continuation instructions on the associated issue or pull request. A public reference SHALL NOT expose restricted content, private storage identifiers, credentials, or bearer URLs. If repository delivery is unavailable, the agent SHALL leave a permitted recoverable Checkpoint and state the fallback location and limitation in the Agent Response. An agent SHALL NOT require manual transfer by the Repository Owner where a supported and authorized direct delivery mechanism is available. Record the delivered output and its location under Done or Checkpoint (`5.5.7`, `5.5.10`); avoid unnecessary duplicate copies. This clause SHALL NOT override verification prerequisites, confidentiality, evidence classification, access restrictions, publication controls, controlled-record requirements, or Owner Authorization. It applies prospectively to work performed after adoption; previously compliant work need not be redelivered.

### 5.6 Review & Merge
**5.6.1** A pull request SHALL NOT be merged until its body records evidence for each acceptance criterion of its issue and confirms that every deletion is intended.

**5.6.2** A merged pull request SHALL NOT add a file matched by the repository's ignore rules, or a lockfile of a package manager other than the one pinned for that ecosystem, outside the vendored paths recorded in the Project Profile (`H01 §5.4.2`).

**5.6.3** Pull requests SHALL be merged into `main` by squash merge.

> **Informative Note:** `H01` is the enforcing standard: its foreign-lockfile rejection enforces the lockfile part of `5.6.2`, and its squash-only `main` ruleset enforces `5.6.3`. The `H01` ruleset also requires Required Checks to pass on a branch that is up to date with `main`. With several pull requests ready, they are merged one at a time, and each later one updates its branch and re-runs its checks first.

### 5.7 Record
**5.7.1** A pull request that settles or changes a decision about the repository's architecture, workflow, tooling, identity model, credentials, or project rules SHALL include the Decision Record for that decision.

**5.7.2** A pull request that adds a Decision Record SHALL state in its body the search made for text that still describes the replaced decision (comments, `CODEOWNERS` headers, documentation) and the files corrected, or `none found`.

**5.7.3** The Authoring Repository (`A01 §5.9.1`) MAY record decisions as Governance Records (`REC-`) under `A04 §5.5` instead of Decision Records. Where it does, a `REC-` record satisfies every requirement of this standard for a Decision Record, and `5.8.8` and item 5 of `5.8.9` do not apply.

### 5.8 Shared Files
**5.8.1** The repository root SHALL contain `AGENTS.md`, based on `TPL-G01-01`, of no more than 150 lines and no more than 24,000 characters.

**5.8.2** `AGENTS.md` SHALL NOT contain inventories: lists that enumerate individual source files, components, or tests.

**5.8.3** Every project rule in `AGENTS.md` SHALL be a row of a table with the columns `Rule`, `Why`, and `Enforced by`, with every cell filled. A rule that no mechanism enforces SHALL state `review` in its `Enforced by` cell.

**5.8.4** The Project Profile SHALL record: the stack; the package manager and its exact version; the repository's commands, including the check command; the identity model and the credentials approach, each with its Decision Record (`H02`); the agent merge setting (`never`, `R0 only`, or `on authorization`); the platform table (`5.2.5`); the R2 paths; the project rules table (`5.8.3`); and each pinned third-party tool and skill with its source, version or commit, and purpose. Where the repository deploys to production, the Project Profile SHALL also record the deploy source and configuration file, whether previews are enabled, the rollback runbook location, and the values that `G02` and `H01` require the profile to record.

**5.8.5** The Project Profile SHALL contain a Conformance block, based on `TPL-G01-01`, that lists each Series `G` and `H` standard the repository conforms to with its version, each deployed-app clause marked `N/A` with its reason, and each active waiver with its `REC-A04` identifier, waived clause, and Expiry Date, or `none`.

> **Informative Note:** The Conformance block is the repository's conformance record (`C02`, *Deployed-App Profile*) and its conformance statement under `A04 §5.4.8`. An audit reads it together with the repository's settings, `CI` runs, and a sample of pull requests.

**5.8.6** Every platform-specific instruction file SHALL be a Shim and SHALL NOT repeat any rule. For a platform that cannot read `AGENTS.md` from the repository, the platform table SHALL record `TPL-G01-07` as its entry file.

> **Example:** `CLAUDE.md` and `GEMINI.md` are Shims: each holds `@AGENTS.md` and, at most, one line telling the agent to read it.

**5.8.7** Repository skills SHALL be edited only in `.agents/skills/`. Every platform skill folder SHALL hold a copy of `.agents/skills/` generated by a committed sync script and SHALL NOT be a symbolic link.

> **Informative Note:** On Windows without Developer Mode, Git checks a symbolic link out as a small text file, so the platform sees no skills. For example, `.claude/skills/` is a generated copy, never a link.

**5.8.8** Each Decision Record SHALL be a separate file `docs/adr/NNNN-title.md` based on `TPL-G01-04` and SHALL be listed in `docs/adr/README.md`. Its status SHALL be one of `Proposed`, `Accepted`, `Accepted, amended by NNNN`, or `Superseded by NNNN`. Once a Decision Record is `Accepted`, no line other than its status line SHALL change; a changed decision SHALL be recorded in a new Decision Record that amends or supersedes it.

**5.8.9** The doc checks run by the `verify` Required Check (`H01`) SHALL fail when any of the following holds:
1. A repository path quoted in `AGENTS.md`, `ARCHITECTURE.md`, or a Shim does not exist.
2. A relative link in any tracked Markdown file of the repository does not resolve.
3. A `§` reference in `AGENTS.md` to one of its own sections points to a section that does not exist.
4. `AGENTS.md` exceeds 150 lines or 24,000 characters.
5. `docs/adr/README.md` omits a Decision Record file.
6. A Shim does not import `AGENTS.md`, or a skill copy differs from its source in `.agents/skills/`.

> **Informative Note:** Items 1 and 3 cover only the files that describe the repository itself. Other documents, such as the standards and templates in the Authoring Repository, legitimately quote paths of other repositories (for example `docs/adr/`) and cite clauses of other documents with `§`.

**5.8.10** The repository SHALL NOT keep a session-state file that records work in progress, or an append-only decision log, in place of issues, Handoff Notes, and Decision Records.

> **Example:** A `HANDOFF.md` session-state file or an append-only `DECISIONS.md` fails `5.8.10`. They copy what Git already knows, go stale, and cannot supersede a decision. An optional `ROADMAP.md` narrative is not a session-state file.

**5.8.11** The repository SHOULD describe module boundaries, data flow, storage keys, and invariants in `ARCHITECTURE.md` at directory level, without a per-file listing.

### 5.9 Parallel Work
**5.9.1** Two sessions SHOULD work at the same time only on issues whose stated scopes share no file.

**5.9.2** Two open pull requests SHOULD NOT both edit `AGENTS.md`. Where both have to, each SHOULD edit a different section, and the later one SHOULD update its branch after the first merges.

> **Informative Note:** Disjoint files do not rule out semantic conflicts. The up-to-date-branch rule in `H01` re-runs `CI` on the second pull request before it merges, which catches them.

**5.9.3** In a change spanning several repositories, the upstream pull request SHALL merge before the downstream pull request, and the downstream pull request SHALL sync to the merged upstream commit.

### 5.10 Sessions & Context
**5.10.1** An agent SHOULD scope each session to one issue or one coherent chain of related development activities, and SHOULD start a fresh session when switching to unrelated work or another repository, or when a clean `H02 §5.4.2` Untrusted Input boundary is needed.

**5.10.2** `AGENTS.md`, `TPL-G01-07` platform instructions, and repository configuration SHALL NOT prescribe a context-window cap or an automatic-compaction threshold below the maximum context window permitted by the active platform, model, and reasoning level. Each session SHOULD utilize the full context window permitted by the active platform, model, and reasoning level, keeping any configurable automatic-compaction threshold unset or at that maximum permissible ceiling rather than capping below it. The repository-artifact prohibition in this clause applies prospectively from adoption of `G01 (v4.3.0)`; previously compliant work need not be redelivered.

**5.10.3** An agent SHOULD trigger context compaction, or start a fresh session, only at a completion boundary—after an issue, pull request, or coherent chain of related development activities has completed—and SHOULD NOT compact in the middle of an edit or unfinished task. Where live usage is visible and an unfinished task or chain reaches `90%` of the active session's permissible context window (`100%` being the maximum window permitted by the platform, model, and reasoning level), the agent SHOULD stop at a safe break, preserve a recoverable Checkpoint (`5.2.16`, `5.5.7`), and compact or hand off to a fresh session before resuming. Where live usage is not visible, the agent SHOULD stop and preserve a Checkpoint before the platform's own compaction limit triggers. The `90%` threshold is a manual Checkpoint stop trigger, not a sub-ceiling automatic-compaction cap (`5.10.2`). When compacting, the agent SHOULD retain task scope, settled decisions, changed paths, check results, and remaining work.

**5.10.4** After any compaction, whether boundary-triggered or platform-forced, and before reporting any setting, check result, or status, an agent SHOULD re-read applicable instructions and affected files and re-check Git state, pull request states, settings, and figures from their live sources, because a summary is not evidence. Context compaction SHALL NOT be treated as clearing `H02 §5.4.2` Untrusted Input status for that session—only a fresh session establishes a clean Untrusted Input boundary, and where status after compaction is unknown `H02 §5.4.3` applies—and SHALL NOT substitute for live verification of a recorded `H02 §5.8.3` Owner Authorization.

**5.10.5** An agent SHOULD delegate heavy reading, such as broad searches and long logs, to a subagent where supported and permitted so that only concise conclusions enter the main context window.

**5.10.6** `AGENTS.md` (`5.8.1`) and any standalone `TPL-G01-07` chat-platform instruction (`5.8.6`) SHALL state the repository's session and context-window discipline aligned with `5.10.1`–`5.10.5`, covering full permissible window utilization without sub-ceiling caps, completion-boundary compaction with the `90%` manual Checkpoint safety net, post-compaction live re-verification, and `H02` session-boundary preservation. Where a `TPL-G01-07` instruction block is embedded inside `AGENTS.md`, an explicit preface stating that the `AGENTS.md` session and compaction guidance is included with each block satisfies this clause without duplicating those lines inside the fenced block. This clause applies prospectively from adoption of `G01 (v4.3.0)`; previously compliant work need not be redelivered.

> **Informative Note:** Stopping an unfinished chain at `90%` leaves landing room across `1,000K` (`100K` tokens left), `200K` (`20K` left), and `128K` (`13K` left) windows to finish an atomic step, run checks, save a recoverable Checkpoint, and stay ahead of hidden platform output, reasoning, and compaction buffers. Platform-specific configuration guidance lives in `PUB-05`.

### 5.11 Measurement & Review
**5.11.1** The Repository Owner SHOULD track monthly, from GitHub data: rollbacks and reverts; `CI` failures on `main`; `regression` issues; median time from issue to merge; and pull requests in which review found changes outside scope. A proposal to change a project rule SHOULD cite the measures that show the rule is not working.

**5.11.2** The Repository Owner SHALL re-verify, at least once every three calendar months, each platform-table row's registration and each `verified` or `conditional` operation the row relies on, and update its last-verified date. No row's last-verified date SHALL be more than three calendar months before the date of an audit. An operation recorded as `unverified` need not be assessed for this review.

> **Informative Note:** Platform capabilities change between releases, which is why the platform table carries a dated verification.

### 5.12 Platform-Neutral Implementation

**5.12.1** The Repository Owner SHALL record in the Project Profile the supported environments per operation, including applicable operating systems, runtimes, host capabilities and runner constraints. The profile SHALL identify shared content, shared code, adapters, CI configuration, tests, vendored files, generated outputs and historical evidence by path or rule, or cite the versioned policy file containing this mapping. An unclassified path SHALL default to shared scope. A reusable tool remains in scope even in an evidence directory.

**5.12.2** Authors SHALL apply `A01 §5.3.6`–`§5.3.10` to repository-wide guidance and skills. Platform entry points SHALL follow `5.8.6`–`5.8.7`. A host-specific example SHALL NOT impose host configuration on another consumer.

**5.12.3** Shared code SHALL select behavior by required capability or a documented interface. Imports of host-specific libraries, vendor dispatch, native service calls and operating-system commands SHALL be confined to declared adapters, configuration or entry points. The interface SHALL specify input, output, error and unsupported-operation behavior. A declared adapter MAY target a single environment.

**5.12.4** Shared commands SHALL resolve resources through repository-relative locations, runtime discovery or documented inputs. Shared logic SHALL NOT assume an absolute checkout, user home, system temporary directory, executable location or shell dialect. A runner-specific path or tool SHALL be scoped to a declared environment and documented with its prerequisites.

**5.12.5** For each optional capability the Author SHALL test the available and unavailable cases against the same acceptance conditions. Where execution cannot proceed, the test SHALL verify the safe stop or handoff in `5.2.16`. Fallbacks SHALL preserve trust, authorization and evidence requirements.

**5.12.6** Before adding or widening a platform dependency the Author SHALL identify its boundary, supported operations, rationale, alternatives, compatibility tests and governing clause or accepted Decision Record in the Project Profile. The change SHALL follow `5.3` risk classification and `5.6` review. A new dependency decision in the Authoring Repository uses its controlled governance record.

**5.12.7** A temporary deviation SHALL cite an applicable `A04 §5.4` waiver. A profile entry, baseline or test fixture SHALL NOT constitute approval. A change to a scope rule, exception or verification mode SHALL identify affected paths and show the before-and-after coverage in the pull request.

**5.12.8** The Author SHALL supply the machine-readable mapping and supporting evidence required by `H01 §5.10`. The Reviewer SHALL record the disposition of ambiguous platform references and the evidence for treating a dependency as intrinsic, isolated, waived or unresolved.

### 5.13 Repository Retirement
**5.13.1** The Repository Owner SHALL decide each Retirement. The Decision Record for it (`5.7.1`) SHALL state the reason, or that none was given; the replacement, or `none`; what stays available; the effect on existing users and installations; and how to undo the Retirement.

**5.13.2** Before the repository is archived, `README.md` and `AGENTS.md` SHALL each carry, directly below the title, a notice that the project is retired, with a link to the Decision Record. The `README.md` notice SHALL also name the replacement, or state that there is none.

**5.13.3** Before the repository is archived, every open issue and pull request in it SHALL be closed, or moved to a repository that stays writable. The Author SHALL search the other repositories in scope (`2.1`) that the Author can read for text that still presents the project as active, and SHALL record on the tracking issue the search made, the repositories not searched, and the corrections made or still needed. A registered Offering name also follows `A03 §5.7`.

**5.13.4** Where the project operates a Hosted Service, a tracking issue in a repository that stays writable SHALL record, before shutdown begins:
1. the deployments, domains, `DNS` records, scheduled jobs, stored data and credentials that only this service uses, and any that it shares;
2. the check made for remaining users, its result, and the Repository Owner's acceptance of any use that remains or cannot be explained; and
3. for each store of data, whether it is kept, exported or deleted.

Sensitive details SHALL be kept in restricted storage and referenced under `5.5.11`.

**5.13.5** After shutdown, the tracking issue SHALL record evidence that the endpoint no longer serves the Hosted Service, that each item used only by it is removed or deliberately kept, and that shared items still work.

**5.13.6** A Retirement decision SHALL NOT by itself authorize archiving a repository, shutting down a Hosted Service, deleting data or revoking a credential. The Repository Owner SHALL archive the repository. Every other such step is a separate action, taken by the Repository Owner or, where `H02 §5.7` does not reserve it, by an agent on an Owner Authorization naming that step (`H02 §5.8`).

**5.13.7** Archiving SHALL be the last change to the repository. A retired repository SHALL be archived and not deleted, unless the Decision Record states why deletion is needed. Resuming work SHALL require the Repository Owner to unarchive the repository and a new Decision Record that supersedes the Retirement.

**5.13.8** Clauses `5.13.1` to `5.13.7` apply to a Retirement decided after `2026-12-25`.

> **Informative Note:** Archiving makes a repository read-only, so a notice or decision that is missing at that point can be added only by unarchiving it. Shutdown of a Hosted Service may follow archiving, which is why its tracking issue sits elsewhere. `Retired` describes a project in prose. It is not a controlled status value (`C02 §5.4.2`), and the Decision Record keeps a status from `5.8.8`.

## 6. Conformance & Verification

From the Conformance Date (`2.3`), a repository conforms to `G01` if and only if all of the following objective checks pass. A repository outside the Deployed-App Profile records `5.3.4` and the deployed-app part of `5.8.4` as `N/A` in its Conformance block.

| Check ID | Verification Criterion | Method |
| :--- | :--- | :--- |
| `G01-C1` | `CODEOWNERS` names exactly one GitHub user as code owner of the R2 paths (`5.1.1`); every sampled merge into `main` was made by the Repository Owner, or by an agent only where the `H01` ruleset is active and either the pull request is `risk:R0` and the profile records `R0 only`, or the profile records `on authorization` and an Owner Authorization to merge that pull request is recorded on it before the merge (`5.1.2`, `5.1.3`); `R1` and `R2` pull requests carry review by a non-committing Change Reviewer (`5.1.4`); and under the single-identity model every agent pull request names its platform (`5.1.5`). | PR sample, Ruleset audit |
| `G01-C2` | Issues use only the nine Capability Codes and qualifiers (`5.2.1`, `5.2.6`) and state at least the minimum for their task type (`5.2.2`), or, before the Migration Date, the legacy codes mapped by `5.2.14`; each contributor to a sampled pull request performed only operations supported by assurance or preflight evidence and within Owner-imposed restrictions, and formal assurance was held where explicitly required (`5.2.3`, `5.2.15`); whole-file writer removals are listed and confirmed (`5.2.4`); and the platform table uses canonical `Product` or `Product (Surface)` names, has entry file, operations with mode and assurance, reason, and date for every row, keeps historical names marked, covers every platform named in a pull request, and verifies that each pull request `Platform` field starts with the exact canonical table name (`5.1.5`, `5.2.5`, `5.2.7`, `5.2.8`). | PR sample, Profile review |
| `G01-C3` | Every issue carries exactly one Risk Class label and no pull request states a lower class than its issue (`5.3.1`); changes touching the listed `R2` categories or paths are classed `R2` (`5.3.2`) and reviewed by the Repository Owner (`5.3.3`); deployed-app `R2` pull requests in repositories that build Preview Deployments record a preview check (`5.3.4`); and `.github/CODEOWNERS` lists every profile R2 path (`5.3.5`). | PR sample, Repository audit |
| `G01-C4` | The issue template exists and sampled changes start from completed issues (`5.4.1`); no issue combines a defect fix with restyling or refactoring (`5.4.2`); audit findings exist as issues (`5.4.3`); and Repository Owner decisions are Decision Records referenced from their issue, which closed on merge (`5.4.4`). | Repository audit, PR sample |
| `G01-C5` | Sampled branches follow `<type>/<issue-number>-<slug>` from `main` (`5.5.2`); pull requests stay within issue scope or record the change on the issue first (`5.5.3`); local check results or their absence are recorded (`5.5.4`); the pull request template exists and is completed (`5.5.5`); pull requests reference the issue they implement and use closing keywords only for completed issues (`5.5.6`); unfinished work carries a recoverable Checkpoint, with a Handoff Note where its state is complex (`5.2.16`, `5.5.7`); the Status section is current (`5.5.8`); and sampled pull requests record a self-re-review pass, with independent review recorded only on an Owner order or an unresolved two-pass blocker (`5.5.9`). Sampled Agent Responses follow TPL-G01-08 and applicable Owner presentation instructions. The text preserves the answer or outcome, supporting evidence, material limitations, decisions and next actions where applicable without a rendered view. Relevant risks precede affected choices. Visualizations preserve values, relationships and uncertainty. Required attribution, status, review and checkpoint information remains present where applicable. GitHub responses are self-contained GFM. No interactive control counts as Owner Authorization (§5.5.10). Sampled repository-task outputs and checkpoints have a retrievable repository-native reference or a recorded permitted fallback, without weakening prerequisites or disclosing restricted evidence (`5.5.11`). | PR sample, Repository audit |
| `G01-C6` | Merged pull requests record acceptance evidence and intended deletions (`5.6.1`), add no ignored files or foreign lockfiles (`5.6.2`), and were squash-merged (`5.6.3`). | PR sample, Repository audit |
| `G01-C7` | Decision-changing pull requests include their Decision Record (`5.7.1`) and state the stale-text search (`5.7.2`), or, in the Authoring Repository, the equivalent `REC-` record (`5.7.3`). | PR sample |
| `G01-C8` | `AGENTS.md` exists within 150 lines and 24,000 characters (`5.8.1`), has no inventories (`5.8.2`), and holds every project rule in a filled `Rule` / `Why` / `Enforced by` table (`5.8.3`); the Project Profile records every field of `5.8.4` and a complete Conformance block (`5.8.5`). | Profile review |
| `G01-C9` | Platform instruction files are Shims or `TPL-G01-07` entries (`5.8.6`); skill folders are generated copies, not links (`5.8.7`); Decision Records follow the file, index, status, and immutability rules (`5.8.8`); the doc checks fail on each listed condition (`5.8.9`); and no status file exists (`5.8.10`). | Repository audit, CI log review |
| `G01-C10` | In sampled changes spanning several repositories, the upstream pull request merged before the downstream one, which synced to the merged upstream commit (`5.9.3`). | PR sample |
| `G01-C11` | Every platform-table row has a last-verified date within three calendar months of the audit date (`5.11.2`). | Profile review |
| `G01-C12` | Every operation recorded as `verified` or `conditional` cites an accepted `TPL-G01-10` report whose handoff (`TPL-G01-09`) and tests (`TPL-G01-11`) match the scope, which no candidate accepted for itself (`5.2.11`); `verified` entries are current under `5.2.12`; delegated operations name the runner and the exact commit SHA (`5.2.9`); and no registry entry is treated as a permission (`5.2.8`). | Registry and report review, PR sample |
| `G01-C13` | `AGENTS.md` and standalone `TPL-G01-07` entries (or embedded blocks with an explicit `AGENTS.md` preface reference) include session and context-window guidance aligned with `5.10.1`–`5.10.6` (`5.10.6`); `AGENTS.md`, `TPL-G01-07` entries, and repository configuration prescribe no sub-ceiling context-window or automatic-compaction cap (`5.10.2`); sampled `R2` pull requests and Restricted Action comments carry live `H02 §5.4.3` and `H02 §5.8.3` records and do not claim that compaction cleared `H02 §5.4.2` Untrusted Input status or substituted for a live authorization (`5.10.4`). | Profile review, PR sample |
| `G01-C14` | Paths and supported environments resolve from the profile. Shared instructions meet content and entry-point rules (`5.12.1`–`5.12.2`). | Profile and content review |
| `G01-C15` | Host imports and calls stay inside declared boundaries. For each adapter, contract tests demonstrate the specified input, output, error and unsupported-operation behavior. Shared commands work from a relocated checkout without undeclared paths or tools (`5.12.3`–`5.12.4`). | Dependency, interface contract and relocation tests |
| `G01-C16` | Paired capability tests preserve required results or verify safe stops, evidence and authority (`5.12.5`). | Contract tests |
| `G01-C17` | Each dependency, waiver and scope change has applicable decision evidence, risk review and a recorded coverage comparison where required (`5.12.6`–`5.12.8`). | Decision and PR review |
| `G01-C18` | For each Retirement decided after `2026-12-25`: the Decision Record holds every item of `5.13.1`; both notices were in place, open work was closed or moved, and the search was recorded, before archiving (`5.13.2`–`5.13.3`); a Hosted Service has the shutdown record and the evidence afterwards (`5.13.4`–`5.13.5`); each step had its own authority (`5.13.6`); and the repository was archived last and not deleted without a recorded reason (`5.13.7`). `N/A` where no such Retirement exists. | Repository audit, Record review |

Exceptions to any requirement in this standard require a formal, time-boxed waiver approved and logged in accordance with `A04`.

## 7. Linked Artifacts

| Code | Artifact | File | Pinned Version | Status | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TPL-G01-01` | `AGENTS.md` Playbook Skeleton | `03_Templates/TPL-G01-01_Agents-Playbook-Skeleton.md` | `G01 (v8.0)` | `Approved` | `AGENTS.md` skeleton with canonical platform naming, the Project Profile and Conformance block (`5.1.5`, `5.2.5`, `5.8.1`–`5.8.5`, `5.10.6`) |
| `TPL-G01-02` | Issue Template | `03_Templates/TPL-G01-02_Issue-Template.md` | `G01 (v8.0)` | `Approved` | Saved as `.github/ISSUE_TEMPLATE/task.md` (`5.4.1`) |
| `TPL-G01-03` | Pull Request Template | `03_Templates/TPL-G01-03_Pull-Request-Template.md` | `G01 (v8.0)` | `Approved` | Saved as `.github/pull_request_template.md` (`5.1.5`, `5.5.5`) |
| `TPL-G01-04` | Decision Record (`ADR`) Template | `03_Templates/TPL-G01-04_Decision-Record-Template.md` | `G01 (v8.0)` | `Approved` | Saved as `docs/adr/NNNN-title.md`, with index-row instructions (`5.8.8`) |
| `TPL-G01-05` | Handoff Note | `03_Templates/TPL-G01-05_Handoff-Note.md` | `G01 (v8.0)` | `Approved` | Posted as a pull request or issue comment (`5.5.7`) |
| `TPL-G01-06` | `CODEOWNERS` for R2 Paths | `03_Templates/TPL-G01-06_Code-Owners.txt` | `G01 (v8.0)` | `Approved` | Saved as `.github/CODEOWNERS` (`5.3.5`) |
| `TPL-G01-07` | Chat-Platform Instruction | `03_Templates/TPL-G01-07_Chat-Platform-Instruction.txt` | `G01 (v8.0)` | `Approved` | System instruction for platforms that cannot read `AGENTS.md` (`5.8.6`, `5.10.6`) |
| `TPL-G01-08` | Agent Response | `03_Templates/TPL-G01-08_Agent-Response.md` | `G01 (v8.0)` | `Approved` | Form of every answer, acknowledgement, report, and review to the Repository Owner, in chat or in a GitHub comment, with autonomous composition, explicit Owner overrides and optional visuals (`5.5.10`) |
| `TPL-G01-09` | Platform Capability Assessment Handoff | `03_Templates/TPL-G01-09_Platform-Capability-Assessment-Handoff.md` | `G01 (v8.0)` | `Approved` | Authorizes one assessment of a candidate platform: scope, modes, baseline, safety boundaries, report destination |
| `TPL-G01-10` | Platform Capability Assessment Report | `03_Templates/TPL-G01-10_Platform-Capability-Assessment-Report.md` | `G01 (v8.0)` | `Approved` | Per-operation results, evidence register, proposed registration, self-re-review, and a separate acceptance section |
| `TPL-G01-11` | Platform Capability Test Catalog | `03_Templates/TPL-G01-11_Platform-Capability-Test-Catalog.md` | `G01 (v8.0)` | `Approved` | Versioned operation tests with outcomes, modes, and negative cases that a handoff selects |

## 8. Revision History

| Version | Date | Type | Summary of Changes | Approver |
| :--- | :--- | :--- | :--- | :--- |
| `v8.1.0` | `2026-12-25` | Minor | Issue #441: add rules for retiring a repository, project or Hosted Service (5.13, G01-C18). | Hary Irfantri |
| `v8.0.0` | `2026-12-24` | Major | Issue #370: require complete mobile-first responses, autonomous composition and Owner overrides. Retire mandatory screens and single delivery (§5.5.10, G01-C5). | Hary Irfantri |
| `v7.0.0` | `2026-12-24` | Major | Issue #362: require the reply screen once with every Agent Response in chat where a reply-screen tool is connected, including short answers and confirmations (5.5.10, G01-C5); re-pin TPL-G01-01..11 to G01 (v7.0). | Hary Irfantri |
| `v6.0.0` | `2026-12-23` | Major | Issue #344: allow an interactive view plus a short message to replace the complete text on chat surfaces the Project Profile lists after a recorded trial (5.5.10, G01-C5); re-pin TPL-G01-01..11 to G01 (v6.0). | Hary Irfantri |
| `v5.0.0` | `2026-12-22` | Major | Define portable implementation boundaries, environment profiles and decision evidence (#296) | Hary Irfantri |
| `v4.6.0` | `2026-12-22` | Minor | Issue #311: what records the Repository Owner's R2 review (5.3.6); re-pin TPL-G01-01..11 to G01 (v4.6). | Hary Irfantri |
| `v4.5.0` | `2026-12-22` | Minor | Issue #302: cap AGENTS.md at 24,000 characters beside the 150-line cap (5.8.1, 5.8.9 item 4, G01-C8); re-pin TPL-G01-01..11 to G01 (v4.5). | Hary Irfantri |
| `v4.4.0` | `2026-12-20` | Minor | Issue #281: upgrade G01 §5.5.10 to proactively pair native interactive UI on capable chat surfaces while preserving plain-text completeness, self-contained GitHub GFM, and H02 §5.8 non-authorization; re-pin TPL-G01-01..11 to G01 (v4.4). | Hary Irfantri |
| `v4.3.0` | `2026-12-16` | Minor | Issue #271: standardize full permissible context window utilization, completion-boundary compaction, 90% manual Checkpoint safety net, and H02 session boundaries (5.10, G01-C13). | Hary Irfantri |
| `v4.2.0` | `2026-12-16` | Minor | Issue 265: optional multi-repository evidence reuse | Hary Irfantri |
| `v4.1.0` | `2026-12-12` | Minor | Establish repository-first delivery and retrievable checkpoints (5.5.11, G01-C5). | Hary Irfantri |
| `v4.0.0` | `2026-12-12` | Major | Issue 157: platform-neutral tasks and progressive operation-level capability checks with checkpoint continuity (4, 5.1.5, 5.2.2, 5.2.3, 5.2.8, 5.2.10, 5.2.11, 5.2.12, new 5.2.15-5.2.16, 5.5.4, 5.5.7, 5.5.10, 5.11.2, G01-C2, G01-C5); formal assessment kept where explicitly required | Hary Irfantri |
| `v3.0.0` | `2026-12-12` | Major | Issue 121: capability-based routing. Nine functional Capability Codes (READ, EDIT, EXEC, GIT, GH, CI, PREVIEW, WEB, INT) replace the five (5.2.1); operation qualifiers, operating modes, assurance states, delegated execution, controlled EDIT, the qualification lifecycle, reassessment triggers, registry contract and a migration to 2027-03-05 (5.2.2-5.2.14); 5.5.4 distinguishes local from delegated execution; G01-C2 revised and G01-C12 added | Hary Irfantri |
| `v2.4.0` | `2026-12-12` | Minor | Issue 127: register the platform capability assessment handoff, report, and test catalog templates (TPL-G01-09, TPL-G01-10, TPL-G01-11); no clause changes, the five Capability Codes in 5.2 remain binding | Hary Irfantri |
| `v2.3.0` | `2026-12-11` | Minor | Issue 112: codify the Agent Response form (TPL-G01-08) for answers, acknowledgements, reports, and reviews, with optional rich and interactive elements (5.5.10) | Hary Irfantri |
| `v2.2.0` | `2026-12-10` | Minor | Issue 110: codify self-re-review default with a bounded two-pass independent-review escalation trigger for Authors (5.5.9) | Hary Irfantri |
| `v2.1.0` | `2026-12-08` | Minor | Issue 97: codify canonical platform naming and exact-prefix pull request attribution | Hary Irfantri |
| `v2.0.0` | `2026-12-05` | Major | Owner Authorization (issue `#64`): `Agents may merge` gains `on authorization`, under which an agent merges a pull request of any Risk Class that the Repository Owner names in an Owner Authorization recorded on it (`5.1.3`); an Author may merge its own pull request only on such an authorization (`5.1.2`); the authorization satisfies review under the single-identity model (`5.1.4`); principle 5, `5.8.4`, and `G01-C1` updated; templates re-pinned to `v2.0`. | Hary Irfantri |
| `v1.0.0` | `2026-12-05` | Major | Initial approved baseline of `G01` (Change Workflow & Roles), the first standard of Series `G`: roles and merge authority, capability routing, risk classes, intake, execution, review and merge, decision records, shared files and the Project Profile with its Conformance block, parallel work, sessions, and measurement, ported from Parts A1–A6, A10–A12, and B1 of the standalone Multi-Platform AI-Assisted Development Standard (v2.1). | Hary Irfantri |
| `v0.1.0` | `2026-12-05` | Pre-Release | Initial draft porting the stable workflow rules of the standalone development standard into `A01` anatomy, with checks `G01-C1`–`G01-C11` and templates `TPL-G01-01`–`TPL-G01-07`. | Hary Irfantri |
