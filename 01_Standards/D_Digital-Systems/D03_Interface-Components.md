# D03 — Interface Components & Patterns

| Field | Value |
| :--- | :--- |
| **Code** | `D03` |
| **Version** | `v2.2.1` |
| **Status** | `Approved` |
| **Effective Date** | `2026-12-24` |
| **Next Review** | `2027-05-05` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Supersedes** | `None` |
| **Governs** | `AST-D03-01`, `AST-D03-02` |

## 1. Purpose

This standard defines the structural, behavioral, accessibility, and copy alignment rules for reusable user interface components and interaction patterns across **Irvantri Standards** (`Irvantri Standards Pte. Ltd.`). It ensures inputs, forms, data tables, status badges, confirmation dialogs, and interactive states remain consistent, accessible, and predictable across digital products.

## 2. Scope & Applicability

### 2.1 In Scope
This standard applies to:
* All interactive controls, buttons, form fields, custom selects, validation patterns, data tables, status indicators and interactive badges, dialogs, command palettes, and empty states used in **Irvantri Standards** digital interfaces (`D01`–`D05`).
* All component-tier token bindings and interaction states governed by `D01` and `D02`.

### 2.2 Out of Scope
This standard does not govern:
* Design token hierarchy, `--is-` token naming syntax, or single-source `JSON`/`CSS` token generation (governed by `D01`).
* Responsive viewport breakpoints, shell layout tiers, headers, sidebars, or footers (governed by `D02`).
* Detailed accessibility focus rules, keyboard shortcuts, or Accessible Rich Internet Applications (`ARIA`) attributes (governed by `D04`).
* User Interface (`UI`) microcopy phrasing rules, error message anatomy, or confirmation copy structure (governed by `C03`, which this standard applies).

## 3. Normative References

The following documents are referenced in this standard. For undated references, the latest approved edition applies.
* `A03` — Entity & Brand Architecture.
* `A04` — Compliance, Reviews & Exceptions.
* `B02` — Color System.
* `B03` — Typography.
* `B04` — Grids, Spacing & Graphic Devices.
* `B05` — Iconography, Diagrams & Visuals.
* `C02` — Terminology & Controlled Vocabulary.
* `C03` — Technical & User Experience (UX) Writing.
* `C04` — Data, Dates & Citation Formatting.
* `D01` — Design Tokens & Architecture.
* `D02` — Responsive Shells & Navigation.
* `D04` — Accessibility & Usability.

## 4. Terms & Definitions

For terms shared across the library, refer to `C02`, `B02`, `B03`, and `B04`. For the purposes of this standard, the following definitions apply:
* **Component State:** The visual and interactive condition of a `UI` control or container—such as Default, Hover, Focus, Active, Disabled, Error, or Loading.
* **Command Palette:** A modal search dialog, opened by keyboard shortcut or visible control, that lists matching commands and destinations and runs the active result.
* **Confirmation Dialog:** A modal or inline prompt requiring explicit user acknowledgment before executing a significant or irreversible action.
* **Interactive Badge:** A compact badge-styled control (filter toggle or chip) that changes state when activated, as opposed to a read-only Status Badge.
* **Data Table:** A structured tabular grid displaying multi-column records, statuses, or quantitative values (`C04`).
* **Custom Listbox:** A non-native select control built from a trigger button and a popup list of options exposed with the `ARIA` `listbox` and `option` roles.
* **Form Control:** An interactive input element—such as a text field, select menu, checkbox, or radio group—accepting user input or selection.

## 5. Requirements

### 5.1 Buttons, Controls & Interaction States
**5.1.1** Interactive buttons and controls SHALL open with imperative verb-object labels (`C03 §5.1.1`), use sentence case (`C03 §5.1.2`), and SHALL NOT use `OK`, `Yes`, or `Click Here` as standalone labels.

**5.1.2** Interactive controls SHALL meet the `44 px × 44 px` touch-target floor on Compact viewports (`320 px`–`767 px`). On desktop viewports (`768 px+`), workspace interfaces MAY apply the 3-tier Desktop Compact Density scale (`30 px` compact buttons/dropdowns, `36 px` inputs/search/segmented controls, `44 px` hero CTAs and panel headers; `B04 §5.1.4`). Control spacing and corner radii SHALL align to `B04 §5.1.1` and `§5.2.1`.

**5.1.3** Component states SHALL distinguish Default, Hover, Focus, Active, and Disabled visually without relying on color alone (`B02 §5.5.2`), and keyboard focus indicators SHALL remain clearly visible (`D04`).

**5.1.4** Each view or form footer SHOULD present at most one primary action button, separating destructive actions into explicit confirmation controls (`5.4.1`).

