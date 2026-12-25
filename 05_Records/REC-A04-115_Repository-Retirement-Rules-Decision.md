# REC-A04-115 — Repository Retirement Rules Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-115` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-25` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A03 (v1.4.0)`, `A04 (v2.0.0)`, `C02 (v2.0.0)`, `G01 (v8.1.0)`, `G02 (v2.0.1)`, `H02 (v4.1.0)` |
| **Expiry Date** | `None` |

## 1. Context

Standards Design covered the retirement of controlled documents (`A01 §5.7.3`), codes (`A02 §5.3.2`) and offering names (`A03 §5.7`, `C02 §5.3.4`–`§5.3.5`). It had no rule for retiring a repository, project or hosted service.

On `2026-12-24`, `standards-mcp` was retired with steps worked out for that case (issue `#370`), and `standards-bridgeworks` was archived without a decision or notice. `standards-bridgeworks` had to be unarchived on `2026-12-25` to add them.

[Issue 441](https://github.com/Irvantri-Standards/standards-design/issues/441) lists five questions. On `2026-12-25` the Repository Owner instructed in the agent session chat: "Proceed with issue 441 using your recommendations". The issue recommended an answer to questions 1 and 5 and a starting point for question 2. The agent chose the answers to questions 3 and 4, which the Approver accepts by the sign-off in Section 5.

## 2. Decision

| Question | Choice |
| :--- | :--- |
| **1. Location** | `G01 §5.13`, for every repository in scope. `G02` does not change, because it covers only repositories that deploy to production |
| **2. Mandatory steps** | Every retirement: decision, notices, open work closed or moved, search of other repositories, archiving last by the Repository Owner. A Hosted Service adds an inventory, a check for remaining users, a decision on stored data, and evidence after shutdown |
| **3. Vocabulary** | `G01 §4` defines *Retirement* and *Hosted Service*, and separates Retirement from archiving. `Retired` stays prose and is not a controlled status value, so `C02` does not change |
| **4. Template** | None. `PUB-05` Section 15 gives the steps and an example notice |
| **5. Earlier retirements** | `standards-mcp` and `standards-bridgeworks` are accepted as they are. The rules apply to a Retirement decided after `2026-12-25` |

## 3. Alternatives and Limits

* A new standard was rejected. The rules fill one section and depend on `G01` roles and Decision Records.
* Placing the Hosted Service steps in `G02` was rejected. One retirement would then follow two standards.
* A checklist template was rejected for now. Two cases are too few to fix a form.
* The rules were compared with the two earlier cases on paper only (`REC-A04-116` Section 4). No retirement has used them yet.

## 4. Review Triggers

* The first retirement carried out under `G01 §5.13`.
* A Hosted Service that holds personal or client data.
* A need to delete a repository.

## 5. Approver Sign-Off

Merging the pull request that adds this record records Approver sign-off (`A01 §5.9.2`). This record has no effect before that merge.
