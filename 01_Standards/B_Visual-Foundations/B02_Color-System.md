# B02 — Color System

| Field | Value |
| :--- | :--- |
| **Code** | `B02` |
| **Version** | `v2.3.0` |
| **Status** | `Approved` |
| **Effective Date** | `2026-12-07` |
| **Next Review** | `2027-03-22` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Supersedes** | `None` |
| **Governs** | `None` |

## 1. Purpose

This standard defines the authoritative brand color palettes, digital and print color specifications, surface and text roles, proportional usage ratios, accessibility contrast thresholds, and color misuse rules for **Irvantri Standards** (`Irvantri Standards Pte. Ltd.`). It ensures visual coherence, print color fidelity, and legible contrast across all digital systems, formal documents, and publications.

## 2. Scope & Applicability

### 2.1 In Scope
This standard applies to:
* All brand marks, lockups, and colorway variants governed by `B01`.
* All digital user interfaces, design tokens, themes, and web properties (`D01`–`D05`).
* All formal documents, covers, headers, footers, presentation masters, and compiled publications (`E01`–`E05`, `PUB-`).
* All commercial print deliverables and vendor proofing specifications (`E03`).

### 2.2 Out of Scope
This standard does not govern:
* Semantic design token naming conventions or code stylesheet packaging (governed by `D01`, which implements the values defined here).
* Data visualization chart palettes or technical diagram stroke styling (governed by `B05`, which extends this palette).
* Third-party client or partner brand colors displayed in `Tier 4` Co-Branded deliverables (`A03 §5.5`).

## 3. Normative References

The following documents are referenced in this standard. For undated references, the latest approved edition applies.
* `A04` — Compliance, Reviews & Exceptions.
* `B01` — Marks & Lockups.
* `B04` — Grids, Spacing & Graphic Devices.
* `C02` — Terminology & Controlled Vocabulary.
* `C03` — Technical & User Experience (UX) Writing.
* `D01` — Design Tokens & Architecture.
* `D02` — Responsive Shells & Navigation.
* `D03` — Interface Components & Patterns.
* `D04` — Accessibility & Usability.
* `E01` — Formal Document Layout.
* `E03` — Print & Production Specifications.
* `E04` — Correspondence & Presentations.
* `E05` — Document Body Elements.

## 4. Terms & Definitions

For terms shared across the library, refer to `C02` and `B01`. For the purposes of this standard, the following definitions apply:
* **Accent Color:** A high-chroma brand color reserved for focal visual markers, active indicators, and restrained brand emphasis rather than large background fills.
* **Contrast Ratio:** The relative luminance ratio between foreground text or graphic elements and their immediate background surface, calculated per Web Content Accessibility Guidelines (`WCAG`) 2.2.
* **Neutral Scale:** A calibrated sequence of low-chroma slate and gray tones governing page surfaces, borders, dividers, and body typography.
* **Primary Brand Palette:** The core institutional blue, navy, and signal red colors that establish the visual identity of Irvantri Standards.
* **Semantic Color:** A functional color assigned to communicate system state (`Informative`, `Success`, `Warning`, `Danger`, or `Neutral`) independently of decorative branding.

## 5. Requirements

### 5.1 Primary Brand Palette
**5.1.1** All brand expressions, digital interfaces (`D01`), and print materials (`E03`) SHALL use the exact Hexadecimal (`HEX`), Red-Green-Blue (`RGB`), and Cyan-Magenta-Yellow-Key (`CMYK`) values defined below (`C02 §5.2.3`):

| Color Name | Role | HEX | RGB | CMYK (ISO Coated v2) |
| :--- | :--- | :--- | :--- | :--- |
| **Brand Blue** | Primary interactive & identity anchor | `#074C96` | `7, 76, 150` | `98, 73, 7, 0` |
| **Signal Red** | Brand accent & signature rule marker | `#DE0029` | `222, 0, 41` | `4, 100, 84, 0` |
| **Deep Navy** | Primary structural dark & formal header ink | `#092B55` | `9, 43, 85` | `100, 85, 35, 30` |
| **Royal Navy** | Secondary dark surface & hover/active state | `#102F60` | `16, 47, 96` | `98, 82, 28, 22` |

