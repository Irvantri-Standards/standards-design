#!/usr/bin/env node
/**
 * Reproducible Chromium (Playwright) E2E + Reflow + Accessibility verification
 * for AST-D03-02 Component Gallery + AST-D03-01 Component Kit + AST-D01-02 Tokens.
 *
 * Verifies:
 *   1. Offline load from disk (file://): zero network requests, zero page/console errors.
 *   2. Responsive reflow at 320 px (Compact, D02 §5.1.1), 768 px (Medium), and 1280 px (Expanded):
 *      zero horizontal overflow, and `.is-table--reflow` switches to stacked cards below 768 px (D03 §5.3.3).
 *   3. Keyboard focus & visible 3 px Brand Blue focus indicator (D04 §5.2.3–5.2.4).
 *   4. Confirmation <dialog id="confirm"> opens via #open-dialog and closes via #cancel.
 *   4a–4f. D03 v2.1 / D02 v2.1 / D01 v1.2 additions: custom listbox keyboard pattern (D03 §5.2.5),
 *      input states and interactive badge targets (D03 §5.2.6, §5.3.5), modal focus return (D03 §5.6.1),
 *      command palette Ctrl+K, filtering, recents and axe with the palette open (D03 §5.6.2), steady
 *      status line + polite notice (D02 §5.4.1–§5.4.2), sticky header in a focusable scroll region
 *      (D02 §5.4.3, D03 §5.3.4), and motion tokens zeroed under prefers-reduced-motion (D01 §5.2.4).
 *   5. axe-core WCAG 2.2 AA accessibility audit (zero violations).
 *
 * Usage:
 *   node tools/e2e/verify_component_gallery.mjs
 */
import assert from "node:assert/strict";
import fs from "node:fs";
import http from "node:http";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(__dirname, "../..");
const ASSETS_DIR = path.join(REPO, "Standards Design/02_Assets");
const GALLERY_FILE = "AST-D03-02_Component-Gallery.html";

const { chromium } = await import("playwright");

assert.ok(fs.existsSync(path.join(ASSETS_DIR, GALLERY_FILE)), `Component Gallery not found in ${ASSETS_DIR}`);

