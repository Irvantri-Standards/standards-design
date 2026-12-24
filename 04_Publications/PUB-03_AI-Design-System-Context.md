---
version: "alpha"
name: "Irvantri Standards Design System"
description: "Swiss-editorial institutional minimalism for Irvantri Standards Pte. Ltd. Built on generous pure-white negative space, disciplined 75/20/5 neutral-navy-red balance, upright Noto Sans Display and Noto Sans typography, deterministic 4px/4mm grids, restrained 0/4/8/12px radii, and horizontal-hairline-only tables."
colors:
  primary: "#074C96"
  on-primary: "#FFFFFF"
  primary-hover: "#102F60"
  secondary: "#092B55"
  on-secondary: "#FFFFFF"
  accent: "#DE0029"
  surface: "#FFFFFF"
  canvas: "#F8FAFC"
  surface-muted: "#F1F5F9"
  surface-tint: "#EFF6FF"
  bg-control: "#E2E8F0"
  bg-control-hover: "#CBD5E1"
  bg-tint-strong: "#DBEAFE"
  on-bg-control: "#0F172A"
  on-bg-tint-strong: "#092B55"
  border-subtle: "#E2E8F0"
  border-default: "#CBD5E1"
  on-surface: "#0F172A"
  on-surface-muted: "#475569"
  ink-mono: "#000000"
  info: "#074C96"
  info-bg: "#EFF6FF"
  info-border: "#BFDBFE"
  success: "#166534"
  success-bg: "#F0FDF4"
  success-border: "#BBF7D0"
  warning: "#92400E"
  warning-bg: "#FFFBEB"
  warning-border: "#FDE68A"
  error: "#A42332"
  error-bg: "#FEF2F2"
  error-border: "#FECACA"
  neutral: "#475569"
  neutral-bg: "#F1F5F9"
  neutral-border: "#CBD5E1"
  on-error: "#FFFFFF"
  on-info-bg: "#074C96"
  on-success-bg: "#166534"
  on-warning-bg: "#92400E"
  on-error-bg: "#A42332"
  on-neutral-bg: "#475569"
typography:
  slide-title:
    fontFamily: "Noto Sans Display"
    fontSize: "64px"
    fontWeight: 800
    lineHeight: 1.2
    letterSpacing: "-0.03em"
  slide-heading:
    fontFamily: "Noto Sans Display"
    fontSize: "40px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-0.03em"
  headline-lg:
    fontFamily: "Noto Sans Display"
    fontSize: "32px"
    fontWeight: 800
    lineHeight: 1.2
    letterSpacing: "-0.03em"
  headline-kpi:
    fontFamily: "Noto Sans Display"
    fontSize: "28px"
    fontWeight: 800
    lineHeight: 1.2
    letterSpacing: "-0.04em"
  headline-md:
    fontFamily: "Noto Sans Display"
    fontSize: "20px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-0.03em"
  headline-sm:
    fontFamily: "Noto Sans Display"
    fontSize: "16px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "-0.02em"
  body-lg:
    fontFamily: "Noto Sans"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: "0em"
  body-md:
    fontFamily: "Noto Sans"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: "0em"
  body-slide:
    fontFamily: "Noto Sans"
    fontSize: "24px"
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: "0em"
  label-lg:
    fontFamily: "Noto Sans"
    fontSize: "14px"
    fontWeight: 600
    lineHeight: 1.5
    letterSpacing: "0em"
  label-sm:
    fontFamily: "Noto Sans"
    fontSize: "12px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "0.12em"
  code-md:
    fontFamily: "Noto Sans Mono"
    fontSize: "14px"
    fontWeight: 500
    lineHeight: 1.5
    letterSpacing: "0em"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "32px"
  touch: "44px"
  xxl: "48px"
  xxxl: "64px"
rounded:
  none: "0px"
  sm: "4px"
  md: "8px"
  lg: "12px"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    typography: "{typography.label-lg}"
    rounded: "{rounded.sm}"
    padding: "{spacing.md}"
    height: "{spacing.touch}"
  button-primary-hover:
    backgroundColor: "{colors.primary-hover}"
    textColor: "{colors.on-primary}"
    typography: "{typography.label-lg}"
    rounded: "{rounded.sm}"
    padding: "{spacing.md}"
    height: "{spacing.touch}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.secondary}"
    typography: "{typography.label-lg}"
    rounded: "{rounded.sm}"
    padding: "{spacing.md}"
    height: "{spacing.touch}"
  button-secondary-hover:
    backgroundColor: "{colors.surface-tint}"
    textColor: "{colors.secondary}"
    typography: "{typography.label-lg}"
    rounded: "{rounded.sm}"
    padding: "{spacing.md}"
    height: "{spacing.touch}"
  button-disabled:
    backgroundColor: "{colors.surface-muted}"
    textColor: "{colors.neutral}"
    typography: "{typography.label-lg}"
    rounded: "{rounded.sm}"
    padding: "{spacing.md}"
    height: "{spacing.touch}"
  input-default:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.body-md}"
    rounded: "{rounded.sm}"
    padding: "{spacing.md}"
    height: "{spacing.touch}"
  input-error:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.body-md}"
    rounded: "{rounded.sm}"
    padding: "{spacing.md}"
    height: "{spacing.touch}"
  input-disabled:
    backgroundColor: "{colors.surface-muted}"
    textColor: "{colors.neutral}"
    typography: "{typography.body-md}"
    rounded: "{rounded.sm}"
    padding: "{spacing.md}"
    height: "{spacing.touch}"
  input-readonly:
    backgroundColor: "{colors.surface-muted}"
    textColor: "{colors.on-surface}"
    typography: "{typography.body-md}"
    rounded: "{rounded.sm}"
    padding: "{spacing.md}"
    height: "{spacing.touch}"
  listbox-option:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.body-md}"
    rounded: "{rounded.none}"
    padding: "{spacing.md}"
    height: "{spacing.touch}"
  listbox-option-active:
    backgroundColor: "{colors.surface-tint}"
    textColor: "{colors.on-surface}"
    typography: "{typography.body-md}"
    rounded: "{rounded.none}"
    padding: "{spacing.md}"
    height: "{spacing.touch}"
  chip-default:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.label-lg}"
    rounded: "{rounded.sm}"
    padding: "{spacing.sm}"
    height: "{spacing.touch}"
  chip-selected:
    backgroundColor: "{colors.surface-tint}"
    textColor: "{colors.secondary}"
    typography: "{typography.label-lg}"
    rounded: "{rounded.sm}"
    padding: "{spacing.sm}"
    height: "{spacing.touch}"
  dialog:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.body-md}"
    rounded: "{rounded.md}"
    padding: "{spacing.lg}"
  command-palette:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.body-md}"
    rounded: "{rounded.md}"
    padding: "{spacing.md}"
  status-line:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface-muted}"
    typography: "{typography.body-md}"
    rounded: "{rounded.none}"
    padding: "{spacing.sm}"
  card-default:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.body-md}"
    rounded: "{rounded.md}"
    padding: "{spacing.lg}"
  card-canvas:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.on-surface-muted}"
    typography: "{typography.body-md}"
    rounded: "{rounded.md}"
    padding: "{spacing.lg}"
  callout-provenance:
    backgroundColor: "{colors.info-bg}"
    textColor: "{colors.on-surface}"
    typography: "{typography.body-md}"
    rounded: "{rounded.md}"
    padding: "{spacing.md}"
  badge-approved:
    backgroundColor: "{colors.success-bg}"
    textColor: "{colors.on-success-bg}"
    typography: "{typography.label-sm}"
    rounded: "{rounded.sm}"
    padding: "{spacing.xs}"
  badge-in-review:
    backgroundColor: "{colors.info-bg}"
    textColor: "{colors.on-info-bg}"
    typography: "{typography.label-sm}"
    rounded: "{rounded.sm}"
    padding: "{spacing.xs}"
  badge-draft:
    backgroundColor: "{colors.warning-bg}"
    textColor: "{colors.on-warning-bg}"
    typography: "{typography.label-sm}"
    rounded: "{rounded.sm}"
    padding: "{spacing.xs}"
  badge-deprecated:
    backgroundColor: "{colors.error-bg}"
    textColor: "{colors.on-error-bg}"
    typography: "{typography.label-sm}"
    rounded: "{rounded.sm}"
    padding: "{spacing.xs}"
  badge-neutral:
    backgroundColor: "{colors.neutral-bg}"
    textColor: "{colors.on-neutral-bg}"
    typography: "{typography.label-sm}"
    rounded: "{rounded.sm}"
    padding: "{spacing.xs}"
  accent-bar-red:
    backgroundColor: "{colors.accent}"
    rounded: "{rounded.none}"
    height: "{spacing.sm}"
  accent-bar-navy:
    backgroundColor: "{colors.secondary}"
    rounded: "{rounded.none}"
    height: "{spacing.sm}"
  slide-dark:
    backgroundColor: "{colors.secondary}"
    textColor: "{colors.on-secondary}"
    typography: "{typography.body-slide}"
    rounded: "{rounded.none}"
    padding: "{spacing.xxxl}"
  code-inline:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink-mono}"
    typography: "{typography.code-md}"
    rounded: "{rounded.sm}"
    padding: "{spacing.xs}"