**5.1.2** Digital `HEX` values SHALL be written in uppercase (`#074C96`) with a leading `#` symbol in specifications and token schemas (`D01`).

**5.1.3** Commercial offset and digital print production (`E03`) SHALL use the International Organization for Standardization (`ISO`) Coated v2 `CMYK` builds in Clause `5.1.1` rather than automated `RGB`-to-`CMYK` software conversions.

### 5.2 Neutral Surface & Typography Scale
**5.2.1** Interfaces (`D01`, `D02`, and `D03`) and formal documents (`E01`, `E05`) SHALL use the calibrated neutral scale below for backgrounds, borders, and typography:

| Neutral Token Role | HEX | RGB | Permitted Application |
| :--- | :--- | :--- | :--- |
| **Pure White** | `#FFFFFF` | `255, 255, 255` | Primary page canvas, cards, and reversed marks (`B01 §5.4.1`) |
| **Canvas Subtle** | `#F8FAFC` | `248, 250, 252` | Secondary panel backgrounds, table headers, and code blocks |
| **Surface Muted** | `#F1F5F9` | `241, 245, 249` | Hover fills, subtle badges, and alternating row surfaces |
| **Surface Tint** | `#EFF6FF` | `239, 246, 255` | Interactive hover washes, active navigation fills, and provenance callout surfaces |
| **Border Subtle** | `#E2E8F0` | `226, 232, 240` | Hairline structural dividers, table row rules, and secondary container borders |
| **Border Default** | `#CBD5E1` | `203, 213, 225` | Decorative hairline rules, table grids, and card borders |
| **Text Muted** | `#5F6C7E` | `95, 108, 126` | Secondary metadata, captions, helper text, form input borders, selectable-control outlines, and structural document strokes on light surfaces |
| **Text Primary** | `#0F172A` | `15, 23, 42` | Body copy, headings, and primary User Interface (`UI`) labels on light surfaces |
| **Pure Black** | `#000000` | `0, 0, 0` | Monochrome single-ink print reproduction (`B01 §5.4.1`, `E03`) |

**5.2.2** Input and control boundaries SHALL use **Text Muted** (`#5F6C7E`, `5.34:1` on white) to meet the `3.0:1` non-text contrast minimum (`5.5.1`). **Border Default** (`#CBD5E1`) measures `1.48:1` on white and SHALL NOT serve that purpose.

**5.2.3** Digital authoring workspaces and multi-pane applications (`D01`) MAY apply the digital-only control and selection surface tokens below for low-brightness UI hierarchy without altering `5.2.1` or `5.6.1` print builds:

| Digital Control Role | HEX | RGB | Permitted Digital Application |
| :--- | :--- | :--- | :--- |
| **Control Surface** | `#E2E8F0` | `226, 232, 240` | Filled neutral control surface on light digital panels (`14.48:1` with Text Primary; reuses `5.2.1` Border Subtle) |
| **Control Hover** | `#CBD5E1` | `203, 213, 225` | Hover state for filled neutral controls (`12.02:1` with Text Primary; reuses `5.2.1` Border Default) |
| **Surface Tint Strong** | `#DBEAFE` | `219, 234, 254` | Active tab, selected item, and emphasized tint fill on light digital surfaces (`11.56:1` with Deep Navy) |

### 5.3 Semantic & Status Color Palette
**5.3.1** System status badges, validation alerts, and feedback banners (`C03 §5.2`–`§5.3`, `D03`) SHALL use the semantic palette below:

| Semantic State | Foreground / Fill HEX | RGB | Subtle Surface HEX | Border HEX |
| :--- | :--- | :--- | :--- | :--- |
| **Informative** | `#074C96` | `7, 76, 150` | `#EFF6FF` | `#BFDBFE` |
| **Success** | `#166534` | `22, 101, 52` | `#F0FDF4` | `#BBF7D0` |
| **Warning** | `#92400E` | `146, 64, 14` | `#FFFBEB` | `#FDE68A` |
| **Danger** | `#A42332` | `164, 35, 50` | `#FEF2F2` | `#FECACA` |
| **Neutral** | `#475569` | `71, 85, 105` | `#F1F5F9` | `#CBD5E1` |

