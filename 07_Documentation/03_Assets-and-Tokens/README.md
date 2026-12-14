<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Documentation](../README.md) / Assets and Tokens

# Assets and Tokens

Master visual marks, design tokens, and UI component assets reside in [02_Assets](../../02_Assets/), with third-party fonts and ICC color profiles tracked in [Dependencies Manifest](../../06_Dependencies/Dependencies-Manifest.md). Always edit the authoritative source file rather than generated outputs.

## 1. Worked example: update a design token

1. Verify the proposed value against [B02 Color System](../../01_Standards/B_Visual-Foundations/B02_Color-System.md) and [D01 Design Tokens](../../01_Standards/D_Digital-Systems/D01_Design-Tokens.md), then edit the JSON master [AST-D01-01_Design-Tokens.json](../../02_Assets/AST-D01-01_Design-Tokens.json) (never hand-edit the generated CSS file [AST-D01-02_Design-Tokens.css](../../02_Assets/AST-D01-02_Design-Tokens.css)).
2. Inspect consuming components ([AST-D03-01_Component-Kit.css](../../02_Assets/AST-D03-01_Component-Kit.css), [AST-D03-02_Component-Gallery.html](../../02_Assets/AST-D03-02_Component-Gallery.html)) and [PUB-01](../../04_Publications/PUB-01_Brand-and-Design-System-Guide.html), and confirm release scope with the Repository Owner.
3. Regenerate outputs from the repository root and inspect every changed path:

```sh
make build
git status --short
git diff --stat
make build-check
```

`make build` regenerates token CSS (`08_Tools/build_tokens_css.py`), README status blocks (`08_Tools/build_readme.py`), embedded PUB-01 token data (`08_Tools/sync_pub01.py`), and mirrored skills (`08_Tools/sync_skills.py`). Run `make build-dist` separately when verifying the downstream export bundle.

## 2. Templates, publications, and visual verification

- **Pin alignment (`A01 §5.7.4`):** Check every affected `AST-` and `TPL-` file against its governing standard and match the `MAJOR.MINOR` pins in [Library-Index.md](../../Library-Index.md) and the standard's Section 7.
- **Publication manifests (`A01 §5.7.5`):** When updating a compiled publication (`PUB-`), refresh its visible compile date, precedence notice, exact three-part source standard versions, Revision History, and Library Index entry together.
- **Component gallery & print export:** Verify UI changes with [Browser E2E verification](../../08_Tools/e2e/README.md), and print/PDF masters with [Browser PDF finisher](../../08_Tools/pdf-finish/README.md) and `08_Tools/press_export.py`.
