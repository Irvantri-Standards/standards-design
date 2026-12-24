# D01 — Design Tokens & Architecture

| Field | Value |
| :--- | :--- |
| **Code** | `D01` |
| **Version** | `v1.4.1` |
| **Status** | `Approved` |
| **Effective Date** | `2026-12-24` |
| **Next Review** | `2027-05-05` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Supersedes** | `None` |
| **Governs** | `AST-D01-01`, `AST-D01-02` |

## 1. Purpose

This standard defines the design token hierarchy, naming conventions, theme architecture, and design-to-code synchronization rules for **Irvantri Standards** (`Irvantri Standards Pte. Ltd.`). It translates the visual foundations in Series B (`B01`–`B05`) into deterministic, version-pinned tokens across digital products and design tools.

## 2. Scope & Applicability

### 2.1 In Scope
This standard applies to:
* All design token definitions, JavaScript Object Notation (`JSON`) token schemas, and Cascading Style Sheets (`CSS`) custom property outputs (`AST-D01`).
* All digital user interfaces, design libraries, component systems, and web properties governed by `D02`–`D05`.
* All design-to-code handoff, validation, and release synchronization workflows for **Irvantri Standards** (`Irvantri Standards Pte. Ltd.`).

### 2.2 Out of Scope
This standard does not govern:
* Brand mark geometry, clear space, or co-branding rules (governed by `B01`).
* Color palette values, contrast ratios, or status color semantics (governed by `B02`, which this standard codifies as tokens).
* Typeface selection, body size minimums, or tabular numeral rules (governed by `B03`).
* Spatial grid base units (`4 px` / `4 mm`), corner radii, or graphic devices (governed by `B04`).
* Icon grids, schematic connectors, or reduced-motion behavior (governed by `B05`).

## 3. Normative References

The following documents are referenced in this standard. For undated references, the latest approved edition applies.
* `Library-Index.md` — Standards Design Library Index (`v2.0.0` or later).
* `A01` — Document Control & Lifecycle.
* `A02` — Taxonomy, Coding & File Naming.
* `A03` — Entity & Brand Architecture.
* `A04` — Compliance, Reviews & Exceptions.
* `B02` — Color System.
* `B03` — Typography.
* `B04` — Grids, Spacing & Graphic Devices.
* `B05` — Iconography, Diagrams & Visuals.
* `C02` — Terminology & Controlled Vocabulary.
* `C04` — Data, Dates & Citation Formatting.
* `D02` — Responsive Shells & Navigation.
* `D03` — Interface Components & Patterns.
* `D04` — Accessibility & Usability.

## 4. Terms & Definitions

For terms shared across the library, refer to `C02`, `B02`, `B03`, and `B04`. For the purposes of this standard, the following definitions apply:
* **Alias Token:** A semantic token referencing a primitive token by functional role or User Interface (`UI`) state rather than raw visual value.
* **Motion Token:** A design token storing a transition duration or easing curve applied to interface state changes and surfaces entering or leaving the view.
* **Paired Ink Token:** An `on-*` semantic color token naming the text and icon color to use on a specific filled or tinted background token in each approved theme.
* **Design Token:** A named, machine-readable key-value pair representing an atomic visual or typographic property (Hexadecimal (`HEX`) color, spacing length, font family, or radius).
* **Primitive Token:** A foundational token storing an approved raw value from `B02`, `B03`, or `B04` without context-specific role assignment.
* **Token Tier:** A layered token abstraction (`Primitive`, `Semantic`, or `Component`) that separates raw brand values from contextual roles.

## 5. Requirements

### 5.1 Token Hierarchy & Naming Syntax
**5.1.1** Design tokens SHALL follow a three-tier structure:
* **Primitive Tier:** Raw palette, typography, spacing, and radius values from `B02`–`B04`.
* **Semantic Tier:** Role-based tokens mapped to surfaces, text, borders, and states (`--is-color-bg-canvas`, `--is-color-text-primary`, `--is-color-status-danger`).
* **Component Tier:** Scoped tokens bound to specific `D03` component slots.

**5.1.2** Semantic and component token names in `CSS` custom properties SHALL use lowercase kebab-case with the `is-` prefix (`--is-[category]-[role]-[variant]`), such as `--is-color-brand-primary`.

**5.1.3** Token names and values SHALL NOT contain internal project codenames (`A03 §5.4.2`, `C02 §5.3.3`) or unapproved status synonyms (`C02 §5.4.2`).

### 5.2 Value Fidelity, Units & Theme Architecture
**5.2.1** Color token values SHALL match the exact uppercase `HEX` values (`#RRGGBB`) in `B02 §5.1.1`–`§5.3.1`, `§5.7.1`–`§5.7.2`, and `§5.8.1`. Error and danger text tokens SHALL reference `#A42332` on light surfaces (`B02 §5.3.2`) and `#FF8A96` on dark surfaces (`B02 §5.7.2`), never `#DE0029` or `#FF4D6D`.