**5.3.2** Raw **Signal Red** (`#DE0029`) SHALL NOT be used for body text, form validation messages, or error text on white (`#FFFFFF`) or light neutral surfaces (`#F8FAFC`, `#F1F5F9`). Error and danger text SHALL use **Danger** (`#A42332`) (`D04`).

> **Informative Note:** **Signal Red** reaches `5.07:1` on white and meets `WCAG` 2.2 Level AA. **Danger** is required so error meaning stays distinct from the brand accent and keeps a wider margin (`7.33:1` on white).

### 5.4 Proportional Color Ratios & Surface Rules
**5.4.1** Page compositions, presentation slides (`E04`), and publications (`PUB-`) SHOULD target a `75%` light neutral (`#FFFFFF` / `#F8FAFC`), `20%` blue or navy (`#074C96` / `#092B55`), and `5%` **Signal Red** (`#DE0029`) balance.

**5.4.2** **Signal Red** (`#DE0029`) SHALL be restricted to brand mark elements (`B01 §5.4.1`), signature accent rules (`E01`), and focused active markers. It SHALL NOT be used as a full-page background fill or primary body text color.

**5.4.3** Unapproved gradients, neon hues, drop-shadow color tints, and ad-hoc hex values outside Clauses `5.1.1`, `5.2.1`, `5.2.3`, `5.3.1`, `5.7.1`–`5.7.4`, and `5.8.1` SHALL NOT be introduced into brand templates (`TPL-`) or user interfaces (`D01`).

**5.4.4** Subtle neutral elevation shadows defined in `B04 §5.2.3` MAY be applied to cards and primary action buttons when zero unapproved color tints are introduced.

### 5.5 Accessibility Contrast & Non-Color Indicators
**5.5.1** All text and essential `UI` components SHALL meet or exceed `WCAG` 2.2 Level AA luminance contrast minimums (`D04`):
* Normal body text (under `18 pt` or `24 px` regular) SHALL achieve at least a `4.5:1` contrast ratio against its background.
* Large text (`18 pt` / `24 px` regular or `14 pt` / `18.66 px` bold and above) and non-text `UI` boundaries SHALL achieve at least a `3.0:1` contrast ratio.

**5.5.2** Semantic state communication in interfaces and status badges (`C02 §5.4.1`, `D03`) SHALL NOT rely on color alone. Every color-coded status indicator SHALL pair color with an explicit text label, icon, or status glyph.

### 5.6 Print Builds for Neutral & Semantic Colors
**5.6.1** Print production (`E03`) of the neutral scale (`5.2.1`) and semantic palette (`5.3.1`) SHALL use the `ISO` Coated v2 `CMYK` builds below. Automated `RGB`-to-`CMYK` conversions SHALL NOT be used (`5.1.3`, `E03 §5.3.1`). **Informative** foreground uses the **Brand Blue** build (`5.1.1`).

| Color Name | Source Clause | HEX | CMYK (ISO Coated v2) | ΔE76 | Note |
| :--- | :--- | :--- | :--- | ---: | :--- |
| **Pure White** | `5.2.1` | `#FFFFFF` | `0, 0, 0, 0` | `0.0` | Unprinted paper |
| **Canvas Subtle** | `5.2.1` | `#F8FAFC` | `3, 2, 1, 0` | `0.0` |  |
| **Surface Muted** | `5.2.1` | `#F1F5F9` | `7, 3, 2, 0` | `1.3` | Also Neutral subtle surface |
| **Surface Tint** | `5.2.1` | `#EFF6FF` | `7, 2, 0, 0` | `1.0` | Also Informative subtle surface |
| **Border Subtle** | `5.2.1` | `#E2E8F0` | `14, 7, 4, 0` | `0.4` |  |
| **Border Default** | `5.2.1` | `#CBD5E1` | `24, 12, 8, 0` | `1.1` | Also Neutral border |
| **Text Muted** | `5.2.1` | `#5F6C7E` | `40, 20, 0, 60` | `1.2` | K-heavy |
| **Text Primary** | `5.2.1` | `#0F172A` | `80, 40, 0, 100` | `7.4` | K-heavy; screen value is darker than press black |
| **Pure Black** | `5.2.1` | `#000000` | `0, 0, 0, 100` | `n/a` | K-only (`E03 §5.3.2`) |
| **Success** | `5.3.1` | `#166534` | `85, 10, 95, 50` | `0.0` |  |
| **Success Surface** | `5.3.1` | `#F0FDF4` | `6, 0, 7, 0` | `3.1` |  |
| **Success Border** | `5.3.1` | `#BBF7D0` | `35, 0, 35, 0` | `12.1` | Outside the press gamut; closest printable build |
| **Warning** | `5.3.1` | `#92400E` | `0, 75, 100, 45` | `4.7` |  |
| **Warning Surface** | `5.3.1` | `#FFFBEB` | `0, 2, 11, 0` | `1.0` |  |
| **Warning Border** | `5.3.1` | `#FDE68A` | `2, 7, 57, 0` | `0.4` |  |
| **Danger** | `5.3.1` | `#A42332` | `7, 99, 73, 33` | `1.5` |  |
| **Danger Surface** | `5.3.1` | `#FEF2F2` | `0, 7, 4, 0` | `0.0` |  |
| **Danger Border** | `5.3.1` | `#FECACA` | `0, 29, 16, 0` | `2.1` |  |
| **Neutral** | `5.3.1` | `#475569` | `50, 25, 0, 70` | `1.2` | K-heavy |
| **Informative Border** | `5.3.1` | `#BFDBFE` | `29, 9, 0, 0` | `4.2` |  |

