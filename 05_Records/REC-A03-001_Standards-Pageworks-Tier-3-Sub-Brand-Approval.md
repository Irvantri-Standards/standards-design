# REC-A03-001 — Standards Pageworks Tier 3 Sub-Brand Approval

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A03-001` |
| **Record Type** | Tier 3 Endorsed Sub-Brand Approval |
| **Date** | `2026-11-29` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A02 (v2.0.0)`, `A03 (v1.2.0)`, `A04 (v1.2.1)`, `B01 (v2.1.1)`, `C02 (v1.3.0)`, `D01 (v1.1.0)`, `D02 (v2.0.1)`, `E01 (v2.6.2)`, `E04 (v2.3.2)`, `E05 (v2.2.0)`, `Library-Index.md (v2.0.10)` |
| **Expiry Date** | `None` |

## 1. Decision Summary

This Governance Record (`REC-`) grants formal Approver authorization under `A03 (v1.2.0) §5.1.3`–`§5.1.5` and `§5.7.1` to establish **`Standards Pageworks`** as a **`Tier 3` Endorsed Sub-Brand** of **Irvantri Standards** (`Irvantri Standards Pte. Ltd.`).

| Attribute | Approved Value |
| :--- | :--- |
| **Registered Sub-Brand Name** | `Standards Pageworks` |
| **Architectural Tier** | `Tier 3` — Endorsed Sub-Brand (`A03 §5.1.2`) |
| **Status** | `Active` (`C02 §5.3.2`, effective `2026-11-29`) |
| **Operating Entity** | `Irvantri Standards Pte. Ltd.` (`A member of Irvantri Group`) |
| **Audience & Distribution** | Internal authoring software product only (not an external commercial offering) |
| **Product Repository Path** | `Irvantri-Standards/standards-pageworks` *(migrated from `haryirfantri/irvantri`, `apps/Standards-Pageworks/`)* |
| **Normative Source of Truth** | `Irvantri-Standards/standards-design` (`Standards Design`) |

## 2. Qualification Criterion (`A03 §5.1.4`)

Under `A03 §5.1.4`, a `Tier 3` Endorsed Sub-Brand is permitted when an offering requires separation as a **standalone software product**.

* **Technical & lifecycle separation:** Interactive `HTML` authoring masters (`TPL-E01-03`, `TPL-E01-06`, and `TPL-E04-02`) have grown into rich browser software applications (`3.55 MB`–`7.4 MB` per single file). Separating interactive authoring software from the normative standards library keeps `Standards Design` focused on standards, tokens, marks, and governance records while giving the authoring suite an independent build, dependency, and release lifecycle inside its dedicated private product repository (`haryirfantri/standards-pageworks`).
* **Unified internal tooling:** `Standards Pageworks` consolidates Formal Document (`E01`, `E05`), Formal Cover (`E01`), and `16:9` Presentation (`E04 §5.2`) authoring into one local-first User Interface (`UI`) backed by `Standards Design` tokens and marks.

## 3. Mandatory Brand & Attribution Conditions (`A03 §5.1.5`)

Approval is subject to the following ongoing conditions:

1. **Primary Master Brand attribution (`A03 §5.1.5`–`§5.1.6`):** `Standards Pageworks` SHALL display the Master Brand name (`Irvantri Standards`) on its landing hero, about metadata, and generated document or presentation attribution in accordance with `B01` and `C02`. Per the Digital Software & Application UI Exception (`A03 §5.1.6`), compact application chrome (collapsed sticky bar and inner editor top bars) MAY omit `Irvantri Standards` and display `Symbol + Pageworks` provided the official Primary Symbol (`B01 §5.1.1`) is shown.
2. **Design system provenance (`D01`, `D03`, `B01`):** `Standards Pageworks` SHALL consume canonical tokens (`AST-D01-01`/`02`), component styles (`AST-D03-01`), and brand marks (`AST-B01-*`) published from `Standards Design` (`@haryirfantri/design-system`).
3. **Output conformance (`E01`, `E04`, `E05`):** All Formal Documents, Formal Covers, and `16:9` Presentations exported from `Standards Pageworks` SHALL conform to `A03`, `B01`–`B05`, `C02`, `C04`, `E01`, `E02`, `E04`, and `E05`, including verbatim `A03 §5.3.1` and `§5.6.1` notices.
4. **Legacy template freeze:** Active `03_Templates/` masters (`TPL-E01-03`, `TPL-E01-06`, and `TPL-E04-02`) remain `Approved` and frozen in `Standards Design` until `Standards Pageworks` v1.0 passes a formal output parity gate (`REC-A04`).
5. **Internal scope:** Any future expansion to external distribution or public branding requires a new review under `A03 §5.4.3` and `§5.7.1`.

## 4. Required Companion Updates (`A03 §5.7.1`, `C02 §5.5.2`)

* **`A03` (`v1.1.1` → `v1.2.0`, `MINOR`):** Recorded `REC-A03-001` in Section 7 Linked Artifacts and Section 8 Revision History per `A03 §5.7.1`.
* **`C02` (`v1.2.0` → `v1.3.0`, `MINOR`):** Registered `Standards Pageworks` (`Tier 3`, `Active`, effective `2026-11-29`) in `C02 §5.3.2` per `C02 §5.5.2`.
* **Compiled Publications:** Refreshed `PUB-01`, `PUB-02`, and `PUB-03` manifests (including `PUB-02` Offering Register parity) and `Library-Index.md (v2.0.10)`.

## 5. Approver Sign-Off

| Role | Name | Date | Decision |
| :--- | :--- | :--- | :--- |
| **Owner** | Hary Irfantri | `2026-11-29` | Submitted |
| **Approver** | Hary Irfantri | `2026-11-29` | `Approved` |
