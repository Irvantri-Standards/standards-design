<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Tools](../README.md) / Browser E2E verification

# Browser E2E verification

[verify_component_gallery.mjs](verify_component_gallery.mjs) verifies the [component gallery](../../02_Assets/AST-D03-02_Component-Gallery.html) and [design tokens](../../02_Assets/AST-D01-02_Design-Tokens.css) in headless Chromium (`D02`, `D03`, `D04`).

## Run locally

Install the pinned Node.js dependencies and Playwright Chromium binary once, then run from the repository root:

```sh
npm ci
npx playwright install chromium
node 08_Tools/e2e/verify_component_gallery.mjs
node --test 08_Tools/e2e/portability.test.mjs
```

The script checks responsive reflow (`320 px` and `1280 px`), keyboard navigation, modal and Command Palette dialogs, light/dark/Irvantri themes, and `axe-core` accessibility rules. The second command repeats the check from a relocated checkout, and confirms that it stops when Playwright is missing. The [browser E2E workflow](../../.github/workflows/browser-e2e.yml) runs both automatically when browser assets or E2E files change.