---

# PUB-03 — Irvantri Standards AI Design System Context (`DESIGN.md`)

| Field | Value |
| :--- | :--- |
| **Code** | `PUB-03` |
| **Title** | Irvantri Standards AI Design System Context |
| **Deployment Filename** | `DESIGN.md` *(for Superdesign, Google Stitch, external repositories, and coding agents)* |
| **Entity** | Irvantri Standards (`Irvantri Standards Pte. Ltd.`) |
| **Affiliation** | A member of Irvantri Group |
| **Version** | `v1.7.2` |
| **Status** | `Approved` |
| **Effective Date** | `2026-12-24` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Source Standards** | `A01 (v6.0.1)`, `A02 (v6.2.0)`, `A03 (v1.4.0)`, `A04 (v2.0.0)`, `B01 (v2.2.0)`, `B02 (v2.3.0)`, `B03 (v3.0.0)`, `B04 (v1.3.0)`, `B05 (v1.3.0)`, `C01 (v1.1.2)`, `C02 (v2.0.0)`, `C04 (v1.0.2)`, `D01 (v1.4.1)`, `D02 (v2.1.0)`, `D03 (v2.2.1)`, `D04 (v2.0.0)`, `E01 (v2.8.0)`, `E02 (v2.0.0)`, `E04 (v2.4.3)`, `E05 (v2.2.3)` |

> **Precedence Notice (`A01 §5.1.4`, `§5.7.5`):** This compiled publication (`PUB-03`) is an informative Artificial Intelligence (`AI`) design and authoring context compiled on `2026-12-24` from **Standards Design** (`Library-Index.md (v2.8.12)`). Active normative standards (`A01`–`E05`) and `02_Assets/AST-D01-01_Design-Tokens.json` prevail in the event of any conflict between this publication and an underlying standard.

---

## Overview

The **Irvantri Standards Design System** (`C02 §5.3.2`) defines a disciplined Swiss-editorial institutional minimalism grounded in generous negative space, crisp typographic hierarchy, and deterministic geometric alignment across web interfaces, concise pitch decks, and formal documents.

* **Core Brand Pillars:** `Integrity` · `Precision` · `Reliability` · `Progress`
* **Proportional Balance (`B02 §5.4.1`, `E04 §5.2.4`):** `75%` neutral surfaces (`{colors.surface}` / `{colors.canvas}`), `20%` institutional blue and navy (`{colors.secondary}` / `{colors.primary}`), and `5%` **Signal Red** (`{colors.accent}`).
* **Default Theme (`D01 §5.2.3`):** Light mode (`{colors.surface}` primary canvas, `{colors.canvas}` subtle secondary wash, `{colors.on-surface}` body ink). Reserve full-bleed **Deep Navy** (`{colors.secondary}`) strictly for structural section dividers, hero covers, or closing attribution slides.
* **Authoritative Entity & Attribution (`A03 §5.2.1`, `§5.3.3`, `§5.6.1`):**
  * Operating Entity: `Irvantri Standards Pte. Ltd.`
  * Endorsement Line (verbatim): `A member of Irvantri Group`
  * Copyright Footer: `© [YYYY] Irvantri Standards Pte. Ltd. All rights reserved.`

---

## Colors

All digital Hexadecimal (`HEX`) values are written in uppercase with a leading `#` (`B02 §5.1.2`), matching Standard Red-Green-Blue (`sRGB`) tokens in `AST-D01-01_Design-Tokens.json`.

**Table 1.** Primary Brand & Neutral Palette (`B02 §5.1.1`–`§5.2.1`)