**5.1.5** Disabled interactive controls SHOULD display adjacent helper text stating the unmet prerequisite required to enable the action (`C03 §5.1.3`).

### 5.2 Forms, Validation & Error Feedback
**5.2.1** Every form field SHALL pair a visible text label (`B03 §5.2.2`, `C03 §5.1.2`) with its input control and SHALL NOT rely on placeholder text alone as a field label.

**5.2.2** Inline validation and error messages SHALL identify the affected field and constraint (`C03 §5.2.4`) and state what occurred, why, and how to recover (`C03 §5.2.1`). Error text SHALL use **Danger** (`#A42332`) rather than raw **Signal Red** (`#DE0029`) (`B02 §5.3.2`).

**5.2.3** Error payloads and `UI` error displays SHALL NOT expose internal stack traces, database schemas, or internal project codenames (`C03 §5.2.3`, `A03 §5.4.2`, `C02 §5.3.3`).

**5.2.4** Inline field validation SHALL trigger on field blur or form submission rather than interrupting initial keystroke entry (`C03 §5.2.4`).

**5.2.5** Select menus SHOULD use the native `select` element. A Custom Listbox MAY be used where options need richer content or styling. A Custom Listbox SHALL expose `listbox` and `option` roles with `aria-selected`, track the active option with `aria-activedescendant` or roving focus, and support Arrow keys, `Home`, `End`, `Enter` or `Space` to choose, `Escape` to close without change, and type-ahead (`D04 §5.2.1`). Closing SHALL return focus to the trigger. Each option SHALL meet the target size in Clause `5.1.2` and mark the selected option with a non-color cue (`B02 §5.5.2`).

**5.2.6** Text inputs SHALL distinguish Default, Focus, Error, Disabled, and Read-only states without relying on color alone (`5.1.3`). Error SHALL use a heavier **Danger** border with a glyph and message (`5.2.2`); Disabled SHALL use a dashed border with helper text (`5.1.5`); Read-only SHALL keep a solid border, a muted fill, and keyboard focus so the value can be selected and copied. A leading icon inside an input SHALL be decorative (`aria-hidden="true"`), follow `B05 §5.1` sizes, and SHALL NOT replace the visible label (`5.2.1`).

### 5.3 Data Tables & Status Indicators
**5.3.1** Data tables SHALL include explicit column headers, contain zero blank cells (`None` or `—` per `C04 §5.4.1`), and state shared units in numeric headers (`C04 §5.4.2`). Numeric columns SHALL use Tabular Numerals (`B03 §5.3.1`).

**5.3.2** Status badges and lifecycle indicators SHALL use exact `C02 §5.4.1` controlled status strings without informal synonyms (`C02 §5.4.2`). Indicators SHALL pair semantic colors (`B02 §5.3.1`) with text or icon cues (`B02 §5.5.2`) and omit exclamation marks (`!`) (`C03 §5.3.3`).

**5.3.3** On Compact viewports (`320 px` through `767 px` per `D02 §5.1.1`–`§5.1.2`), multi-column Data Tables SHOULD reflow into summary cards preserving status semantics (`5.3.2`) and reading order (`D04 §5.2.2`).

**5.3.4** Data Tables placed in a Local Scroll Region (`D02 §5.4.3`) that is shorter than the table SHOULD keep the header row sticky at the top of the region. A sticky header SHALL use an opaque surface fill and keep its bottom rule visible while content scrolls beneath it.

**5.3.5** Interactive Badges SHALL be `button` elements exposing their state (`aria-pressed` for toggles), SHALL meet the target size in Clause `5.1.2`, and SHALL use the `4 px` radius (`B04 §5.2.1`–`§5.2.2`). The on state SHALL add a non-color cue such as a check glyph or heavier border (`B02 §5.5.2`). Interactive Badges SHALL NOT reuse the lifecycle status styling of Clause `5.3.2` unless they filter by that exact `C02 §5.4.1` status. Numeric count badges SHALL use Tabular Numerals (`B03 §5.3.1`).

### 5.4 Confirmation Dialogs, Empty States & Provenance
**5.4.1** Destructive action confirmations SHALL state the target item and permanent consequence (`C03 §5.3.1`) and provide a specific verb-object primary action button (`C03 §5.3.2`).

**5.4.2** Empty states SHALL explain why no items appear (`C03 §5.4.1`) and provide a valid primary recovery action where actionable (`C03 §5.4.2`).

**5.4.3** Read-only or version-pinned records SHALL display a visually distinct provenance callout stating snapshot status and revision requirements without relying on color alone (`B02 §5.5.2`).