const MIME = { ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png" };
const server = http.createServer((req, res) => {
  const clean = path.basename((req.url || "/").split("?")[0]);
  const full = path.join(ASSETS_DIR, clean);
  if (!fs.existsSync(full) || !fs.statSync(full).isFile()) {
    res.writeHead(404);
    res.end("Not found");
    return;
  }
  res.writeHead(200, { "Content-Type": MIME[path.extname(clean)] || "application/octet-stream" });
  fs.createReadStream(full).pipe(res);
});
await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const { port } = server.address();
const origin = `http://127.0.0.1:${port}`;
const url = `${origin}/${GALLERY_FILE}`;

const browser = await chromium.launch({ headless: true });
try {
  const context = await browser.newContext({ viewport: { width: 1280, height: 900 } });
  const page = await context.newPage();

  const networkRequests = [];
  const pageErrors = [];
  const consoleErrors = [];
  page.on("request", (req) => {
    const u = req.url();
    if (!u.startsWith(origin) && !u.startsWith("data:") && !u.startsWith("blob:")) {
      networkRequests.push(u);
    }
  });
  page.on("pageerror", (err) => pageErrors.push(err.message));
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });

  await page.goto(url, { waitUntil: "load" });

  // 1. Stylesheets loaded and custom properties applied
  const tokenCheck = await page.evaluate(() => {
    const cs = getComputedStyle(document.documentElement);
    return {
      brandPrimary: cs.getPropertyValue("--is-color-brand-primary").trim(),
      focusWidth: cs.getPropertyValue("--is-focus-ring-width").trim(),
      bodyBg: getComputedStyle(document.body).backgroundColor,
    };
  });
  assert.equal(tokenCheck.brandPrimary.toUpperCase(), "#074C96", "AST-D01-02 tokens must load");
  assert.equal(tokenCheck.focusWidth, "3px", "Focus ring width must be 3px (D04 §5.2.3)");
  console.log("PASS 1/5: Tokens and component kit stylesheets loaded cleanly");

  // 2. Reflow check across 320 px (Compact), 768 px (Medium), and 1280 px (Expanded)
  for (const width of [320, 768, 1280]) {
    await page.setViewportSize({ width, height: 900 });
    const layout = await page.evaluate(() => {
      const thead = document.querySelector(".is-table--reflow thead");
      const firstRow = document.querySelector(".is-table--reflow tbody tr");
      const thStyle = thead ? getComputedStyle(thead) : null;
      return {
        innerWidth: window.innerWidth,
        scrollWidth: document.documentElement.scrollWidth,
        theadPos: thStyle ? thStyle.position : "",
        theadWidth: thStyle ? thStyle.width : "",
        rowDisplay: firstRow ? getComputedStyle(firstRow).display : "",
      };
    });
    assert.ok(
      layout.scrollWidth <= layout.innerWidth + 1,
      `Horizontal overflow at ${width}px: scrollWidth=${layout.scrollWidth} > innerWidth=${layout.innerWidth}`,
    );
    if (width < 768) {
      assert.equal(layout.theadPos, "absolute", "Reflow table must visually hide thead below 768px (D03 §5.3.3)");
      assert.equal(layout.theadWidth, "1px", "Visually hidden thead must be 1px wide for screen-reader preservation");
      assert.equal(layout.rowDisplay, "block", "Reflow table rows must render as stacked cards below 768px");
    } else {
      assert.notEqual(layout.theadPos, "absolute", `Table thead should be normal flow at ${width}px`);
    }
  }
  console.log("PASS 2/5: Responsive reflow verified at 320 px, 768 px, and 1280 px (0 overflow)");

  // 3. Keyboard focus & visible 3 px Brand Blue focus outline (D04 §5.2.3–5.2.4)
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.keyboard.press("Tab"); // Skip link
  await page.keyboard.press("Tab"); // Theme toggle button
  const focusInfo = await page.evaluate(() => {
    const el = document.activeElement;
    const cs = getComputedStyle(el);
    return {
      tag: el.tagName,
      id: el.id,
      text: el.textContent.trim(),
      outlineStyle: cs.outlineStyle,
      outlineWidth: cs.outlineWidth,
      outlineColor: cs.outlineColor,
    };
  });
  assert.equal(focusInfo.tag, "BUTTON", `Expected focus on button, got ${focusInfo.tag}`);
  assert.equal(focusInfo.outlineStyle, "solid", "Focus outline must be solid");
  assert.equal(focusInfo.outlineWidth, "3px", "Focus outline must be 3px (D04 §5.2.3)");
  assert.equal(focusInfo.outlineColor, "rgb(7, 76, 150)", "Light focus outline must be Brand Blue #074C96 (D04 §5.2.4)");
  console.log(`PASS 3/6: Light keyboard focus indicator verified (${focusInfo.outlineWidth} ${focusInfo.outlineStyle} ${focusInfo.outlineColor})`);

  // 4. Confirmation dialog opens and closes cleanly
  await page.click("#open-dialog");
  assert.equal(await page.evaluate(() => document.getElementById("confirm").open), true, "Dialog must open");
  await page.click("#cancel");
  assert.equal(await page.evaluate(() => document.getElementById("confirm").open), false, "Dialog must close on cancel");
  console.log("PASS 4/6: Confirmation dialog interaction verified");

  const state = () => page.evaluate(() => ({
    active: document.activeElement && (document.activeElement.id || document.activeElement.tagName),
    expanded: document.getElementById("f-class").getAttribute("aria-expanded"),
    activedesc: document.getElementById("f-class-list").getAttribute("aria-activedescendant"),
    trigger: document.getElementById("f-class").textContent.trim(),
  }));

  // 4a. Custom listbox keyboard pattern (D03 §5.2.5)
  await page.focus("#f-class");
  await page.keyboard.press("ArrowDown");
  let st = await state();
  assert.equal(st.expanded, "true", "Listbox must open on ArrowDown");
  assert.equal(st.active, "f-class-list", "Focus must move into the listbox");
  assert.equal(st.activedesc, "opt-std", "Active option must start on the selected option");
  await page.keyboard.press("ArrowDown");
  assert.equal((await state()).activedesc, "opt-ast", "ArrowDown moves to the next option");
  await page.keyboard.press("End");
  assert.equal((await state()).activedesc, "opt-rec", "End moves to the last option");
  await page.keyboard.press("Home");
  assert.equal((await state()).activedesc, "opt-std", "Home moves to the first option");
  await page.keyboard.press("c");
  assert.equal((await state()).activedesc, "opt-pub", "Type-ahead moves to the first matching option");
  const optHeight = await page.evaluate(() => document.getElementById("opt-pub").getBoundingClientRect().height);
  assert.ok(optHeight >= 44, `Listbox options must be at least 44 px tall (D03 §5.1.2), got ${optHeight}`);
  await page.keyboard.press("Enter");
  st = await state();
  assert.equal(st.expanded, "false", "Enter must close the listbox");
  assert.equal(st.trigger, "Compiled publication", "Enter must commit the active option");
  assert.equal(st.active, "f-class", "Focus must return to the trigger");
  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("Escape");
  st = await state();
  assert.equal(st.trigger, "Compiled publication", "Escape must not change the value");
  assert.equal(st.active, "f-class", "Escape must return focus to the trigger");
  console.log("PASS 4a: Custom listbox (arrows, Home/End, type-ahead, Enter, Escape, 44 px options)");

  // 4b. Input states and interactive badge targets (D03 §5.2.6, §5.3.5)
  const inputs = await page.evaluate(() => {
    const ro = document.getElementById("f-ref");
    const dis = document.getElementById("f-approver");
    const chips = [...document.querySelectorAll(".is-chip")].map((c) => ({
      h: c.getBoundingClientRect().height, pressed: c.getAttribute("aria-pressed"), radius: getComputedStyle(c).borderTopLeftRadius,
    }));
    return {
      roStyle: getComputedStyle(ro).borderTopStyle, roFocusable: ro.tabIndex >= 0 && !ro.disabled,
      disStyle: getComputedStyle(dis).borderTopStyle, disHelp: dis.getAttribute("aria-describedby"),
      iconHidden: document.querySelector(".is-input-icon svg").getAttribute("aria-hidden"),
      chips,
    };
  });
  assert.equal(inputs.roStyle, "solid", "Read-only inputs keep a solid border");
  assert.ok(inputs.roFocusable, "Read-only inputs stay focusable");
  assert.equal(inputs.disStyle, "dashed", "Disabled inputs use a dashed border (non-color cue)");
  assert.ok(inputs.disHelp, "Disabled inputs reference helper text (D03 §5.1.5)");
  assert.equal(inputs.iconHidden, "true", "Leading icons are decorative");
  for (const c of inputs.chips) {
    assert.ok(c.h >= 44, `Interactive badges must be at least 44 px tall, got ${c.h}`);
    assert.equal(c.radius, "4px", "Interactive badges use the 4 px radius, never pills (B04 §5.2.2)");
    assert.ok(["true", "false"].includes(c.pressed), "Interactive badges expose aria-pressed");
  }
  await page.click(".is-chip[aria-pressed='false']");
  assert.equal(await page.evaluate(() => document.querySelectorAll(".is-chip[aria-pressed='true']").length), 2, "Clicking an interactive badge toggles aria-pressed");
  console.log(`PASS 4b: Read-only, disabled and icon inputs; ${inputs.chips.length} interactive badges at 44 px / 4 px radius`);

  // 4c. Non-destructive modal: focus moves in, Escape closes, focus returns (D03 §5.6.1)
  await page.click("#open-settings");
  const inDialog = await page.evaluate(() => document.getElementById("settings").contains(document.activeElement));
  assert.ok(inDialog, "Focus must move inside the open dialog");
  await page.keyboard.press("Escape");
  await page.waitForFunction(() => !document.getElementById("settings").open);
  assert.equal(await page.evaluate(() => document.activeElement.id), "open-settings", "Focus must return to the opener");
  console.log("PASS 4c: Modal dialog focus moves in, closes on Escape, and returns to the opener");

  // 4d. Command palette (D03 §5.6.2) and steady status + notice (D02 §5.4.1–§5.4.2)
  await page.focus("#save-draft");
  await page.keyboard.press("Control+k");
  await page.waitForFunction(() => document.getElementById("palette").open);
  let pal = await page.evaluate(() => ({
    focus: document.activeElement.id,
    role: document.activeElement.getAttribute("role"),
    activedesc: document.activeElement.getAttribute("aria-activedescendant"),
    groups: [...document.querySelectorAll("#palette-list .is-palette__group")].map((g) => g.textContent),
  }));
  assert.equal(pal.focus, "palette-input", "Ctrl+K must open the palette with focus in its input");
  assert.equal(pal.role, "combobox", "Palette input must be a combobox");
  assert.ok(pal.activedesc, "Palette must expose the active option via aria-activedescendant");
  assert.deepEqual(pal.groups, ["Actions", "Sections"], "Palette groups results under visible headings");
  await page.keyboard.type("save");
  assert.equal(await page.evaluate(() => document.querySelectorAll("#palette-list [role=option]").length), 1, "Typing filters commands");
  await page.keyboard.press("Enter");
  await page.waitForFunction(() => !document.getElementById("palette").open);
  const shell = await page.evaluate(() => ({
    steady: document.getElementById("save-state").textContent,
    notice: document.getElementById("notices").textContent.trim(),
    live: document.getElementById("notices").getAttribute("aria-live"),
    role: document.getElementById("notices").getAttribute("role"),
  }));
  assert.equal(shell.steady, "Saved in this browser", "Steady status must update in the status line");
  assert.equal(shell.notice, "Draft saved.", "A transient notice must confirm the action");
  assert.equal(shell.role, "status", "Notices use role=status");
  assert.equal(shell.live, "polite", "Notices are announced politely");
  await page.keyboard.press("Control+k");
  await page.waitForFunction(() => document.getElementById("palette").open);
  pal = await page.evaluate(() => [...document.querySelectorAll("#palette-list .is-palette__group")].map((g) => g.textContent));
  assert.equal(pal[0], "Recent", "Recently run commands are listed first");
  await page.keyboard.type("zzzz");
  assert.equal(await page.evaluate(() => document.getElementById("palette-empty").hidden), false, "No-match empty state must show");
  await page.keyboard.press("Backspace");
  await page.keyboard.press("Backspace");
  await page.keyboard.press("Backspace");
  await page.keyboard.press("Backspace");
  console.log("PASS 4d: Command palette (Ctrl+K, combobox, grouping, filtering, recents, empty state); status line + polite notice");

  // 4e. Sticky header inside a focusable local scroll region (D02 §5.4.3, D03 §5.3.4)
  await page.keyboard.press("Escape");
  await page.waitForFunction(() => !document.getElementById("palette").open);
  const sticky = await page.evaluate(() => {
    const region = document.querySelector(".g-shell .is-scroll-region");
    region.scrollTop = 160;
    const th = region.querySelector("thead th");
    return {
      tabindex: region.getAttribute("tabindex"), label: region.getAttribute("aria-label"),
      pos: getComputedStyle(th).position, delta: Math.abs(th.getBoundingClientRect().top - region.getBoundingClientRect().top),
      scrolled: region.scrollTop,
    };
  });
  assert.equal(sticky.tabindex, "0", "Scroll regions must be keyboard reachable");
  assert.ok(sticky.label, "Scroll regions must have an accessible name");
  assert.equal(sticky.pos, "sticky", "Table headers in scroll regions must be sticky");
  assert.ok(sticky.scrolled > 0 && sticky.delta <= 1, `Sticky header must stay at the region top (delta ${sticky.delta})`);
  console.log("PASS 4e: Sticky table header stays pinned in a focusable, labelled scroll region");

  // 4f. Motion tokens (D01 §5.2.4, B05 §5.4.1–§5.4.2)
  const motion = async () => page.evaluate(() => {
    const cs = getComputedStyle(document.documentElement);
    return ["state-change", "surface-enter", "surface-exit"].map((k) => cs.getPropertyValue(`--is-motion-duration-${k}`).trim());
  });
  assert.deepEqual(await motion(), ["150ms", "250ms", "150ms"], "Motion durations must load and stay within 300 ms");
  await page.emulateMedia({ reducedMotion: "reduce" });
  assert.deepEqual(await motion(), ["0ms", "0ms", "0ms"], "Reduced motion must zero every duration token");
  await page.emulateMedia({ reducedMotion: "no-preference" });
  console.log("PASS 4f: Motion tokens 150/250/150 ms; 0 ms under prefers-reduced-motion");

  // 5. axe-core WCAG 2.2 AA accessibility audit in Light Theme
  const axePath = require.resolve("axe-core/axe.min.js");
  await page.addScriptTag({ path: axePath });
  const runAxe = async (themeLabel) => {
    // Let colour transitions and enter animations finish before measuring contrast
    await page.evaluate(() => Promise.all(document.getAnimations().map((a) => a.finished.catch(() => null))));
    const res = await page.evaluate(async () => {
      return await window.axe.run(document, {
        runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"] },
      });
    });
    if (res.violations.length > 0) {
      const summary = res.violations.map((v) => `${v.id} (${v.impact}): ${v.help} [${v.nodes.length} node(s)] ${v.nodes.slice(0, 3).map((n) => n.target.join(" ") + " " + (n.any[0]?.message || "")).join(" / ")}`).join("; ");
      assert.fail(`[${themeLabel}] axe-core reported ${res.violations.length} WCAG 2.2 AA violation(s): ${summary}`);
    }
    return res.passes.length;
  };
  await page.keyboard.press("Control+k");
  await page.waitForFunction(() => document.getElementById("palette").open);
  const palettePasses = await runAxe("light, command palette open");
  await page.keyboard.press("Escape");
  await page.focus("#f-class");
  await page.keyboard.press("ArrowDown");
  const listboxPasses = await runAxe("light, listbox open");
  await page.keyboard.press("Escape");
  console.log(`PASS 5a: axe-core WCAG 2.2 AA with the command palette open (${palettePasses} rules) and the listbox open (${listboxPasses} rules)`);
  const lightPasses = await runAxe("light");
  console.log(`PASS 5/6: Light theme axe-core WCAG 2.2 AA passed (${lightPasses} rules passed, 0 violations)`);

  // 6. Dark theme toggle, Brand Blue Dark (#66B2FF) focus ring, and Dark Theme axe-core WCAG 2.2 AA
  await page.click("#theme-toggle");
  const darkCheck = await page.evaluate(() => {
    const cs = getComputedStyle(document.documentElement);
    const btn = document.getElementById("theme-toggle");
    btn.focus();
    const bcs = getComputedStyle(btn);
    return {
      theme: document.documentElement.dataset.theme,
      pressed: btn.getAttribute("aria-pressed"),
      canvasBg: cs.getPropertyValue("--is-color-bg-canvas").trim().toUpperCase(),
      focusColorToken: cs.getPropertyValue("--is-focus-ring-color").trim().toUpperCase(),
      outlineColor: bcs.outlineColor,
      bodyBg: getComputedStyle(document.body).backgroundColor,
    };
  });
  assert.equal(darkCheck.theme, "dark", "Toggle must set data-theme=dark");
  assert.equal(darkCheck.pressed, "true", "Toggle must set aria-pressed=true");
  assert.equal(darkCheck.canvasBg, "#0B1120", "Dark canvas token must resolve to #0B1120 (B02 §5.7.1)");
  assert.equal(darkCheck.focusColorToken, "#66B2FF", "Dark focus ring token must resolve to #66B2FF (D04 §5.2.4)");
  assert.equal(darkCheck.bodyBg, "rgb(11, 17, 32)", "Body background must switch to Dark Canvas");
  const darkPasses = await runAxe("dark");

  assert.deepEqual(networkRequests, [], `Unexpected external network requests: ${networkRequests.join(", ")}`);
  assert.deepEqual(pageErrors, [], `Unexpected page errors: ${pageErrors.join("; ")}`);
  assert.deepEqual(consoleErrors, [], `Unexpected console errors: ${consoleErrors.join("; ")}`);
  console.log(`PASS 6/6: Dark theme tokens, focus indicator (#66B2FF), and axe-core WCAG 2.2 AA passed (${darkPasses} rules passed, 0 violations, 0 network/console errors)`);
} catch (err) {
  console.log(`::error::${String(err.message || err).replace(/\n/g, " | ")}`);
  throw err;
} finally {
  await browser.close();
  server.close();
}