**5.2.2** Typography and spacing token values SHALL conform to `B03` and `B04`. Numeric unit formatting in token schemas and documentation SHALL follow `C04 §5.3.1`–`§5.3.4` (`16px` or `16 px` per syntax context).

**5.2.3** Digital interfaces (`D01`–`D04`) SHALL use the approved light surface theme (`#FFFFFF` / `#F8FAFC`) as the default `:root` theme. Digital interfaces MAY enable the approved dark theme (`B02 §5.7`, emitted from `AST-D01-01` `themes.dark` via `[data-theme="dark"]` and `@media (prefers-color-scheme: dark)`, suppressed when `[data-theme="light"]` is explicitly set) and the approved optional **Irvantri** brand theme (`B02 §5.8`, emitted from `AST-D01-01` `themes.irvantri` via `[data-theme="irvantri"]`). Unapproved themes or ad-hoc overrides SHALL NOT be introduced without `B02 §5.5.1` contrast verification.

**5.2.4** Motion Tokens SHALL store durations in milliseconds no longer than `300 ms` (`B05 §5.4.1`). `AST-D01-01` SHALL define three duration roles (`state-change` `150 ms`, `surface-enter` `250 ms`, `surface-exit` `150 ms`) and matching easing curves (`standard`, `enter`, `exit`). Generated `CSS` SHALL set every duration token to `0ms` inside `@media (prefers-reduced-motion: reduce)` (`B05 §5.4.2`). Components SHALL name each animated property and SHALL NOT use `transition: all`.

**5.2.5** Every semantic background token that carries text or icons as a filled control or status surface SHALL have a Paired Ink Token (`--is-color-on-[background]`) in the default, dark, and Irvantri themes. Each pairing SHALL reuse an approved `B02 §5.1.1`–`§5.3.1`, `§5.7.1`–`§5.7.2`, or `§5.8.1` value and SHALL meet the `4.5:1` text minimum (`B02 §5.5.1`), verified by the library contrast check. Components SHALL take text color on those surfaces from the Paired Ink Token.

### 5.3 Design-to-Code Synchronization & Master Assets
**5.3.1** Published token packages SHALL be generated from a single source-of-truth `JSON` token definition. Generated `CSS` or style files SHALL NOT be edited manually downstream without re-running token validation.

**5.3.2** Whenever an upstream `B02`, `B03`, or `B04` standard increments `MAJOR` (`A01 §5.5.3`), dependent `AST-D01` token packages SHALL transition to `Sync Required` until reconciled and re-verified.

**5.3.3** Every approved master token file SHALL be registered as an `AST-D01` Master Asset in `Library-Index.md` and Section 7, pinned to `D01 (vMAJOR.MINOR)` (`A01 §5.7.4`, `A02 §5.7.2`).

## 6. Conformance & Verification

A token schema, stylesheet, or digital implementation conforms to `D01` if and only if all of the following objective checks pass:

| Check ID | Verification Criterion | Method |
| :--- | :--- | :--- |
| `D01-C1` | Tokens follow the three-tier hierarchy (`5.1.1`), use `--is-` kebab-case naming (`5.1.2`), and contain zero codenames or informal status labels (`5.1.3`). | Token & lint audit |
| `D01-C2` | Color tokens match `B02` `#RRGGBB` values and danger/error text rules (`5.2.1`), typography/spacing/units match `B03`, `B04`, and `C04` (`5.2.2`), both default light and optional dark themes pass `B02` contrast verification (`5.2.3`), motion durations stay at or below `300 ms` and drop to `0ms` under reduced motion without `transition: all` (`5.2.4`), and every Paired Ink Token meets `4.5:1` on its background in both themes (`5.2.5`). | Schema, contrast & motion audit |
| `D01-C3` | Token packages derive from a single `JSON` source without manual downstream drift (`5.3.1`), `MAJOR` governing updates trigger `Sync Required` (`5.3.2`), and master token files are registered as `AST-D01` (`5.3.3`). | Build & register audit |

Exceptions to any requirement in this standard require a formal, time-boxed waiver approved and logged in accordance with `A04`.

## 7. Linked Artifacts