| YAML Token | Name | HEX | Red-Green-Blue (`RGB`) | CSS Custom Property | Role |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `{colors.primary}` | **Brand Blue** | `#074C96` | `7, 76, 150` | `--is-color-brand-primary` | Primary buttons, links, active states, eyebrow kickers, focus rings, callout borders |
| `{colors.accent}` | **Signal Red** | `#DE0029` | `222, 0, 41` | `--is-color-brand-accent` | Brand mark and `24%` split accent bar segment; prohibited for text (`B02 §5.3.2`) |
| `{colors.secondary}` | **Deep Navy** | `#092B55` | `9, 43, 85` | `--is-color-brand-deep` | Display headings, wordmark, `76%` split accent bar, dark structural slides |
| `{colors.primary-hover}` | **Royal Navy** | `#102F60` | `16, 47, 96` | `--is-color-brand-secondary` | Primary hover state, secondary dark panels on Deep Navy slides |
| `{colors.surface}` | **Pure White** | `#FFFFFF` | `255, 255, 255` | `--is-color-bg-surface` | Primary page and card surface |
| `{colors.canvas}` | **Canvas Subtle** | `#F8FAFC` | `248, 250, 252` | `--is-color-bg-canvas` | Page canvas, subtle washes, table headers |
| `{colors.surface-muted}` | **Surface Muted** | `#F1F5F9` | `241, 245, 249` | `--is-color-bg-muted` | Disabled controls, neutral containers |
| `{colors.surface-tint}` | **Surface Tint** | `#EFF6FF` | `239, 246, 255` | `--is-color-bg-tint` | Provenance callout wash, secondary button hover |
| `{colors.bg-control}` | **Control Surface** | `#E2E8F0` | `226, 232, 240` | `--is-color-bg-control` | Filled neutral control surface on digital panels (`B02 §5.2.3`) |
| `{colors.bg-control-hover}` | **Control Hover** | `#CBD5E1` | `203, 213, 225` | `--is-color-bg-control-hover` | Hover state for filled neutral digital controls (`B02 §5.2.3`) |
| `{colors.bg-tint-strong}` | **Surface Tint Strong** | `#DBEAFE` | `219, 234, 254` | `--is-color-bg-tint-strong` | Emphasized active tab and selection fill on digital surfaces (`B02 §5.2.3`) |
| `{colors.border-subtle}` | **Border Subtle** | `#E2E8F0` | `226, 232, 240` | `--is-color-border-subtle` | Hairline dividers and table row separators |
| `{colors.border-default}` | **Border Default** | `#CBD5E1` | `203, 213, 225` | `--is-color-border-default` | Decorative card borders and table grids |
| `{colors.on-surface-muted}` | **Text Muted** | `#475569` | `71, 85, 105` | `--is-color-text-muted` | Secondary copy, captions, metadata labels, input borders, and interactive control outlines (`7.58:1` on white) |
| `{colors.on-surface}` | **Text Primary** | `#0F172A` | `15, 23, 42` | `--is-color-text-primary` | Primary body ink (`17.85:1` on white) |
| `{colors.ink-mono}` | **Pure Black** | `#000000` | `0, 0, 0` | `--is-color-text-mono` | High-contrast monospace identifiers and code |

**Table 2.** Five-State Semantic Status Palette (`B02 §5.3.1`, `C02 §5.4.1`, `E02 §5.2.2`)

| Semantic Role | Controlled `C02` Statuses | Foreground | Surface | Border |
| :--- | :--- | :--- | :--- | :--- |
| **Informative** | `Planned`, `In Review` | `{colors.info}` (`#074C96`) | `{colors.info-bg}` (`#EFF6FF`) | `{colors.info-border}` (`#BFDBFE`) |
| **Success** | `Approved` | `{colors.success}` (`#166534`) | `{colors.success-bg}` (`#F0FDF4`) | `{colors.success-border}` (`#BBF7D0`) |
| **Warning** | `Draft`, `Sync Required` | `{colors.warning}` (`#92400E`) | `{colors.warning-bg}` (`#FFFBEB`) | `{colors.warning-border}` (`#FDE68A`) |
| **Danger** | `Deprecated`, Errors | `{colors.error}` (`#A42332`) | `{colors.error-bg}` (`#FEF2F2`) | `{colors.error-border}` (`#FECACA`) |
| **Neutral** | Archived / Inactive / Disabled | `{colors.neutral}` (`#475569`) | `{colors.neutral-bg}` (`#F1F5F9`) | `{colors.neutral-border}` (`#CBD5E1`) |

* **Web Content Accessibility Guidelines (`WCAG`) 2.2 Level AA Contrast (`B02 §5.5.1`, `D04`):** Standard text meets `≥ 4.5:1`; large headings and User Interface (`UI`) borders meet `≥ 3:1`. Every semantic status pairs color with an exact `C02` text label and a `6 px`–`8 px` solid square visual cue.
* **Paired Ink Tokens (`D01 §5.2.5`):** Take text and icon color on a filled or tinted surface from its `on-*` token: `{colors.on-primary}` / `--is-color-on-brand-primary` on Brand Blue, `{colors.on-error}` / `--is-color-on-status-danger` on a Danger fill, `{colors.on-bg-control}` / `--is-color-on-bg-control` on Control Surface / Hover, `{colors.on-bg-tint-strong}` / `--is-color-on-bg-tint-strong` on Surface Tint Strong, and `{colors.on-info-bg}`, `{colors.on-success-bg}`, `{colors.on-warning-bg}`, `{colors.on-error-bg}`, `{colors.on-neutral-bg}` / `--is-color-on-status-[role]-bg` on the five status surfaces. Each pair is verified at `≥ 4.5:1` in light, dark, and Irvantri themes.

---

## Typography

Use exclusively the unified **`SIL OFL-1.1` Noto Sans superfamily** (`06_Dependencies/Fonts/`): upright `Noto Sans Display` for display headings, `Noto Sans` for body copy and interfaces, and `Noto Sans Mono` for codes, versions, and International Organization for Standardization (`ISO`) 8601 dates (`B03 v2.0.0`).

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Display:wght@400;600;700;800&family=Noto+Sans+Mono:wght@400;500;700&family=Noto+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
```

**Table 3.** Role-Based Typographic Scale, generated from `AST-D01-01` (`B03 §5.2.6`, `E04 §5.2.6`)

| YAML Token | Role | Typeface | Size | Weight | Tracking | Line Height | Source Token |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `{typography.slide-title}` | Slide Title (`1920 × 1080`) | `Noto Sans Display` | `64px` | `800` | `-0.03em` | `1.2` | `primitive.font.size.slide-title` |
| `{typography.slide-heading}` | Slide Heading (`1920 × 1080`) | `Noto Sans Display` | `40px` | `700` | `-0.03em` | `1.2` | `primitive.font.size.slide-heading` |
| `{typography.body-slide}` | Slide Body & Captions (`1920 × 1080`) | `Noto Sans` | `24px` (minimum) | `400` | `0em` | `1.5` | `primitive.font.size.slide-body` |
| `{typography.headline-lg}` | Page Title | `Noto Sans Display` | `32px` | `800` | `-0.03em` | `1.2` | `primitive.font.size.page-title-desktop` |
| `{typography.headline-kpi}` | Metric / Key Performance Indicator (`KPI`) | `Noto Sans Display` | `28px` | `800` | `-0.04em` | `1.2` | `primitive.font.size.kpi-desktop` |
| `{typography.headline-md}` | Section Title | `Noto Sans Display` | `20px` | `700` | `-0.03em` | `1.2` | `primitive.font.size.section-title-desktop` |
| `{typography.headline-sm}` | Panel Title | `Noto Sans Display` | `16px` | `700` | `-0.02em` | `1.2` | `primitive.font.size.panel-title` |
| `{typography.body-lg}` | Long-Form Documentation | `Noto Sans` | `16px` (`12 pt`) | `400` | `0em` | `1.5` | `primitive.font.size.body-doc` |
| `{typography.body-md}` | Standard UI & Tables | `Noto Sans` | `14px` (`10.5 pt`) | `400` | `0em` | `1.5` | `primitive.font.size.body-ui` |
| `{typography.label-lg}` | Button & Field Labels | `Noto Sans` | `14px` | `600` | `0em` | `1.5` | `primitive.font.size.body-ui` |
| `{typography.label-sm}` | Eyebrow / Overline (Uppercase) | `Noto Sans` | `12px` | `700` | `0.12em` | `1.2` | `primitive.font.size.eyebrow` |
| `{typography.code-md}` | Codes, Versions, Dates | `Noto Sans Mono` | `14px` | `500` | `0em` | `1.5` | `primitive.font.size.body-ui` |

* **Slide Text (`E04 §5.2.6`):** On `1920 × 1080` slides, use only `{typography.slide-title}`, `{typography.slide-heading}`, and `{typography.body-slide}`. Never set slide text below `24px`.
* **Fallback Stacks (`B03 §5.1.4`):** `'Noto Sans Display', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Liberation Sans', Arial, sans-serif`; `'Noto Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Liberation Sans', Arial, sans-serif`; `'Noto Sans Mono', 'Liberation Mono', 'DejaVu Sans Mono', monospace`.
* **Tabular Numerals & Measure (`B03 §5.2.4`, `§5.3.1`):** Enforce `font-variant-numeric: tabular-nums;` on every table, metric readout, and register. Keep prose columns between `50` and `85` characters per line (`max-width: 72ch`). Restrict ALL CAPS to eyebrows, table headers, codes, and wordmarks (`B03 §5.2.7`).

