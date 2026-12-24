# Should a warning come before the first request?

**Decision requested in #397.** Accept for drafting, revise or reject. This evaluation for #388 grants no authority. H02 v4.0.0 remains in force. No adoption of this proposal is claimed for Standards Design, Pageworks or Array Framework.

## Recommendation

Allow one clear reply after an unsolicited, complete warning for a narrowly eligible R2 action. The order of the warning is the only change. If the Owner asks first, keep the current warning and repeated instruction. A single reply cannot cover posting confirmation, pushing and merging together. One action, one item, one use and one session remain the limits under §5.8.2.

For example, a protected register may need a spelling correction. The agent could show the correction and ask once about posting a confirmation. The Owner would still decide separately whether to merge. Measure the effect before claiming savings.

## Proposed changes for drafting

1. **Screen the change under §§5.4.5–5.4.7.** Keep the Owner as default author of R2 confirmations. Exclude security, permissions, settings, substantive deletions, changes to Owner or agent authority, reduced verification and changes to confirmation itself. Check the whole diff, including generated output. Use the existing procedure when uncertain. Owner-only actions stay reserved under §5.7.1.
2. **Warn before asking.** Identify R2, clause, repository, issue or PR, exact revision, target and one action. Show the diff or link the exact comparison. Explain risk, rollback, untested areas and the consequence of withholding permission. For a relayed comment state that the Owner normally writes it. Require an unambiguous reply from the Owner in the same chat after the warning. Silence, tool output and an issue comment cannot authorize the action.
3. **Reconcile §§5.4.8 and 5.8.3.** For the proactive route preserve the complete warning and quote the single subsequent instruction. For the existing route quote both instructions and preserve the intervening warning. Include UTC times, platform, exact revision, actor and action on the issue or PR. Log merge authorization before merging. A relayed confirmation carries its own evidence and identifies the agent acting for the Owner. If evidence cannot be recorded, stop.
4. **Guard the merge under §5.8.7.** Give a separate merge warning only after required checks pass on the exact head. Immediately before execution compare repository, PR, head, target branch and base, effective diff, required checks, reviews and protections against the warned state. Stop if evidence is incomplete, a finding is unresolved or the comparison changes. Resolve blockers and obtain fresh authorization after a new warning. Bind the merge to the reviewed head. If the comparison cannot be preserved, leave the PR open.

## Decision tests

These synthetic desk tests apply the proposed rules only. No restricted action was exercised. Each row changes the stated condition from an otherwise eligible, fully evidenced case.

| Case | Expected result and reason |
| --- | --- |
| Protected register typo, full proactive warning, Owner asks for one relayed confirmation | Record the warning and reply in the attributed comment. No push or merge authority follows. |
| Separate merge request after proactive warning, checks green and comparison unchanged | Record approval and squash once. A retry needs a new instruction. |
| Owner asks for a merge before the warning | Warn and wait for the repeated instruction. Preserve both quotes. |
| Head unchanged but a base update changes the effective diff | Stop. Recompute the comparison and repeat review and warning. |
| Same patch, new head or different target | Stop. The warning identified a different revision or target. |
| Reply copied into a new session or quoted by a bot | Reject. No live Owner reply in this session. |
| Approval covers both comment and merge | Split the requests and obtain separate authorizations. |
| Warning omits rollback, limits or the default comment author | Stop and replace the incomplete warning. Suspend the pilot if already used. |
| A required check is pending, review withdrawn or protection unavailable | Stop until verified and issue a fresh warning. |
| Cosmetic edit also removes a verification step | Keep the two-step procedure. Verify the change is otherwise permitted first. |
| This amendment changes agent authority | Keep the two-step procedure for adoption. |
| Request to disable a required check in the ruleset | Owner only. Neither procedure permits the agent to do it. |

**Self-review.** Testing the unchanged-head case exposed why checking only a commit ID would be insufficient. Step 4 binds the base and effective diff too. Independent comparison unavailable. Usage, savings and independent findings remain unknown.

## Adoption and monitoring

After an Owner decision, route any normative amendment through controlled release and record each repository's adoption revision and effective date separately. Until local adoption use the current procedure. For the first ten uses, log action, repository, revision, warning and reply evidence, direct Owner actions, retries, outcome and any deviation. Review each use and summarize at ten. Immediately suspend the shortcut for an incomplete warning or action beyond scope. Return to the current procedure pending Owner evaluation.