> **Informative Note:** Each build was set once from the `sRGB` value using the `ISO` Coated v2 profile in `06_Dependencies/Color-Profiles/ISOcoated_v2_eci.icc`. The conversion used relative colorimetric intent (littleCMS) and whole-percentage rounding. ΔE76 is the 1976 color difference between the screen color and the press simulation. Dark text builds are K-heavy to limit registration blur in small type. **Text Primary** and **Success Border** sit outside the press gamut, so their builds are the closest printable match. Brand builds in `5.1.1` are unchanged; changing them requires a Color Proof (`E03 §5.4.3`).

### 5.7 Dark-Surface Palette & Pairing Rules
**5.7.1** Digital interfaces implementing the approved dark theme (`D01 §5.2.3`) SHALL use the calibrated dark-surface neutral and interactive scale below:

| Color Name | HEX | RGB | Permitted Application |
| :--- | :--- | :--- | :--- |
| **Dark Canvas** | `#0B1120` | `11, 17, 32` | Primary dark page canvas and inverse ink on luminous dark-theme primary or danger buttons |
| **Dark Surface** | `#111C2E` | `17, 28, 46` | Elevated dark panels, cards, dialogs, tables, and form inputs |
| **Dark Surface Muted** | `#1A2740` | `26, 39, 64` | Hover fills, disabled surfaces, and subtle dark containers |
| **Dark Surface Control** | `#22324D` | `34, 50, 77` | Filled neutral control surface on dark panels (`12.30:1` with Canvas Subtle) |
| **Dark Surface Control Hover** | `#2B3E5E` | `43, 62, 94` | Hover state for filled neutral controls on dark panels (`10.28:1` with Canvas Subtle) |
| **Dark Surface Tint** | `#163058` | `22, 48, 88` | Secondary button hover washes, active navigation fills, and dark provenance callouts (`12.56:1` with Canvas Subtle) |
| **Dark Surface Tint Strong** | `#1D3E72` | `29, 62, 114` | Emphasized dark selection, active tab, and callout surface (`8.58:1` with Border Subtle `#E2E8F0`) |
| **Dark Border Subtle** | `#263957` | `38, 57, 87` | Hairline structural dividers and dark table row rules (`1.47:1` on Dark Surface) |
| **Dark Border Default** | `#3B5275` | `59, 82, 117` | Decorative dark card and table borders (`2.16:1` on Dark Surface; non-control only) |
| **Dark Text Muted** | `#A3B3C9` | `163, 179, 201` | Secondary metadata, helper text, and input or control boundaries on dark surfaces (`8.01:1` on Dark Surface) |
| **Brand Blue Dark** | `#66B2FF` | `102, 178, 255` | Interactive links, primary button fill, and `2 px` Focus Indicators on dark surfaces (`7.63:1` on Dark Surface, `6.30:1` on Deep Navy) |
| **Brand Blue Dark Hover** | `#93C5FD` | `147, 197, 253` | Hover fill for dark-theme primary actions (`10.44:1` with Dark Canvas ink) |
| **Signal Red Dark** | `#FF4D6D` | `255, 77, 109` | Dark-surface signature accent rules and active markers (`5.32:1` on Dark Surface, `4.39:1` on Deep Navy) |