---

## Layout

* **Spatial Base Unit (`B04 §5.1.1`–`§5.1.2`):** Align all digital screens and `1920 × 1080` slides to the `4px` Base Unit (`{spacing.xs}` through `{spacing.xxxl}`). Align A4 (`210 mm × 297 mm`) formal documents to the `4 mm` Base Unit with `20 mm` L/R and `16 mm` T/B Safe Margins (`24 mm` inner spine margin on covers).
* **Responsive Breakpoints (`D02 §5.1.1`):**
  * `Reflow Minimum:` `320px` (zero horizontal scrolling)
  * `Compact:` `320px`–`767px` (tables convert to stacked cards; touch target gap `≥ 12px`)
  * `Medium:` `768px`–`1279px`
  * `Expanded:` `≥ 1280px` (`1440px` standard content max-width)
* **Minimalist Framing:** Prefer open whitespace, left alignment, and subtle `{colors.canvas}` / `{colors.surface-tint}` surface washes over heavy card borders. Keep running headers and footers rule-free.

---

## Elevation & Depth

Depth is communicated primarily through surface tone contrast (`{colors.surface}` over `{colors.canvas}`) and hairline borders (`1px solid {colors.border-subtle}` or `{colors.border-default}`) rather than heavy drop shadows (`B04 §5.2.3`).

* **Card Elevation (`--is-shadow-card`):** `0 2px 8px rgba(15, 23, 42, 0.06)`
* **Action Elevation (`--is-shadow-action`):** `0 2px 6px rgba(15, 23, 42, 0.12)`
* **Focus Indicator (`D04 §5.2.4`):** `outline: 2px solid #074C96; outline-offset: 3px;`
* **Motion (`B05 §5.4`, `D01 §5.2.4`):** Use only the Motion Tokens: `--is-motion-duration-state-change` (`150ms`: hover, press, toggle), `--is-motion-duration-surface-enter` (`250ms`: dialogs, menus, notices appearing), and `--is-motion-duration-surface-exit` (`150ms`), with `--is-motion-easing-standard`, `--is-motion-easing-enter`, and `--is-motion-easing-exit`. Durations drop to `0ms` under `prefers-reduced-motion: reduce`. Name each animated property and never use `transition: all`. Never add flashing or decorative motion.

---

## Shapes

* **Corner Radii (`B04 §5.2.1` — Strictly Four Increments):**
  * `{rounded.none}` (`0px`): Split accent bars, architectural frames, square badge cues, sharp hairlines
  * `{rounded.sm}` (`4px`): Buttons, inputs, status badges, inline code tags
  * `{rounded.md}` (`8px`): Cards, panels, provenance callouts, status banners
  * `{rounded.lg}` (`12px`): Hero feature containers
* **Signature Split Accent Bar (`B04 §5.3.1`):** Exact **`24%` Signal Red (`{colors.accent}`)** and **`76%` Deep Navy (`{colors.secondary}`)** — either a full-width top edge bar (`2 mm` in A4 `PDF`; `4px`–`8px` on web/slides, red left / navy right) or a vertical left-spine cover bar (`4 mm` in A4 `PDF`; `12px`–`16px` on slides, navy upper / red lower).
* **Icons (`B05 §5.1`):** Geometric line icons on a `24px` grid (`16px` / `20px` / `24px` sizes), uniform `1.5px` or `2px` stroke width, zero multi-color fills.

---

## Components