### 5.5 Operational Interface Discipline
**5.5.1** Operational interfaces SHALL display active lifecycle states (such as `Open`, `In Review`, `Sync Required`, or `Waived`) using exact `C02 §5.4.1` controlled status indicators (`5.3.2`). Interfaces SHALL NOT use prohibited status synonyms (such as `Pending` per `C02 §5.5.1`). Domain-specific record attributes (such as incomplete, exempt, or locked flags) SHALL render as explicit non-color attribute badges or provenance callouts (`5.4.3`) distinct from controlled lifecycle status badges.

**5.5.2** Operational dashboards SHOULD prioritize open reviews, active assignments, and required user decisions ahead of decorative summary charts (`B05 §5.2.2`).

**5.5.3** Dense work surfaces, forms, and data tables SHALL NOT include decorative waves, orbital rings, or ornamental background graphics (`B04 §5.3.4`).

### 5.6 Modal Dialogs & Command Palette
**5.6.1** Modal dialogs SHALL use the native `dialog` element opened as a modal or an element with `role="dialog"` and `aria-modal="true"`, named by a visible title. Opening a dialog SHALL move focus inside it. While open, `Tab` SHALL cycle within the dialog and `Escape` SHALL close it, so focus is never trapped (`D04 §5.2.2`). Closing SHALL return focus to the control that opened it. Dialog enter and exit transitions SHALL use the `D01 §5.2.4` Motion Tokens.

**5.6.2** A Command Palette SHALL open from both a keyboard shortcut (`Ctrl+K`, or `Cmd+K` on macOS) and a visible control. Its search field SHALL be a `combobox` controlling a `listbox` of results through `aria-activedescendant`. Arrow keys SHALL move the active result, `Enter` SHALL run it, and `Escape` SHALL close the palette (`5.6.1`). Results SHALL be grouped under visible headings, MAY list recently run commands first under the heading `Recent`, and SHALL show an empty state per Clause `5.4.2` when nothing matches.

**5.6.3** Command Palette entries SHALL reuse the verb-object labels of the equivalent buttons (`5.1.1`). Where a command has a keyboard shortcut, the entry SHALL show it as text and the shortcut SHALL work outside the palette.

### 5.7 Subtle Custom Scrollbars
**5.7.1** Scrollable workspace panels and Local Scroll Regions (`D02 §5.4.3`) SHOULD apply subtle custom scrollbars (`8 px` transparent track, `4 px` thumb with `4 px` corner radius and `2 px` transparent inset border, and `scrollbar-gutter: stable`) calibrated to Light, Irvantri, and Dark modes in `AST-D03-01` to prevent horizontal layout shift and preserve dense multi-pane readability.

## 6. Conformance & Verification

A digital component, form, table, dialog, or interface conforms to `D03` if and only if all of the following objective checks pass:

| Check ID | Verification Criterion | Method |
| :--- | :--- | :--- |
| `D03-C1` | Buttons and controls follow `C03` verb-object and sentence-case rules without `OK`, `Yes`, or `Click Here` (`5.1.1`), meet `B04` target-size/spacing/radius rules (`5.1.2`), and distinguish states with visible focus and non-color cues (`5.1.3`). | Component & interaction audit |
| `D03-C2` | Form controls have visible labels rather than placeholder-only labels (`5.2.1`), validation and error text follow `C03` and use `#A42332` rather than `#DE0029` (`5.2.2`), zero stack traces, schemas, or codenames appear (`5.2.3`), and inline validation triggers on blur or submit (`5.2.4`). | Form & error state audit |
| `D03-C3` | Data tables include headers, zero blank cells, shared units, and Tabular Numerals (`5.3.1`), and status indicators use `C02` controlled strings, non-color cues, and zero exclamation marks (`5.3.2`). | Table & status badge audit |
| `D03-C4` | Destructive confirmations state item, consequence, and verb-object action (`5.4.1`), empty states explain absence and provide valid recovery actions (`5.4.2`), and read-only or version-pinned records display non-color provenance callouts (`5.4.3`). | Dialog, empty-state & provenance review |
| `D03-C5` | Operational views display controlled lifecycle states per `C02 §5.4.1` with zero prohibited synonyms, render domain flags (incomplete, exempt, locked) distinct from lifecycle badges (`5.5.1`), and omit decorative background graphics on dense work surfaces (`5.5.3`). | Operational `UI` audit |
| `D03-C6` | Custom Listboxes follow the `listbox` keyboard and focus-return pattern with `44 px` options and non-color selection (`5.2.5`); inputs distinguish Error, Disabled, and Read-only states with non-color cues and decorative leading icons (`5.2.6`); tables in scroll regions keep an opaque sticky header (`5.3.4`); Interactive Badges are stateful `44 px` buttons with a `4 px` radius and non-color on state (`5.3.5`); modal dialogs move, contain, and return focus and close on `Escape` (`5.6.1`); and the Command Palette opens by shortcut and visible control, uses the `combobox`/`listbox` pattern with grouped results and an empty state (`5.6.2`), and reuses button labels and working shortcuts (`5.6.3`). | Keyboard, `ARIA` & `axe-core` audit (`AST-D03-02`) |

