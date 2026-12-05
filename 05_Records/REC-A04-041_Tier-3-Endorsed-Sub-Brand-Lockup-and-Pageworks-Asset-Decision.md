# REC-A04-041 — Tier 3 Endorsed Sub-Brand Lockup and Pageworks Asset Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-041` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-06` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A03 (v1.4.0)`, `B01 (v2.2.0)`, `A04 (v1.2.1)`, `Library-Index.md (v2.3.4)` |
| **Supersedes** | None |
| **Expiry Date** | `None` |

## 1. Context

The Repository Owner drafted a logo for **Standards Pageworks** (`REC-A03-001`, `Tier 3` Endorsed Sub-Brand) in an external design tool: the Primary Symbol, a `PAGEWORKS` wordmark, and the endorsement line `a product of Irvantri Standards`. The Owner chose that draft ("draft B") to adopt as `Standards Pageworks`' logo, for use as the README hero image of the `haryirfantri/standards-pageworks` repository, and asked for it to be registered in `Standards Design` first, per `AGENTS.md §1.4` and `REC-A03-001 §3.2` ("`Standards Pageworks` SHALL consume... brand marks (`AST-B01-*`) published from `Standards Design`").

Checking the draft against `B01 §5.2.4` (before this record) found a conflict: that clause required every `Tier 3` Endorsed Sub-Brand lockup to display the `Irvantri Standards` Master Brand **wordmark or lockup** in its primary header or cover. The draft displays only a text endorsement line naming `Irvantri Standards`, not the wordmark or lockup graphic itself — so it did not conform as drawn.

`B01 §5.2.4`'s own governing clause, `A03 §5.1.5`, is actually broader: it requires a `Tier 3` Endorsed Sub-Brand to "display the Master Brand **name** (`Irvantri Standards`)... in accordance with `B01` and `C02`" — a text endorsement naming `Irvantri Standards` already satisfies that wording. `B01 §5.2.4` had narrowed `A03`'s own requirement without being asked to. The Owner decided to resolve the conflict by amending `B01 §5.2.4` (and its source clause, `A03 §5.1.5`) to explicitly permit a verbatim endorsement line, rather than redrawing the logo or treating it as a non-conforming one-off.

## 2. Decision

### 2.1 Normative amendment

**`A03 §5.1.5`** (`v1.3.0` → `v1.4.0`, `Minor`): appended that where a `Tier 3` Endorsed Sub-Brand lockup expresses Master Brand attribution as an endorsement line rather than the wordmark itself, the line SHALL appear verbatim as `a product of Irvantri Standards` — the same pattern `A03 §5.3.1` already uses to lock the `Tier 0` Endorsement Line (`A member of Irvantri Group`).

**`B01 §5.2.4`** (`v2.1.1` → `v2.2.0`, `Minor`): amended to accept that verbatim Endorsement Line as an alternative to the Master Brand wordmark or lockup, aligning `B01` back to what `A03 §5.1.5` actually requires.

### 2.2 Companion clauses added for the new category

Registering a `Tier 3` Endorsed Sub-Brand Lockup exposed two further gaps while implementing `2.1`: `B01 §5.3.2`'s minimum-dimension table and `§5.3.3`'s Endorsement Line cap-height rule covered the Parent-Endorsed Lockup only, with no floor at all for this new lockup category. Both clauses, and conformance check `B01-C4`, were extended to cover a `Tier 3` Endorsed Sub-Brand Lockup at the same `260 px` / `64 mm` width and `6 pt` / `9 px` cap-height floors as the Parent-Endorsed Lockup, so the new category is actually measurable under `B01-C4` rather than left ungoverned.

### 2.3 New Master Asset

**`AST-B01-24`** (`02_Assets/AST-B01-24_Pageworks-Lockup.svg`, pinned `B01 (v2.2)`, `Approved`): the first asset in the new category — the Owner's chosen draft, unmodified in content, with accessible `<title>`/`<desc>` metadata added to match the `AST-B01-03` convention. No new contrast, geometry, or typography verification was needed: it reuses the already-approved Primary Symbol colors (`B02`) and Noto Sans Display wordmark construction (`B03`) verbatim from the existing lockup family; only the wordmark text and canvas width are new.

## 3. Dependent Items (`A01 §5.5.3`, `§5.6.3`)

| Item | Action |
| :--- | :--- |
| `A03` | `Minor` amendment: `§5.1.5` verbatim Tier 3 Endorsement Line |
| `B01` | `Minor` amendment: `§5.2.4`, `§5.3.2`, `§5.3.3`, `B01-C4`, `Governs` header, `§7` Linked Artifacts (`AST-B01-24`) |
| `Library-Index.md` | `A03`/`B01` versions synced; `AST-B01-24` registered in Section 5 |
| `haryirfantri/standards-pageworks` | Not touched by this record. Syncing `AST-B01-24` into that repository (e.g. as its `README.md` hero image) is a separate, later step in that repository, under its own `AGENTS.md` workflow |

## 4. Review Triggers

Revisit this decision when any of the following occurs:

* A second `Tier 3` Endorsed Sub-Brand is approved and needs a lockup of its own, to confirm the `260 px` / `64 mm` floor and verbatim endorsement-line pattern generalize cleanly.
* `AST-B01-24` is used anywhere other than light surfaces (`B01 §5.4.1`), which would need a Reversed White or Monochrome Black colorway variant, as `AST-B01-03`/`04` have.

## 5. Approver Sign-Off

| Role | Name | Date | Decision |
| :--- | :--- | :--- | :--- |
| **Owner** | Hary Irfantri | `2026-12-06` | Submitted |
| **Approver** | Hary Irfantri | `2026-12-06` | `Approved` |

Merging the pull request that adds this record records Approver sign-off (`A01 §5.9.2`).