* **Buttons (`D03`):** `44px` minimum height (`{spacing.touch}`), `{rounded.sm}` (`4px`) radius, `16px`–`20px` horizontal padding. Primary uses `{colors.primary}` background with `{colors.on-primary}` text (hover `{colors.primary-hover}`); Secondary uses `{colors.surface}` with `1px solid {colors.on-surface-muted}` border and `{colors.secondary}` text (hover `{colors.surface-tint}`).
* **Status Badges (`E02 §5.2.2`):** `{rounded.sm}` (`4px`), `1px` semantic border, semantic background tint, `6px` solid square marker (`border-radius: 0`), and exact Title Case `C02` text (`Approved`, `In Review`, `Draft`, `Planned`, `Sync Required`, `Deprecated`).
* **Inputs (`D03 §5.2.6`):** Error uses a `2px` `{colors.error}` border, a glyph, and a message. Disabled uses a dashed border, `{colors.surface-muted}` fill, and helper text naming the prerequisite. Read-only keeps a solid border and `{colors.surface-muted}` fill and stays focusable. Leading icons are decorative (`aria-hidden="true"`, `20px`) and never replace the visible label.
* **Selects (`D03 §5.2.5`):** Prefer the native `select`. A custom listbox uses a trigger button plus `role="listbox"` / `role="option"` with `aria-selected`; supports Arrow keys, `Home`, `End`, `Enter`, `Escape`, and type-ahead; uses `44px` options with a check glyph on the selected option; and returns focus to the trigger.
* **Interactive Badges (`D03 §5.3.5`):** Filter toggles are `button` elements with `aria-pressed`, `44px` tall, `{rounded.sm}` (`4px`), with a check glyph and `2px` `{colors.primary}` border when on. Never pills, and never the lifecycle status colors unless filtering by that exact status. Count badges use `tabular-nums`.
* **Dialogs & Command Palette (`D03 §5.6`):** Use the native `dialog` element with a visible title. Focus moves in, `Tab` stays inside, `Escape` closes, and focus returns to the opener. The command palette opens with `Ctrl+K` / `Cmd+K` and a visible button, uses a `combobox` input driving a grouped `listbox` via `aria-activedescendant`, lists `Recent` first when available, shows an empty state, and reuses button labels and working shortcuts.
* **App Shell Feedback (`D02 §5.4`):** Show steady state (save state, status, counts) in a persistent status line. Confirm actions with a short notice in one polite `role="status"` region that never takes focus, stays at least `5s`, pauses on hover or focus, and never auto-dismisses errors. Multi-pane shells at `≥ 768px` may scroll panes locally; each scroll region is keyboard reachable and named, and tables inside keep a sticky, opaque header row (`D03 §5.3.4`).
* **Provenance Callout (`D03 §5.4.3`):** `{colors.info-bg}` fill (`#EFF6FF`), `4px` left border `{colors.primary}` (`#074C96`), `{rounded.md}` (`8px`) radius, `16px 20px` padding.
* **Minimalist Data Tables (`C04 §5.4`):** Zero vertical gridlines and zero outer box borders. Header row uses `{colors.canvas}` fill, `{colors.secondary}` bold text, and `2px solid {colors.secondary}` bottom border; body rows use `{colors.surface}` fill and `1px solid {colors.border-subtle}` bottom hairline. Never leave cells blank (populate `None` or `—`).
* **Brand Mark Assets (`B01 v2.1.0`):** Source all logos verbatim from approved `02_Assets/` Scalable Vector Graphics (`SVG`) masters (`AST-B01-01` Primary Symbol `≥ 28px`/`12 mm`; `AST-B01-02` White Symbol `≥ 28px`/`12 mm`; `AST-B01-03` Full-Color Parent-Endorsed Lockup `4.15:1` `≥ 260px`/`64 mm`; `AST-B01-04` White Parent-Endorsed Lockup `4.15:1` `≥ 260px`/`64 mm`) with at least `0.25×` Primary Symbol width unobstructed Clear Space on all four sides.
* **Favicons & App Icons (`B01 v2.1.0 §5.3.4`, `§5.4.4`, `§5.6.2`; `B05 §5.1.4`):** Below `28px`, never shrink the Primary Symbol; use `AST-B01-17_Small-Format-Symbol.svg` (`16px`–`27px`, switches to white under `prefers-color-scheme: dark`) or `AST-B01-18_White-Small-Format-Symbol.svg` on dark surfaces. Web pages link `AST-B01-17` as `<link rel="icon" type="image/svg+xml">`, `AST-B01-19_Favicon.ico` as the fallback, and `AST-B01-21_Apple-Touch-Icon.png` as `apple-touch-icon`; web app manifests list `AST-B01-22_App-Icon-192.png` and `AST-B01-23_App-Icon-512.png`. Never redraw the symbol as a `UI` icon or place it in any frame other than the Pure White App Icon Tile.

* **Formal Document Bodies (`E05`, `E01 §5.5.11`–`§5.5.12`):** Author formal documents, covers, and `16:9` decks in **Standards Pageworks** (`REC-A03-001`, `Irvantri-Standards/standards-pageworks`) as Markdown; the authoring environment owns every visual value. Headings: Heading 1 `22pt`/`800` `{colors.secondary}` on a new page, Heading 2 `15pt`/`700`, Heading 3 `12.5pt`/`700`, Heading 4 `12pt`/`700` Text Typeface, numbered `1`, `1.1`, `1.1.1`. Body `12pt`/`1.5`; tables and code `10.5pt`; footnotes and source lines `9pt`. Table captions sit above (`Table N.`), figure captions below (`Figure N.`); every figure needs alternative text. Callouts use GitHub alert syntax (`> [!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]`, `[!CAUTION]`) mapped to the `B02` semantic roles with a text label. Never use raw `HTML`, text colour or font changes, highlight, underline for emphasis, emoji, merged cells, or syntax colouring.

---

## Normative Document Metadata

Authoring tools and agents that produce controlled documents (such as **Standards Pageworks**) apply these rules. They summarize the cited clauses; the clauses prevail.

**Table 4.** Controlled Status Values by Item Class (`C02 §5.4.1`)

| Item Class | Permitted Status Strings |
| :--- | :--- |
| Normative Standards (`A01`–`H99`) | `Planned`, `Draft`, `In Review`, `Approved`, `Deprecated` |
| Master Assets (`AST-`), Executable Templates (`TPL-`), Compiled Publications (`PUB-`) | `Planned`, `Approved`, `Sync Required`, `Deprecated` |
| Governance Records (`REC-`) | `Open`, `Approved`, `Rejected`, `Expired`, `Revoked`, `Closed` |
| Logged Audit Findings (`REC-A04`) | `Open`, `Waived`, `Closed` |

* **Shared drafting (A01 §5.3.6–§5.3.10)** — State the operation, expected result and acceptance conditions in plain text. Label optional examples with their environment and informative status. Cite authority, rationale, scope and alternatives for a mandatory dependency.
* **Informative example for a design client with a token inspector** — Show the color swatch alongside its token name, value, contrast result and source. With the inspector disabled, retain those details, limitations and decisions in text. If measurement is unavailable, report the missing evidence and stop before claiming a pass.
* **Status strings (`C02 §5.4.1`–`§5.4.2`, `E02 §5.2.1`):** Offer only the set for the item's class, in exact Title Case. Never use `WIP`, `Final`, `Pending`, `Active Standard`, or `Retired`. `Sync Required` never applies to a normative standard.
* **Version (`A01 §5.5.1`–`§5.5.2`, `E02 §5.1.1`–`§5.1.2`, `§5.1.4`):** Always `vMAJOR.MINOR.ERRATA`, shown in the mono face on the cover metadata panel and running footer. Pre-release drafts use `v0.Y.0`; the first `Approved` release is `v1.0.0`, so `Approved` with `MAJOR = 0` is invalid.
* **Revision type (`A01 §5.5.3`–`§5.5.5`):** `Major` for any altered or removed `SHALL`, renumbered clause, or invalidated output; `Minor` for new clauses or scope; `Errata` for editorial fixes with no change in meaning; `Pre-Release` for `v0.Y.0` drafts.
* **Dates (`C04 §5.1.1`, `A01 §5.2.7`, `§5.6.1`):** ISO 8601 `YYYY-MM-DD` in every metadata field, register, and revision row. A `Next Review` date falls after the `Effective Date`.
* **Cover metadata (`E01 §5.1.3`, `§5.2.2`):** Record `Version`, `Status`, and dates as above, and keep the Endorsement Line and copyright line (Overview) on the cover, colophon, or running footer. Never leave a required field blank (`C04 §5.4.1`).
* **Revision History (`E02 §5.1.3`, `A01 §5.2.3`):** A reverse-chronological table with `Version`, `Date`, `Type`, `Summary of Changes`, and `Approver`; the newest row equals the header `Version`.
* **Non-Approved marking (`E02 §5.3.1`–`§5.3.2`):** Every non-`Approved` formal document shows the verbatim banner `[STATUS] — [Version] | Non-Binding Working Copy. Do not distribute as an Approved baseline.` on the cover and running header.
* **Waivers (`E02 §5.3.5`):** Deliverables released under an active `A04` waiver show its `Waiver ID` and `Expiry Date`.
* **Exports (`E01 §5.5.6`, `E05 §5.9.2`):** Real exports use the browser print path and file downloads. Never adopt a design-tool rule that forbids `window.print()` or downloads.

