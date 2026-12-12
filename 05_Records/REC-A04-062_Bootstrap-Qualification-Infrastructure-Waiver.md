# REC-A04-062 — Bootstrap Qualification Infrastructure Waiver

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-062` |
| **Record Type** | Waiver |
| **Date** | `2026-12-12` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A04 (v1.3.0)`, `G01 (v3.0.0)`, `H02 (v2.0.0)` |
| **Expiry Date** | `2026-12-19` |

**Approver decision recorded; activation pending repository registration.** See [#149](https://github.com/Irvantri-Standards/standards-design/issues/149#issuecomment-7647275863). The Approver stated “Approved. You can proceed.” in the current chat on 2026-12-12, following the exact waiver proposal. ChatGPT (Web) relayed the decision; it did not approve the waiver. This copy is prepared for Owner-controlled registration and becomes effective only after the approved record, index and conformance disclosure are landed.

## 1. Request and scope

**Waiver ID:** `REC-A04-062` (availability checked on current main; reconfirm before registration). **Requestor and responsible Owner:** Hary Irfantri; ChatGPT (Web) prepares this draft at the Owner's direction.

**Target:** `Irvantri-Standards/standards-design` only. ChatGPT (Web) may implement and submit two named R2 infrastructure pull requests on separate branches from current `main`:

- `feat/146-exact-sha-verification` — issue #146.
- `feat/147-authoring-qualification` — issue #147.

Limit changes to each issue's approved scope. No authorization to submit the #148 manifest, edit Pageworks, approve or merge a PR, change settings or credentials, publish or deploy, run candidate code with privileged credentials, or promote registry assurance. No third PR under this waiver.

## 2. Waived clauses and objective justification

- `G01 (v3.0.0) §5.2.3`: allow only the missing editing and execution eligibility needed to prepare and submit the two named infrastructure PRs. Preserve all existing assurance classifications and evidence records.
- `G01 (v3.0.0) §5.5.4`: only where the pinned full local check cannot run, permit submission of a draft PR with the unperformed check explicitly disclosed. Require the complete pinned repository check and applicable required checks under Owner control before any merge. Do not describe post-push checks as local or pre-push.

The accepted PA-20261212-001 evidence covers synthetic fixture editing and limited local execution, not these protected infrastructure paths. The infrastructure in #146 and #147 is itself a prerequisite to qualification. Preliminary prototypes passed 22 local tests; direct checkout was blocked by DNS and repository-wide pinned verification has not occurred. This is a bounded transitional authoring exception, not an assessment, acceptance, or production qualification. No exception to G01 §5.2.11 or H02, or any non-waivable requirement in A04 §5.4.3, is requested.

## 3. Compensating controls

- Owner-controlled scope, active waiver record and expiry disclosed in both PRs and the repository conformance statement. Re-read live baseline, issue, rules and target paths before acting; stop on scope drift or unsafe workflow triggers.
- Exact complete diff, unrelated-byte preservation, stale-base protection, committed tree readback, explicit removal list and self-re-review. Never force or write directly to `main`.
- Use fixed commands, synthetic inputs, least privilege, no secrets or privileged execution of candidate code; preserve required checks and protection. No workflow execution with elevated credentials to demonstrate capability.
- Owner reviews each R2 diff independently and records actual pinned verification, including all required checks, before deciding whether to merge. Any failed gate blocks merge until remediated under existing rules. No self-approval, merge authorization or self-acceptance.
- If a control fails or new risk emerges, stop and notify the Approver. This waiver is not evidence of competence and does not grant new permissions.

## 4. Remediation and expiry

1. Owner approves, registers and lands the waiver and conformance disclosure using the controlled repository process. Candidate verifies effective state and exact scope before any protected submission under this waiver.
2. Candidate prepares only the two named draft PRs; Owner controls review, integration, verification and merge. No additional protected writes under this waiver without scoped authorization.
3. After infrastructure adoption, obtain a separate approved assessment handoff and manifest; run authorized tests, independent evaluator and TPL-G01-10 report; Owner/reviewer accepts exact demonstrated operations and a controlled registry update follows separately.
4. End the temporary submission authority when both named PRs are opened, on earlier revocation, or at expiry on `2026-12-19`, whichever occurs first. Record closure or revocation in the governing record and index; do not automatically renew. Any continuing non-conformity is handled under A04.

## 5. Disposition and sign-off

**Decision:** Approved for registration. **Decision date:** `2026-12-12`. **Approver:** Hary Irfantri. **Sign-off:** “Approved. You can proceed.” [Recorded authorization](https://github.com/Irvantri-Standards/standards-design/issues/149#issuecomment-7647275863). The decision applies to the exact scope, clauses, expiry and compensating controls proposed on #149. Candidate must not make its own waiver effective.

**Separate staging direction:** “Implement the waiver directly from here. I give you authorization.” [Recorded direction](https://github.com/Irvantri-Standards/standards-design/issues/149#issuecomment-7647314951). This directs candidate preparation of a draft registration PR for Owner-controlled review and landing only. Its preparation is outside the candidate's currently accepted authoring assurance and outside the two-PR waiver; it is a disclosed bootstrap deviation, not a retroactive waiver or proof of conformance. The Owner must resolve that deviation under A04 before promotion. No candidate approval, merge or self-activation is authorized.

## 6. Owner registration notes

After reconfirming the available ID, register the approved status and expiry in `Library-Index.md` Section 7 and disclose the waiver ID, clauses and expiry in `AGENTS.md` Conformance. Use the normal controlled release process, including generated artifacts and applicable checks. Do not rely on the waiver until the approved record, index and disclosure are effective.
