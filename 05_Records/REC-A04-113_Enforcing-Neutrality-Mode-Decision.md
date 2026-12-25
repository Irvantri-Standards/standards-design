# REC-A04-113 — Enforcing Neutrality Mode Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-113` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-25` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A04 (v2.0.0)`, `G01 (v8.0.0)`, `H01 (v3.1.0)`, `H02 (v4.1.0)` |
| **Expiry Date** | `None` |

## 1. Context

`REC-A04-095` approved a report-only pilot and requires a separate authorization for enforcing mode, with a trust source that a change under test cannot edit. That source now exists: a workflow in `standards-hub` pinned by commit, and the `standards-neutrality` GitHub App, described in `H01 (v3.1.0) §5.10.7`.

On `2026-12-25` the Repository Owner answered "Use today's results" in the agent session chat to a proposal to end the trial early and start the preparation of enforcing mode. The [trial report](https://github.com/Irvantri-Standards/standards-design/issues/388#issuecomment-8061797927) holds the evidence and its limits.

## 2. Decision

| Item | Choice |
| :--- | :--- |
| **Mode** | `standards-array-framework`, `standards-pageworks` and `standards-design` use enforcing mode in the trust manifest. `standards-hub` keeps it for rehearsals |
| **Effect** | A repository scans in enforcing mode only after it pins a workflow commit that reads this manifest |
| **Blocking** | Not decided here. A merge is blocked only after the Repository Owner adds a ruleset that requires the check |
| **Order of the rulesets** | `standards-array-framework` after a clean enforcing result, `standards-design` about a day later, `standards-pageworks` last, after an automated pull request has an App result |

## 3. Alternatives and Limits

* Waiting until `2026-12-29` for 10 results in each repository was rejected. More results of the same kind would add little.
* All ordinary trial results come from one agent on one day. None come from Dependabot, Stitch or another agent.
* The checker covers `ubuntu-24.04` with `Node 22` only.
* This record is not evidence that a repository conforms to `H01 §5.10`.

## 4. Review Triggers

* A wrong or missing result after a ruleset requires the check.
* A change of checker, policy scope or trust source.
* An outage in which the ruleset is disabled (`H01 §5.10.7`).

## 5. Approver Sign-Off

Merging the pull request that adds this record records Approver sign-off (`A01 §5.9.2`). This record has no effect before that merge.