> **Informative Note:** Primary dark-surface body copy uses **Canvas Subtle** (`#F8FAFC`, `16.33:1` on Dark Surface), and dark-theme secondary button labels and provenance headings use **Border Subtle** (`#E2E8F0`, `13.86:1` on Dark Surface) from Clause `5.2.1`.

**5.7.2** Dark-theme status badges, validation alerts, and feedback banners SHALL use the semantic dark palette below:

| Semantic State | Foreground / Fill HEX | RGB | Subtle Surface HEX | Border HEX |
| :--- | :--- | :--- | :--- | :--- |
| **Informative Dark** | `#66B2FF` | `102, 178, 255` | `#0E223D` | `#25568E` |
| **Success Dark** | `#6EE7A8` | `110, 231, 168` | `#0C291C` | `#1F6E47` |
| **Warning Dark** | `#FCD34D` | `252, 211, 77` | `#2E1F08` | `#8A5A12` |
| **Danger Dark** | `#FF8A96` | `255, 138, 150` | `#351218` | `#8F2D3A` |
| **Neutral Dark** | `#CBD5E1` | `203, 213, 225` | `#1E293B` | `#475569` |

**5.7.3** On dark surfaces (`5.7.1`) and **Deep Navy** (`#092B55`):
* Raw light-mode **Brand Blue** (`#074C96`, `1.67:1` on Deep Navy) SHALL NOT be used for text, links, or Focus Indicators; interfaces SHALL use **Brand Blue Dark** (`#66B2FF`, `6.30:1` on Deep Navy, `7.63:1` on Dark Surface).
* Raw **Signal Red** (`#DE0029`, `2.78:1` on Deep Navy) SHALL NOT be used for non-text accent markers or rules; interfaces SHALL use **Signal Red Dark** (`#FF4D6D`, `4.39:1` on Deep Navy, `5.32:1` on Dark Surface) and SHALL keep it out of body and error text (`5.3.2`, `5.4.2`).
* Input and selectable-control boundaries SHALL use **Dark Text Muted** (`#A3B3C9`, `8.01:1` on Dark Surface) rather than **Dark Border Default** (`#3B5275`).

**5.7.4** Digital authoring workspaces implementing high-duration dark reading surfaces MAY use the calibrated workspace palette tokens below (all exceeding `WCAG` 2.2 Level AA contrast):

| Role | HEX | RGB | Approved Digital Role |
| :--- | :--- | :--- | :--- |
| **Dark Workspace Text** | `#DCE3F0` | `220, 227, 240` | Softened high-legibility dark body ink (`13.25:1` on Dark Surface) |
| **Dark Workspace Muted** | `#A7B2C6` | `167, 178, 198` | Secondary workspace metadata on dark surfaces (`7.99:1` on Dark Surface) |
| **Dark Workspace Tint** | `#163058` | `22, 48, 88` | Active dark workspace tint and hero background |
| **Dark Workspace On-Tint** | `#D6E3FF` | `214, 227, 255` | High-contrast ink on Dark Workspace Tint |
| **Dark Workspace Hover** | `#AAC7FF` | `170, 199, 255` | Secondary dark primary hover fill |
| **Dark Danger Surface Soft** | `#4A181C` | `74, 24, 28` | Dark danger badge and callout background |
| **Dark Danger Text Soft** | `#FFDAD6` | `255, 218, 214` | Dark danger badge ink (`11.30:1` on `#4A181C`) |
| **Dark Success Surface Soft** | `#133224` | `19, 50, 36` | Dark success badge and callout background |
| **Dark Warning Surface Soft** | `#36260E` | `54, 38, 14` | Dark warning badge and callout background |
| **Dark On-Danger Deep** | `#410002` | `65, 0, 2` | Inverse ink on luminous dark danger fills |
| **Light Neutral Deep** | `#424751` | `66, 71, 81` | High-contrast light neutral badge and muted surface ink (`8.51:1` on `#F1F5F9`) |
| **Light Success Surface Soft** | `#ECFDF3` | `236, 253, 243` | Soft light success badge surface |
| **Light Danger Surface Soft** | `#FFEDEA` | `255, 237, 234` | Soft light danger badge surface |
| **Light Danger Text Deep** | `#93000A` | `147, 0, 10` | Deep light danger badge ink on `#FFEDEA` |

