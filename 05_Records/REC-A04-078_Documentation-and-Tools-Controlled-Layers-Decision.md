# REC-A04-078 — Documentation and Tools Controlled Layers Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-078` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-14` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v4.0.0)`, `A02 (v5.0.0)`, `A04 (v1.3.0)` |
| **Expiry Date** | `None` |

## 1. Context

The existing six-layer Drive mirror excludes the contributor handbook, nested guides and tooling that contributors rely on. Issue #246 brings them under document control and one-way backup.

## 2. Decision

Register the uncoded README hubs for layers 07 and 08 in the Library Index. Keep the offline Contributor Handbook in documentation and preserve completed planning notes separately from active chapters. Use numbered chapter directories, kebab-case tool domains and snake_case Python modules. Use both official Parent-Endorsed Lockups, breadcrumbs and checked relative links. Root README, CONTRIBUTING, the Makefile, workflows, agent scaffolding and host configuration remain GitHub-only.

### Consequential normative amendment

A01 v4.0.0 extends backup to the register and tracked content in layers 01 through 08 at cutover. A02 v5.0.0 defines layout, naming exceptions and the README contract. Numbers 90 through 99 are reserved for Drive operations and archives at the mirror root.

### Sequencing

Issue #246 lands this decision, the standards and release evidence. Issue #247 then lands the moves, hub registration, publisher scope and enforcement. The mirror retains its existing six-layer scope until cutover. Verify zero drift against the migration merge commit.

## 3. Dependent Items

Refresh the Library Index and generated README sections, and the manifests of PUB-01, PUB-02, PUB-03 and PUB-05. The migration updates active references. Historical records preserve the paths they recorded.

## 4. Review Triggers

Review this decision if the layer scope changes or the migration cannot preserve build, verification or publication behavior.

## 5. Approver Sign-Off

Approval and merge by the Repository Owner record release sign-off.
