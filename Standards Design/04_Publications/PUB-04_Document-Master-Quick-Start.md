# PUB-04 — Formal Document Master Quick-Start

| Field | Value |
| :--- | :--- |
| **Code** | `PUB-04` |
| **Title** | Formal Document Master Quick-Start |
| **Entity** | Irvantri Standards (`Irvantri Standards Pte. Ltd.`) |
| **Affiliation** | A member of Irvantri Group |
| **Version** | `v1.2.0` |
| **Status** | `Approved` |
| **Effective Date** | `2026-11-29` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Governing Standards** | `C03 (v1.0.1)`, `C04 (v1.0.2)`, `E01 (v2.7.0)`, `E02 (v1.1.1)`, `E03 (v1.1.1)`, `E04 (v2.4.0)`, `E05 (v2.2.1)` |

---

> **Precedence Notice (`A01 §5.1.4`, `§5.7.5`):** This compiled publication (`PUB-04`) is an informative reference copy compiled on `2026-11-29` from **Standards Design**. Active normative standards prevail in the event of any conflict between this publication and an underlying standard.

---

## 1. What Standards Pageworks Is

**Standards Pageworks** (`REC-A03-001`, `haryirfantri/irvantri`, `apps/Standards-Pageworks/`) is the dedicated offline-capable Progressive Web Application (`PWA`) that makes every formal document, formal cover, and `16:9` presentation (`E01 §5.5.12`, `E04 §5.4.6`). It supersedes the retired single-file `HTML` authoring masters (`TPL-E01-03`, `TPL-E01-06`, and `TPL-E04-02`, archived in `99_Archive/` per `REC-A04-027`). The cover geometry, running header and footer, typography, and colors are locked to canonical `Standards Design` tokens and marks, so every deliverable matches the brand without design work.

## 2. Make a Formal Document in Six Steps

1. Open **Standards Pageworks** (`apps/Standards-Pageworks/`). From Workspace Home, choose **New Formal Document** (or **Load Sample** to inspect every rendered element), or drop a legacy Filled Copy `.html` from retired `TPL-E01-03`, `TPL-E01-06`, or `TPL-E04-02` to migrate it losslessly into your local workspace.
2. Fill **Cover and metadata**. **Document title**, **Identifier**, **Version**, **Issue date**, **Owner** and **Approver** are required. A new document starts as `Draft` at `v0.1.0` (`E02 §5.1.4`).
3. Write the body in **Body** in Markdown, or paste from Word or Google Docs. Pasting keeps headings, lists, tables and images and drops fonts and colors (`E05 §5.1.4`).
4. Read **Preflight / Export checks**. Each blocking item states what to change; press its **Go to** button to jump to the field or the line in the body.
5. Changes autosave locally in IndexedDB; use **Export `.pageworks.json`** (or **Export `.md`**) to share or back up a portable copy (`E01 §5.5.6`).
6. Export the document:
   * **Export Digital A4 PDF** for screen, email and office printing. In the print dialog, choose **Save as PDF** with margins set to **None**. Press **Finish Digital PDF** and select the saved `PDF` to add bookmarks, title, author and `en-US` language offline in the browser with no Python step required (`E05 §5.9.2`; `tools/pdf_finish.py` remains available for command-line workflows).
   * **Press Preview / Export Press HTML** only for an `Approved` document going to a commercial printer. Check the `3 mm` bleed and crop marks with **Press Preview** first. The Owner converts the exported press sheet with `tools/press_export.py`, and an Owner color proof precedes any press run (`E01 §5.3.4`, `E03 §5.4.3`).

## 3. The Five Most Common Export Blocks

**Standards Pageworks** refuses export while any blocking check fails (`E01 §5.5.5`). These five are the most frequent for a new author:

Table: Common export blocks and their fixes

| Message starts with | Why it blocks | Fix |
| :--- | :--- | :--- |
| `Document title is empty` (also Identifier, Owner, Approver) | Cover metadata has no blank required fields (`E01 §5.1.3`). | Fill the named field. |
| `The newest revision history row is …` | The first Revision History row records the current version (`E02 §5.1.3`). | Add a row for the version at the top of **Revision history**, or correct **Version**. |
| `Table N has no caption` or `… the cell is blank` | Tables carry captions and no blank cells (`E05 §5.4.1`, `§5.4.5`). | Add a `Table: caption` line above the table; enter `None` or `—` in empty cells. |
| `Figure N has no alternative text` or `… is not in Images` | Figures are described and stored inside the workspace, which works offline (`E05 §5.6.1`, `E01 §5.5.8`). | Describe the image inside `![...]`; add the file with **Add image** and refer to it by name. |
| `Press files need Approved status` or `… is a raster image` | Press files are for Approved documents and accept vector figures only (`E03 §5.3.1`, `§5.4.2`). | Use **Export Digital A4 PDF** for drafts; replace photos and screenshots with `SVG` figures for press. |

## 4. Where the Rules Live

* Body elements and their styles: `E05` Document Body Elements.
* Cover, header, footer, and authoring environment rules: `E01 §5.1`, `§5.2`, and `§5.5`.
* `16:9` presentations and letterheads: `E04`.
* Status, version and banners: `E02`.
* Print specification: `E03`.

## 5. Publication Build Manifest & Revision History (`A01 §5.7.5`, `E02 §5.1.3`)

### 5.1 Source Manifest (`A01 §5.7.5`)

| Source | Version |
| :--- | :--- |
| `C03` | `v1.0.1` |
| `C04` | `v1.0.2` |
| `E01` | `v2.7.0` |
| `E02` | `v1.1.1` |
| `E03` | `v1.1.1` |
| `E04` | `v2.4.0` |
| `E05` | `v2.2.1` |
| `Library-Index.md` | `v2.0.11` |

### 5.2 Revision History (`E02 §5.1.3`)

| Version | Date | Type | Summary of Changes | Approver |
| :--- | :--- | :--- | :--- | :--- |
| `v1.2.0` | `2026-11-29` | Minor | Updated authoring workflow to **Standards Pageworks** (`v1.0`, `REC-A03-001`, `E01 §5.5.12`, `E04 §5.4.6`) following retirement of `TPL-E01-03`, `TPL-E01-06`, and `TPL-E04-02` (`REC-A04-027`); synced Section 5.1 manifest to `E01 (v2.7.0)`, `E04 (v2.4.0)`, `E05 (v2.2.1)`, and `Library-Index.md (v2.0.11)`. | Hary Irfantri |
| `v1.1.2` | `2026-11-29` | Errata | Refreshed governing standards and Section 5.1 source manifest to `E05 (v2.2.0)` and `Library-Index.md (v2.0.8)` (`REC-A04-024`). | Hary Irfantri |
| `v1.1.1` | `2026-11-29` | Errata | Refreshed Section 5.1 `Library-Index.md` source manifest citation to `v2.0.7` (`REC-A04-023`). | Hary Irfantri |
| `v1.1.0` | `2026-11-28` | Minor | Updated Step 6 to document the built-in browser **Finish digital PDF** control (removing the mandatory Python step for digital releases, closing `REC-A04-017` `U-01`) and refreshed the Section 5 manifest to `E01 (v2.6.2)`, `E05 (v2.1.0)`, and `Library-Index.md (v2.0.4)` (`REC-A04-020`). | Hary Irfantri |
| `v1.0.0` | `2026-11-28` | Major | Initial approved quick-start for `TPL-E01-06` authors: six-step workflow and the five most common export blocks. | Hary Irfantri |
