# REC-A04-095 — Shared Platform Neutrality Verification Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-095` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-22` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.0)`, `A04 (v2.0.0)`, `G01 (v5.0.0)`, `H01 (v3.0.0)`, `H02 (v3.0.0)`, `Library-Index.md (v2.8.5)` |
| **Expiry Date** | `None` |

## 1. Context

`H01 (v3.0.0) §5.10` requires each repository in scope to run a pinned neutrality checker and policy. `G01 (v5.0.0) §5.12` defines the profile they read. `REC-A04-092` §6 makes a pilot due before `2027-03-05`, tracked in issue [#298](https://github.com/Irvantri-Standards/standards-design/issues/298). An offline prototype exists in draft [pull request 300](https://github.com/Irvantri-Standards/standards-design/pull/300).

On `2026-12-22` the Repository Owner answered "Approve pilot plan" in the agent session chat to a plan that recommended the four choices in §2.

## 2. Decision

| Item | Choice |
| :--- | :--- |
| **Prototype** | Add this record to pull request 300 and merge it. Merging needs its own authorization |
| **Home and runtime** | One checker in `08_Tools/platform-neutrality/`, using `Node 22` built-in modules only. Consumers fetch it and the policy at a full commit `SHA` |
| **Pilot trust source** | A consumer reads its pins from the pull request's base commit |
| **Pilot repositories** | `standards-design`, `standards-mcp`, `standards-array-framework`, `standards-pageworks`, `standards-bridgeworks`, in that order |

The pilot runs report-only and claims only `ubuntu-24.04` with `Node 22`. A pilot report is not a conformance pass.

## 3. Alternatives and Limits

* One engine per repository was rejected: five copies of the rules would drift.
* A standalone executable was rejected for the pilot: it adds a build and provenance step per operating system.
* A mode or exclusion chosen by the profile under test was rejected (`H01 §5.10.1`).
* The base-commit pin does not stop a change from editing the workflow that reads it. Owner `R2` review covers this during the pilot only. Enforcing mode needs a trust source that a change cannot edit, settled first.
* The five repositories may not be every repository in `G01 §2.1` scope. Others need their own adoption or waiver.

## 4. Review Triggers

* The readiness review planned for `2027-02-19`.
* A host or runtime the checker cannot run on.
* Any decision to turn enforcing mode on, which needs a separate authorization.

## 5. Approver Sign-Off

| Role | Name | Date | Decision |
| :--- | :--- | :--- | :--- |
| **Owner** | Hary Irfantri | `2026-12-23` | Approved |
| **Approver** | Hary Irfantri | `2026-12-23` | Approved |
