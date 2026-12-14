<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Documentation](../README.md) / Assets and Tokens

# Assets and Tokens

Master visual marks, design tokens, and UI component assets reside in [02_Assets](../../02_Assets/), with third-party fonts and ICC color profiles tracked in [Dependencies Manifest](../../06_Dependencies/Dependencies-Manifest.md).

- **Design tokens:** Edit [AST-D01-01_Design-Tokens.json](../../02_Assets/AST-D01-01_Design-Tokens.json), then run `make build` (`08_Tools/build_tokens_css.py` and `08_Tools/sync_pub01.py`) to regenerate [AST-D01-02_Design-Tokens.css](../../02_Assets/AST-D01-02_Design-Tokens.css) and embedded data in [PUB-01](../../04_Publications/PUB-01_Brand-and-Design-System-Guide.html).
- **Component kit & gallery:** [AST-D03-01_Component-Kit.css](../../02_Assets/AST-D03-01_Component-Kit.css) and [AST-D03-02_Component-Gallery.html](../../02_Assets/AST-D03-02_Component-Gallery.html); see [Browser E2E verification](../../08_Tools/e2e/README.md).
- **PDF finishing & press export:** [Browser PDF finisher](../../08_Tools/pdf-finish/README.md) and `08_Tools/press_export.py`.
