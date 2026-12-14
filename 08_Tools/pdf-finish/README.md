<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Tools](../README.md) / Browser PDF finisher

# Browser PDF finisher

[pdf-finish.js](pdf-finish.js) is the browser-side PDF finishing script for HTML authoring masters (`E01 §5.5`, `E05 §5.9.2`). It complements the command-line finisher [pdf_finish.py](../pdf_finish.py) and press exporter [press_export.py](../press_export.py).

## How it is used

- **In-browser authoring masters:** Embed or load [pdf-finish.js](pdf-finish.js) to set document properties and PDF outline bookmarks on exported digital A4 PDFs.
- **Command-line finishing & verification:** Run `python3 08_Tools/pdf_finish.py` on exported digital PDFs and `node 08_Tools/tests/test_pdf_finish.mjs` (documented in [Testing](../tests/README.md)) to verify PDF finishing behavior against [fixtures](../fixtures/).