**5.7.5** Dark-surface palette values (`5.7.1`–`5.7.4`) apply exclusively to digital screen themes (`D01`). Commercial print production (`E03`) remains strictly governed by Clauses `5.1.1` and `5.6.1`.

### 5.8 Irvantri Brand-Surface Theme Palette (`[data-theme="irvantri"]`)
**5.8.1** Digital interfaces implementing the approved optional **Irvantri** brand theme (`D01 §5.2.3`) SHALL use the calibrated tonal cobalt surface scale below:

| Role | HEX | RGB | Approved Digital Role |
| :--- | :--- | :--- | :--- |
| **Irvantri Hero** | `#073A7A` | `7, 58, 122` | Primary hero banner fill (`11.08:1` with Pure White text) |
| **Irvantri Top Bar** | `#D3E1F8` | `211, 225, 248` | Tonal application top bar and active rail tint (`10.68:1` with Deep Navy ink) |
| **Irvantri Top Bar Border** | `#A3BCE0` | `163, 188, 224` | Structural divider for Irvantri top bars |
| **Irvantri Rail Surface** | `#E2EDFA` | `226, 237, 250` | Left and right workspace rails (`15.07:1` with Text Primary) |
| **Irvantri Rail Border** | `#B8CCE8` | `184, 204, 232` | Structural divider for Irvantri rails |
| **Irvantri Control Surface** | `#D5E3F7` | `213, 227, 247` | Filled neutral control surface on Irvantri panels (`13.74:1` with Text Primary) |
| **Irvantri Control Hover** | `#C0D4F2` | `192, 212, 242` | Hover state for filled neutral controls on Irvantri panels (`11.85:1` with Text Primary) |
| **Irvantri Tint Strong** | `#C5D9F8` | `197, 217, 248` | Emphasized Irvantri selection and active tab surface (`9.85:1` with Deep Navy ink) |
| **Irvantri Table Header** | `#EBF2FC` | `235, 242, 252` | Tonal table header surface |
| **Irvantri Canvas** | `#EEF4FC` | `238, 244, 252` | Primary Irvantri workspace canvas (`16.14:1` with Text Primary) |

## 6. Conformance & Verification

A digital interface, token file, publication, or print deliverable conforms to `B02` if and only if all of the following objective checks pass:

| Check ID | Verification Criterion | Method |
| :--- | :--- | :--- |
| `B02-C1` | Brand colors match exact `HEX`, `RGB`, and `ISO` Coated v2 `CMYK` builds (`5.1.1`, `5.1.3`), with uppercase `#RRGGBB` syntax (`5.1.2`), and print files use only the `5.1.1` and `5.6.1` `CMYK` builds. | Token & prepress audit |
| `B02-C2` | Neutral surfaces and typography use only calibrated neutral scale tokens (`5.2.1`, `5.2.3`), input and control boundaries use **Text Muted** (`5.2.2`), with zero ad-hoc hex values in templates or interfaces (`5.4.3`). | Stylesheet & layout lint |
| `B02-C3` | Semantic alerts and status indicators use the approved semantic palette (`5.3.1`), and error text uses `#A42332` rather than `#DE0029` (`5.3.2`). | `UI` & contrast inspection |
| `B02-C4` | **Signal Red** (`#DE0029`) is restricted to approved mark, rule, and accent roles (`5.4.2`). | Visual & layout review |
| `B02-C5` | All text (`4.5:1`) and large text / `UI` controls (`3.0:1`) satisfy `WCAG` 2.2 Level AA contrast (`5.5.1`), and status badges include non-color text or icon cues (`5.5.2`). | Accessibility contrast audit |
| `B02-C6` | Dark-theme interfaces use only the `5.7.1`–`5.7.2` dark palette, pair **Brand Blue Dark** (`#66B2FF`), **Signal Red Dark** (`#FF4D6D`), and **Dark Text Muted** (`#A3B3C9`) per `5.7.3`, and satisfy `5.5.1` contrast across all dark surfaces. | Dark-theme token & contrast audit |