Exceptions to any requirement in this standard require a formal, time-boxed waiver approved and logged in accordance with `A04`.

## 7. Linked Artifacts

| Code | Artifact | File | Pinned Version | Status | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `AST-D03-01` | Component Kit Stylesheet (`CSS`) | `02_Assets/AST-D03-01_Component-Kit.css` | `D03 (v2.2)` | `Approved` | Component stylesheet consuming `--is-*` custom properties from `AST-D01-02` with zero raw hexadecimal colors, including the `5.2.5`–`5.2.6`, `5.3.4`–`5.3.5`, and `5.6` components and `D02 §5.4` shell feedback classes |
| `AST-D03-02` | Component Gallery (`HTML`) | `02_Assets/AST-D03-02_Component-Gallery.html` | `D03 (v2.2)` | `Approved` | Reference gallery rendering every `AST-D03-01` component and state, verified by `08_Tools/e2e/verify_component_gallery.mjs` |

## 8. Revision History

| Version | Date | Type | Summary of Changes | Approver |
| :--- | :--- | :--- | :--- | :--- |
| `v2.2.1` | `2026-12-24` | Errata | Issue #368: corrected the tools path in Section 7 to 08_Tools (F-102-02). | Hary Irfantri |
| `v2.2.0` | `2026-12-03` | Minor | Extended Clause 5.1.2 for Desktop Compact Density height tiers and added Section 5.7 Subtle Custom Scrollbars (AST-D03-01). | Hary Irfantri |
| `v2.1.0` | `2026-11-30` | Minor | Added Custom Listbox (5.2.5), input Error/Disabled/Read-only and leading-icon states (5.2.6), sticky table headers in scroll regions (5.3.4), Interactive Badges (5.3.5), and Section 5.6 Modal Dialogs & Command Palette (5.6.1–5.6.3); defined Command Palette, Custom Listbox, and Interactive Badge; added D01 to Section 3; added D03-C6; and re-pinned AST-D03-01 and AST-D03-02 to D03 (v2.1), per REC-A04-030. Radii stay 4 px and pills stay prohibited (B04 §5.2.2). | Hary Irfantri |
| `v2.0.1` | `2026-11-28` | Errata | Registered `AST-D03-01` (`Component-Kit.css`) and `AST-D03-02` (`Component-Gallery.html`) in the `Governs` header and Section 7 per `A01 §5.2.8`, `§5.5.7`, and `REC-A04-016`. | Hary Irfantri |
| `v2.0.0` | `2026-11-25` | Major | Resolved `C02` status conflict by restricting controlled lifecycle badges in `5.5.1` strictly to `C02 §5.4.1` values, prohibiting `Pending`, and separating domain record flags (`incomplete`, `exempt`, `locked`) into distinct non-color badges or provenance callouts; replaced `pending` in `5.5.2`; aligned `5.3.3` with `D02 (v2.0.0)` `320 px` reflow; and updated `D03-C5` per `REC-A04-005` (`F-05`). | Hary Irfantri |
| `v1.1.0` | `2026-11-24` | Minor | Added single primary action (`5.1.4`) and explained disabled control (`5.1.5`) defaults, blur/submit inline validation (`5.2.4`), Compact table summary-card reflow (`5.3.3`), version-pinned provenance callouts (`5.4.3`), Operational Interface Discipline (`5.5.1`–`5.5.3`), `D03-C5`, and `B05`/`D02` references. | Hary Irfantri |
| `v1.0.1` | `2026-11-23` | Errata | Expanded `WCAG` on first occurrence in `5.1.2`, trimmed unused Section 3 references (`Library-Index.md`, `A01`, `A02`, `B01`, `B05`, `C01`, `D01`, `D02`, `D05`), and split long Section 5 sentences per `REC-A04-004` (`F-03`, `F-04`). | Hary Irfantri |
| `v1.0.0` | `2026-11-22` | Major | Initial approved baseline of `D03` (Interface Components & Patterns), locking button/control labeling and state rules, form label and `#A42332` error/validation requirements, data table and `C02` status indicator rules, and destructive confirmation and empty-state patterns. | Hary Irfantri |
| `v0.1.0` | `2026-11-22` | Pre-Release | Initial draft establishing button/control labeling and state rules, form label and `#A42332` error/validation requirements, data table and `C02` status indicator rules, and destructive confirmation and empty-state patterns. | Hary Irfantri |