---

## Do's and Don'ts

### Do
* Use strictly upright `Noto Sans Display`, `Noto Sans`, and `Noto Sans Mono` across every interface, deck, and document.
* Keep `75%` of layouts neutral white/slate space so `{colors.secondary}` headings and `{colors.primary}` actions anchor visual hierarchy.
* Apply `tabular-nums` to all numeric columns, `KPI` cards, and registers, and use `ISO` 8601 dates (`YYYY-MM-DD`), uppercase `ISO` 4217 currency codes (`SGD 1,200`), and spaced units (`20 mm`, `16px`).
* Write in objective United States English (`en-US`) without contractions in formal documents and pitch decks, and reproduce `C01 §5.5.1` boilerplates verbatim when describing Irvantri Standards.

### Don't
* Never use serif, script, or retired fonts (`Montserrat`, `Inter`, `JetBrains Mono`, `Calibri`, `Arial` as primary).
* Never use **Signal Red (`#DE0029`)** for body copy, links, headings, or error text (use `{colors.error}` `#A42332` for errors and deprecated labels).
* Never use pill-shaped (`9999px`) badges/buttons, neon glows, glassmorphism, multi-stop gradients, or decorative rings/waves on operational work surfaces or tables.
* Never leave table cells blank, invent informal status strings (*WIP*, *Final*, *Done*), display internal project codenames externally, use promotional superlatives (*world-class*, *best-in-class*, *revolutionary*, *cutting-edge*, *seamless*, *unmatched*), or bind `Irvantri Group Pte. Ltd.` in place of `Irvantri Standards Pte. Ltd.`.

---

## Appendix A — Verbatim Corporate Boilerplates (`C01 §5.5.1`)

```text
One-Line Descriptor:
Irvantri Standards develops disciplined operating frameworks, technical standards, and structured systems that turn complex organizational requirements into clear, verifiable execution. A member of Irvantri Group.
```

```text
Short Corporate Description:
Irvantri Standards (Irvantri Standards Pte. Ltd.) builds practical operating standards, governance frameworks, and structured digital and documentation systems. Focused on clarity, traceability, and repeatable execution, Irvantri Standards helps organizations replace ad-hoc work with durable, auditable baselines. A member of Irvantri Group.
```

---

## Appendix B — HTML/CSS-to-PDF Print Shells & `:root` Tokens (`E01 §5.4`, `E04 §5.2`, `AST-D01-01`)

When compiling HyperText Markup Language (`HTML`) and Cascading Style Sheets (`CSS`) exported from **Superdesign** or **Google Stitch** to Portable Document Format (`PDF`) via headless Chromium / Playwright or WeasyPrint, apply the `@page` rules and `:root` custom properties below (derived verbatim from `02_Assets/AST-D01-01_Design-Tokens.json`).

```css
/* Formal A4 Digital Distribution PDF (E01 §5.4) */
@page { size: 210mm 297mm; margin: 16mm 20mm 16mm 20mm; }
@page :first { margin: 16mm 20mm 16mm 24mm; }

/* Concise 16:9 Pitch Deck PDF (E04 §5.2) — use in deck stylesheets instead of A4 */
/* @page { size: 1920px 1080px; margin: 0; } */
/* .slide { width: 1920px; height: 1080px; overflow: hidden; break-after: page; } */

:root {
  --is-color-brand-primary: #074C96;
  --is-color-brand-accent: #DE0029;
  --is-color-brand-deep: #092B55;
  --is-color-brand-secondary: #102F60;
  --is-color-bg-surface: #FFFFFF;
  --is-color-bg-canvas: #F8FAFC;
  --is-color-bg-muted: #F1F5F9;
  --is-color-bg-control: #E2E8F0;
  --is-color-bg-control-hover: #CBD5E1;
  --is-color-bg-tint: #EFF6FF;
  --is-color-bg-tint-strong: #DBEAFE;
  --is-color-border-subtle: #E2E8F0;
  --is-color-border-default: #CBD5E1;
  --is-color-text-primary: #0F172A;
  --is-color-text-muted: #475569;
  --is-color-text-inverse: #FFFFFF;
  --is-color-text-mono: #000000;
  --is-color-status-informative: #074C96;
  --is-color-status-informative-bg: #EFF6FF;
  --is-color-status-informative-border: #BFDBFE;
  --is-color-status-success: #166534;
  --is-color-status-success-bg: #F0FDF4;
  --is-color-status-success-border: #BBF7D0;
  --is-color-status-warning: #92400E;
  --is-color-status-warning-bg: #FFFBEB;
  --is-color-status-warning-border: #FDE68A;
  --is-color-status-danger: #A42332;
  --is-color-status-danger-bg: #FEF2F2;
  --is-color-status-danger-border: #FECACA;
  --is-color-status-neutral: #475569;
  --is-color-status-neutral-bg: #F1F5F9;
  --is-color-status-neutral-border: #CBD5E1;
  --is-font-family-display: 'Noto Sans Display', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Liberation Sans', Arial, sans-serif;
  --is-font-family-text: 'Noto Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Liberation Sans', Arial, sans-serif;
  --is-font-family-mono: 'Noto Sans Mono', 'Liberation Mono', 'DejaVu Sans Mono', monospace;
  --is-radius-none: 0px;
  --is-radius-sm: 4px;
  --is-radius-md: 8px;
  --is-radius-lg: 12px;
  --is-shadow-card: 0 2px 8px rgba(15, 23, 42, 0.06);
  --is-shadow-action: 0 2px 6px rgba(15, 23, 42, 0.12);
  --is-focus-ring-width: 3px;
  --is-focus-ring-offset: 3px;
  --is-focus-ring-color: #074C96;
}
```

---

## Appendix C — Publication Build Manifest & Revision History (`A01 §5.7.5`, `E02 §5.1.3`)

**Table 5.** Publication Build Manifest — `PUB-03` (Compiled `2026-12-24`)