Exceptions to any requirement in this standard require a formal, time-boxed waiver approved and logged in accordance with `A04`.

## 7. Linked Artifacts

None.

## 8. Revision History

| Version | Date | Type | Summary of Changes | Approver |
| :--- | :--- | :--- | :--- | :--- |
| `v2.3.0` | `2026-12-07` | Minor | Add digital-only control and strong-tint surfaces (5.2.3) and widen Dark (5.7.1) and Irvantri (5.8.1) surface/border steps for low-brightness contrast. | Hary Irfantri |
| `v2.2.0` | `2026-12-03` | Minor | Added Section 5.8 Irvantri Brand-Surface Theme Palette and Clause 5.7.4 calibrated workspace palette tokens; updated focus ring reference to 2 px. | Hary Irfantri |
| `v2.1.0` | `2026-11-28` | Minor | Added Section 5.7 (5.7.1–5.7.4) defining the calibrated digital dark-surface neutral, interactive, and semantic palettes plus dark-surface pairing rules for Brand Blue Dark (#66B2FF), Signal Red Dark (#FF4D6D), and Dark Text Muted (#A3B3C9) on dark surfaces and Deep Navy; extended 5.4.3 and added Check B02-C6. | Hary Irfantri |
| `v2.0.0` | `2026-11-28` | Major | Standardized interactive control boundaries and document strokes on **Text Muted** (`#5F6C7E`, `5.34:1` on white) in `5.2.1`, `5.2.2`, and `B02-C2`, retiring the separate **Border Strong** (`#64748B`) neutral entry from `5.2.1` and `5.6.1` while retaining all other `5.6.1` fixed `ISO` Coated v2 `CMYK` builds, and added `E05` to Sections 2.1, 3, and 5.2.1 per `REC-A04-016`. | Hary Irfantri |
| `v1.3.0` | `2026-11-27` | Minor | Added `5.6.1` fixed `ISO` Coated v2 `CMYK` builds for the neutral scale and semantic palette, measured against the library color profile, and extended `B02-C1`, per `REC-A04-009` (`U-01`). | Hary Irfantri |
| `v1.2.0` | `2026-11-27` | Minor | Added **Border Strong** (`#64748B`, `4.76:1` on white) for input and control boundaries (`5.2.1`, `5.2.2`), limited **Border Default** to decorative uses after it measured `1.48:1` against the `3.0:1` non-text minimum (`5.5.1`), corrected the `5.3.2` rationale (**Signal Red** meets `WCAG` AA; **Danger** is kept for semantic distinction), and extended `B02-C2`. | Hary Irfantri |
| `v1.1.1` | `2026-11-25` | Errata | Added `D02` to Section 3 normative references (covering `D01`–`D03` in `5.2.1`), tightened `5.4.1` below 30 words, and confirmed `D03 (v2.0.0)` alignment per `REC-A04-005` (`F-09`, `F-10`). | Hary Irfantri |
| `v1.1.0` | `2026-11-24` | Minor | Added `Surface Tint` (`#EFF6FF`) and `Border Subtle` (`#E2E8F0`) neutral tokens (`5.2.1`), added the fifth `Neutral` semantic status row (`#475569` / `#F1F5F9` / `#CBD5E1`) (`5.3.1`), added subtle neutral elevation allowance (`5.4.4`), expanded `ISO` and `UI` on first occurrence, and aligned Section 3 normative references. | Hary Irfantri |
| `v1.0.0` | `2026-11-22` | Major | Initial approved baseline of `B02` (Color System), locking the Primary Brand Palette (`HEX`, `RGB`, and `ISO` Coated v2 `CMYK`), Neutral Scale, Semantic Status Palette (`#A42332` Danger), proportional usage ratios, `WCAG` 2.2 Level AA contrast rules, and non-color status cue requirements. | Hary Irfantri |
| `v0.1.0` | `2026-11-22` | Pre-Release | Initial draft establishing the Primary Brand Palette (`HEX`, `RGB`, and `ISO` Coated v2 `CMYK`), Neutral Scale, Semantic Status Palette (`#A42332` Danger), proportional usage ratios, `WCAG` 2.2 Level AA contrast rules, and non-color status cue requirements. | Hary Irfantri |
