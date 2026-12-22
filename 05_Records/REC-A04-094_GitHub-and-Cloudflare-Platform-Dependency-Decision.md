# REC-A04-094 — GitHub and Cloudflare Platform Dependency Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-094` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-22` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.0)`, `G01 (v5.0.0)`, `H01 (v3.0.0)`, `H02 (v3.0.0)`, `Library-Index.md (v2.8.5)` |
| **Expiry Date** | `None` |

## 1. Context

`A01 (v6.0.0) §5.3.10` requires every mandatory platform dependency to cite a governing clause or accepted decision, name the affected operation and environment, give the reason and state the alternative or unsupported scope. Audit `REC-A04-093` finding `F-093-01` records that the `GitHub` requirements in `A01`, `G01`, `H01` and `H02` lack that declaration.

On `2026-12-22` the Repository Owner stated in the agent session chat: "GitHub and Cloudflare are non-negotiable." and "Because GitHub and Cloudflare are the backbone of the whole system".

## 2. Decision

| Item | `GitHub` | `Cloudflare` |
| :--- | :--- | :--- |
| **Affected operations** | Authoring repository of record, issues, pull requests, code ownership, rulesets, continuous integration and release tags | Build, deployment and preview of the organization's deployed applications |
| **Affected environments** | Every repository and agent environment that performs those operations | Deployed applications that run on `Cloudflare Workers`. The `standards-design` library is not deployed |
| **Governing clauses** | `A01 §5.9`, `G01`, `H01 §5.1`–`§5.3`, `H02 §5.2`, `§5.7` | `G02` deployment clauses, through each repository's Project Profile |
| **Reason** | It is the backbone of the whole system (Repository Owner) | It is the backbone of the whole system (Repository Owner) |
| **Alternative** | None accepted | None accepted |
| **Unsupported scope** | Hosting the repository of record, or completing those operations, without `GitHub`. An environment without access reports the operation as unsupported and stops or hands off (`G01 §5.2.16`) | Deploying those applications to another host |

This record declares the dependencies. It changes no clause, grants no access or permission and does not make `Cloudflare` a requirement of `G02`, which stays host-neutral. A deviation needs a waiver under `A04 §5.4`.

## 3. Dependent Items

| Item | Action |
| :--- | :--- |
| `REC-A04-093` `F-093-01` | Cite this record as closure evidence after approval |
| Project Profiles of repositories with deployed applications | Cite this record when next changed (separate changes, not made here) |
| `F-093-02` | Not covered. It concerns labelling `gh` commands in a skill |

## 4. Review Triggers

* A proposal to use another source host or deployment platform.
* Loss, or a material change in terms, of either service.
* `G01 §5.12` taking effect on `2027-03-05`.

## 5. Approver Sign-Off

| Role | Name | Date | Decision |
| :--- | :--- | :--- | :--- |
| **Owner** | Hary Irfantri | `2026-12-22` | Approved ([sign-off](https://github.com/Irvantri-Standards/standards-design/pull/321#issuecomment-7949046419)) |
| **Approver** | Hary Irfantri | `2026-12-22` | Approved as written: `GitHub` and `Cloudflare` are required platform dependencies. No merge authorized |