| Series / Layer | Source Items and Exact Versions | Status |
| :--- | :--- | :--- |
| **Master Registers & Assets** | `Library-Index.md (v2.8.12)`, `Dependencies-Manifest.md (v2.1.1)`, `AST-B01-01`–`AST-B01-16` (`B01 (v2.0)`), `AST-B01-17`–`AST-B01-23` (`B01 (v2.1)`), `AST-B01-24` (`B01 (v2.2)`), `AST-D01-01`–`AST-D01-02` (`D01 (v1.4)`), `AST-D03-01`–`AST-D03-02` (`D03 (v2.2)`) | Register in review, others approved |
| **Series A — Governance** | `A01 (v6.0.1)`, `A02 (v6.2.0)`, `A03 (v1.4.0)`, `A04 (v2.0.0)` | Approved |
| **Series B — Visual Foundations** | `B01 (v2.2.0)`, `B02 (v2.3.0)`, `B03 (v3.0.0)`, `B04 (v1.3.0)`, `B05 (v1.3.0)` | `Approved` |
| **Series C — Verbal Standards** | `C01 (v1.1.2)`, `C02 (v2.0.0)`, `C04 (v1.0.2)` | `Approved` |
| **Series D — Digital Systems** | `D01 (v1.4.1)`, `D02 (v2.1.0)`, `D03 (v2.2.1)`, `D04 (v2.0.0)` | `Approved` |
| **Series E — Documents & Print** | `E01 (v2.8.0)`, `E02 (v2.0.0)`, `E04 (v2.4.3)`, `E05 (v2.2.3)` | `Approved` |

**Table 6.** Revision History — `PUB-03`