| Code | Artifact | File | Pinned Version | Status | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `AST-D01-01` | Design Tokens Master Schema (`JSON`) | `02_Assets/AST-D01-01_Design-Tokens.json` | `D01 (v1.4)` | `Approved` | Canonical single-source design token schema (light default + `themes.dark` + `themes.irvantri`, `space.9`, Motion Tokens, digital control/tint tokens, and Paired Ink Tokens per `5.2.4`–`5.2.5`) generating `CSS` custom properties |
| `AST-D01-02` | Design Tokens Stylesheet (`CSS`) | `02_Assets/AST-D01-02_Design-Tokens.css` | `D01 (v1.4)` | `Approved` | `CSS` custom properties (`:root`, `[data-theme="dark"]`, `[data-theme="irvantri"]`, `prefers-color-scheme: dark`, and `prefers-reduced-motion: reduce`) generated from `AST-D01-01` by `08_Tools/build_tokens_css.py` (`5.3.1`); regenerate, never edit by hand |

## 8. Revision History

| Version | Date | Type | Summary of Changes | Approver |
| :--- | :--- | :--- | :--- | :--- |
| `v1.4.1` | `2026-12-24` | Errata | Issue #368: corrected the tools path in Section 7 to 08_Tools (F-102-02). | Hary Irfantri |
| `v1.4.0` | `2026-12-07` | Minor | Extend 5.2.1 and 5.2.5 to cover digital control/strong-tint and Irvantri tokens; add bg-control, bg-control-hover, bg-tint-strong, and paired ink tokens and re-pin AST-D01-01/02 to D01 (v1.4). | Hary Irfantri |
| `v1.3.0` | `2026-12-03` | Minor | Extended Clause 5.2.3 for approved optional [data-theme="irvantri"] theme and synced AST-D01-01/02 with 3-tier elevation, mandatory 2 px focus ring, compact heights, and B03 v3.0 UI scale. | Hary Irfantri |
| `v1.2.0` | `2026-11-30` | Minor | Added Motion Tokens (5.2.4: 150/250/150 ms durations within the B05 §5.4.1 300 ms cap, easing curves, 0ms under prefers-reduced-motion, no transition: all) and Paired Ink Tokens (5.2.5: on-brand-primary, on-status-danger, and on-status-*-bg in light and dark, 4.5:1 verified); defined both terms, added B05 to Section 3, extended D01-C2, and re-pinned AST-D01-01 and AST-D01-02 to D01 (v1.2), per REC-A04-030. No existing SHALL or HEX value changed. | Hary Irfantri |
| `v1.1.0` | `2026-11-28` | Minor | Extended Clauses 5.2.1 and 5.2.3 and Check D01-C2 for the approved dark theme (B02 §5.7) emitted via [data-theme="dark"] and prefers-color-scheme: dark from AST-D01-01 themes.dark while retaining light as the default :root theme; added space.9 (36px) and re-pinned AST-D01-01 and AST-D01-02 to D01 (v1.1) in Section 7. | Hary Irfantri |
| `v1.0.4` | `2026-11-28` | Errata | Registered `AST-D01-02` (generated `CSS` custom properties) in the `Governs` header and Section 7, renamed the library reference in Section 3 to `Standards Design`, and raised the `Library-Index.md` reference floor to `v2.0.0` per `A01 §5.2.8`, `§5.5.7`, and `REC-A04-016`. | Hary Irfantri |
| `v1.0.3` | `2026-11-25` | Errata | Populated `Governs` header (`AST-D01-01` per `A01 §5.2.8`), updated `Library-Index.md` reference floor in Section 3 (`A01 §5.5.7`), and confirmed `D02 (v2.0.0)` and `D03 (v2.0.0)` alignment alongside `AST-D01-01` metadata sync per `REC-A04-005` (`F-03`, `F-07`). | Hary Irfantri |
| `v1.0.2` | `2026-11-24` | Errata | Promoted `AST-D01-01` (`02_Assets/AST-D01-01_Design-Tokens.json`, pinned to `D01 (v1.0)`) from `Planned` to `Approved` in Section 7 and updated `Library-Index.md` reference floor per `A01 §5.5.5`. | Hary Irfantri |
| `v1.0.1` | `2026-11-23` | Errata | Expanded `UI` and `HEX` on first occurrence in Section 4, trimmed unused Section 3 references (`B01`, `B05`, `C03`, `D05`), and tightened long Section 5 sentences per `REC-A04-004` (`F-03`, `F-04`). | Hary Irfantri |
| `v1.0.0` | `2026-11-22` | Major | Initial approved baseline of `D01` (Design Tokens & Architecture), locking the three-tier token hierarchy, `--is-` kebab-case naming, `B02`–`B04` and `C04` value/unit alignment, default theme governance, single-source `JSON` build sync, and `AST-D01-01` asset registration. | Hary Irfantri |
| `v0.1.0` | `2026-11-22` | Pre-Release | Initial draft establishing the three-tier token hierarchy, `--is-` kebab-case naming, `B02`–`B04` and `C04` value/unit alignment, default theme governance, single-source `JSON` build sync, and `AST-D01-01` asset governance. | Hary Irfantri |
