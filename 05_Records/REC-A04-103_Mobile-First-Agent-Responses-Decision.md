# REC-A04-103 — Mobile-First Agent Responses Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-103` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-24` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.0)`, `G01 (v8.0.0)`, `H02 (v3.0.0)`, `Library-Index.md (v2.8.10)` |
| **Supersedes** | `REC-A04-097` and `REC-A04-100` prospectively on adoption |
| **Expiry Date** | `None` |

## 1. Context

The trials in `REC-A04-097` covered particular surfaces. A host can omit a view, change wrapping or lose copy controls. A short message that points to the view can then lose the evidence for a decision. The Owner selected a complete mobile-first response for [#370](https://github.com/Irvantri-Standards/standards-design/issues/370).

## 2. Decision

Keep the full meaning in text on every surface. Agents choose or create patterns and visualizations subject to explicit Owner presentation instructions. The work and destination determine attribution, evidence, warnings and required records. Neither the choice of format nor a control changes authority.

This ends mandatory screens and single delivery. The dedicated screen, copy controls and host qualification process are no longer assured. Optional native views may differ across clients. A fixed catalog would prevent useful new forms. Keeping a host exception would still leave the record dependent on a renderer.

## 3. Version and adoption

This is a major revision under `A01 §5.5.3` because a previously conforming short message with the full response only in a view now fails. Prior records and their evidence remain historical. After upstream merge, each consumer adopts the merged SHA by separate review. Until adoption its current rules apply.

## 4. Recovery and review

Keep the endpoint available during sync and fresh disconnected trials. If a consumer loses evidence, stop retirement and correct the client or guidance. The Owner can restore an affected connection while resolving the failure. Archive only after verification and retirement of dedicated automation. Remove exclusively dedicated infrastructure last. Track evidence in #370. Unknown ownership or traffic blocks deletion. This decision grants no operational authorization.

## 5. Approver sign-off

The status above takes effect only on authorized merge under `A01 §5.9.2`. Review if an override hides a required warning, a client loses material content or a consumer still requires the retired service.