| Version | Date | Type | Summary of Changes | Approver |
| :--- | :--- | :--- | :--- | :--- |
| `v1.7.2` | `2026-12-24` | Errata | Updated the precedence notice and Table 5 to `Library-Index.md (v2.8.12)` (#376). | Hary Irfantri |
| `v1.7.1` | `2026-12-24` | Errata | Synchronized source standards and Table 5 to `Library-Index.md (v2.8.11)` (issue `#368`). | Hary Irfantri |
| `v1.7.0` | `2026-12-22` | Minor | Added shared drafting and text fallback guidance and synchronized Appendix C with the A01 candidate (#296). | Hary Irfantri |
| `v1.6.7` | `2026-12-20` | Errata | Updated source manifest references for the Library Index continuations and file maintainability policy. | Hary Irfantri |
| `v1.6.6` | `2026-12-20` | Errata | Synchronized source standards and Table 5 manifest to `A01 (v5.0.0)`, `A02 (v6.0.0)`, `A04 (v2.0.0)`, `C02 (v2.0.0)`, `E02 (v2.0.0)`, and `Library-Index.md (v2.7.0)` following Google Drive mirror retirement (issue `#283`). | Hary Irfantri |
| `v1.6.5` | `2026-12-14` | Errata | Refreshed the `A01 (v4.0.0)` and `A02 (v5.0.0)` source references for the controlled documentation and tooling layers (`REC-A04-078`, issue `#246`). | Hary Irfantri |
| `v1.6.4` | `2026-12-13` | Errata | Corrected the compile dates in the precedence notice, build-manifest caption and colophon to the registered date, and the colophon version (inspection finding, issue 230). | Hary Irfantri |
| `v1.6.3` | `2026-12-13` | Errata | Synchronized the source manifest to `A02 (v4.1.0)`: the layout tree no longer lists Scripts/ (REC-A04-075, issue 224). | Hary Irfantri |
| `v1.6.2` | `2026-12-13` | Errata | Synchronized source standards and Table 5 manifest to `A01 (v3.0.1)`, `E01 (v2.7.2)` and `E04 (v2.4.2)`, and updated the Standards Pageworks repository path to `Irvantri-Standards/standards-pageworks` (issue #212). | Hary Irfantri |
| `v1.6.1` | `2026-12-07` | Errata | Synchronized Table 5 manifest to `A04 (v1.3.0)` and `Library-Index.md (v2.5.0)` following the registration of `G03 (v1.0.0)`, `TPL-G03-01` (`Approved`), `REC-A04-044`–`045`, and `REC-G03-001`. | Hary Irfantri |
| `v1.6.0` | `2026-12-07` | Minor | Added digital control and strong-tint tokens (`bg-control`, `bg-control-hover`, `bg-tint-strong`, `on-bg-control`, `on-bg-tint-strong`) per `B02 (v2.3.0)` and `D01 (v1.4.0)`, updated YAML frontmatter, Table 1, Paired Ink note, and Appendix B `:root` tokens, and synchronized source standards, Precedence Notice, and Table 5 manifest to `AST-D01-01`–`02` (`D01 (v1.4)`) and `Library-Index.md (v2.4.0)`. | Hary Irfantri |
| `v1.5.5` | `2026-12-06` | Errata | Synchronized source standards and Table 5 manifest to `E05 (v2.2.2)` (aligned formal document part title from `Contents` to `Table of Contents`). | Hary Irfantri |
| `v1.5.4` | `2026-12-06` | Errata | Synchronized source standards, Precedence Notice, and Table 5 manifest to `A03 (v1.4.0)` and `B01 (v2.2.0)` (Tier 3 Endorsed Sub-Brand Lockup, `REC-A04-041`). | Hary Irfantri |
| `v1.5.3` | `2026-12-06` | Errata | Synchronized source standards, Precedence Notice, and Table 5 manifest to `A01 (v3.0.0)` and `A02 (v4.0.0)` after the Authoring Repository flatten and rename (`REC-A04-040`). | Hary Irfantri |
| `v1.5.2` | `2026-12-05` | Errata | Synchronized source standards, Precedence Notice, and Table 5 manifest to `A02 (v3.0.0)` (Series `G` and `H` activated, `REC-A04-034`), `C02 (v1.4.0)`, and `Library-Index.md (v2.2.0)`. | Hary Irfantri |
| `v1.5.1` | `2026-12-03` | Errata | Updated **Standards Pageworks** repository reference to `haryirfantri/standards-pageworks` and synchronized source standards, Precedence Notice, and Table 5 manifest to `E01 (v2.7.1)`, `E04 (v2.4.1)`, and `Library-Index.md (v2.1.1)` (`REC-A04-033`). | Hary Irfantri |
| `v1.5.0` | `2026-11-30` | Minor | Added the Normative Document Metadata section (Table 4 per-class status sets per `C02 §5.4.1`, and version, revision type, date, cover, revision history, banner, waiver, and export rules citing `A01 §5.5`, `E01 §5.1.3`, `E02`, and `C04 §5.1.1`); added Paired Ink Tokens (`D01 §5.2.5`) to Colors and YAML `on-*` colors with badge text bound to them; replaced the Motion note with the `D01 §5.2.4` Motion Tokens; added input states, custom listbox, Interactive Badges, dialogs and Command Palette (`D03 v2.1.0`), and app shell feedback (`D02 §5.4`) to Components and YAML; renumbered the manifest and revision tables to Tables 5 and 6; and synchronized source standards, Precedence Notice, and Table 5 manifest to `D01 (v1.3.0)`, `D02 (v2.1.0)`, `D03 (v2.2.0)`, and `Library-Index.md (v2.1.0)` (`REC-A04-030`). | Hary Irfantri |
| `v1.4.4` | `2026-11-29` | Errata | Updated Formal Document Bodies authoring note to `Standards Pageworks` (`E01 §5.5.12`) and synchronized source standards, Precedence Notice, and Table 4 manifest to `E01 (v2.7.0)`, `E04 (v2.4.0)`, `E05 (v2.2.1)`, and `Library-Index.md (v2.0.11)`, removing deprecated `TPL-E04-02` (`REC-A04-027`). | Hary Irfantri |
| `v1.4.3` | `2026-11-29` | Errata | Synchronized source standards, Precedence Notice, and Table 4 manifest to `A03 (v1.3.0)`, `C02 (v1.3.0)`, and `Library-Index.md (v2.0.10)` (`REC-A03-001`). | Hary Irfantri |
| `v1.4.2` | `2026-11-29` | Errata | Synchronized source standards, Precedence Notice, and Table 4 manifest to `E04 (v2.3.2)`, `TPL-E04-02` (`E04 (v2.3)`, Approved), and `Library-Index.md (v2.0.9)`. | Hary Irfantri |
| `v1.4.1` | `2026-11-29` | Errata | Synchronized source standards, Precedence Notice, and Table 4 manifest to `E05 (v2.2.0)` (`GOV-01` Export Block codification) and `Library-Index.md (v2.0.8)` (`REC-A04-024`). | Hary Irfantri |
| `v1.4.0` | `2026-11-28` | Minor | Synchronized source standards, Precedence Notice, and Table 4 manifest to `B02 (v2.2.0)` (approved digital dark-surface palette `§5.7`), `D01 (v1.1.0)` (`[data-theme="dark"]` & `prefers-color-scheme: dark`, `space.9`), `D04 (v2.0.0)` (`#66B2FF` dark-surface focus ring), `AST-D01-01`–`02` (`D01 (v1.1)`), and `Library-Index.md (v2.0.5)`. | Hary Irfantri |
| `v1.3.2` | `2026-11-28` | Errata | Synchronized the source standards, Precedence Notice, and Table 4 build manifest to `E01 (v2.6.2)`, `E05 (v2.1.0)`, and `Library-Index.md (v2.0.4)` (`REC-A04-020`). | Hary Irfantri |
| `v1.3.1` | `2026-11-28` | Errata | Synchronized the Precedence Notice and Table 4 build manifest to `Library-Index.md (v2.0.3)`. | Hary Irfantri |
| `v1.3.0` | `2026-11-28` | Minor | Unified Standards Design baseline (`REC-A04-016`): renamed library references to `Standards Design`, removed `border-strong` from YAML frontmatter, Table 1, and Appendix B CSS in favor of **Text Muted** (`{colors.on-surface-muted}` / `#5F6C7E`) per `B02 (v2.0.0)` and `E05 (v2.0.0)`, and synced Table 4 to `Library-Index.md (v2.0.0)` and `AST-D01-02`/`AST-D03-01`–`02`. | Hary Irfantri |
| `v1.2.4` | `2026-11-28` | Errata | Added the Formal Document Bodies component summary from `E05 (v1.0.0)`; synchronized the source standards and Table 4 to `E01 (v2.6.0)`, `E05 (v1.0.0)`, `Dependencies-Manifest.md (v2.1.0)`, and `Library-Index.md (v1.2.25)` (`REC-A04-015`). | Hary Irfantri |
| `v1.2.3` | `2026-11-28` | Errata | Synchronized the source standards and Table 4 to `E01 (v2.5.0)`, `E04 (v2.3.0)`, and `Library-Index.md (v1.2.24)` (`REC-A04-014`). | Hary Irfantri |
| `v1.2.2` | `2026-11-27` | Errata | Synchronized the source standards and Table 4 to `E01 (v2.4.0)` and `Library-Index.md (v1.2.23)` (`REC-A04-013`). | Hary Irfantri |
| `v1.2.1` | `2026-11-27` | Errata | Synchronized the source standards and Table 4 to `B01 (v2.1.0)`, `B05 (v1.2.0)`, and `Library-Index.md (v1.2.22)`, and added favicon and app icon guidance for `AST-B01-17`–`AST-B01-23` (`REC-A04-012`). | Hary Irfantri |
| `v1.2.0` | `2026-11-27` | Minor | Regenerated the front-matter typography and Table 3 from `AST-D01-01`: replaced the unsourced `48px` `headline-display` with `slide-title` (`64px`), added `slide-heading` (`40px`), raised `body-slide` from `22px` to `24px` (`E04 (v2.2.0) §5.2.6`), snapped all line heights to the `1.2` / `1.5` tokens, and removed deck sizes below `24px` (`REC-A04-009` `F-02`); refreshed the source standards and Table 4 to `A04 (v1.2.0)`, `B02 (v1.3.0)`, `E01 (v2.3.0)`, `E04 (v2.2.0)`, and `Library-Index.md (v1.2.20)`. | Hary Irfantri |
| `v1.1.3` | `2026-11-27` | Errata | Moved the secondary button border guidance from `{colors.border-default}` to `{colors.on-surface-muted}` per `B02 (v1.2.0) §5.2.2` (`REC-A04-009` `F-01`), and refreshed Table 4 to `Library-Index.md (v1.2.18)`. | Hary Irfantri |
| `v1.1.2` | `2026-11-27` | Errata | Synchronized to `B02 (v1.2.0)`: added the `border-strong` color token (`#64748B`) for input and control borders, limited `border-default` to decorative uses, and refreshed Table 4 to `Library-Index.md (v1.2.15)` with the compile date corrected to `2026-11-27`. | Hary Irfantri |
| `v1.1.1` | `2026-11-27` | Errata | Refreshed the source standards and Table 4 register references to E01 (v2.2.0), E04 (v2.1.1), and Library-Index.md (v1.2.14). | Hary Irfantri |
| `v1.1.0` | `2026-11-26` | Minor | Added `@google/design.md` / Superdesign-compliant YAML frontmatter (`version`, `name`, `description`, `colors`, `typography`, `spacing`, `rounded`, `components`) starting on line 1, reordered prose into the canonical 8-section `DESIGN.md` structure (`Overview` through `Do's and Don'ts`), and verified WCAG 2.2 Level AA contrast (`≥ 4.5:1`) on every component token pair. | Hary Irfantri |
| `v1.0.0` | `2026-11-26` | Major | Initial approved baseline of `PUB-03` (Irvantri Standards AI Design System Context, external deployment filename `DESIGN.md`), synthesizing live `Approved` Series `A`–`E` standards and `AST-D01-01` tokens. | Hary Irfantri |

---

© 2026 Irvantri Standards Pte. Ltd. All rights reserved. | A member of Irvantri Group
