/* TPL-E04-02 Presentation Deck Master (E04 §5.2, §5.4.4; E01 §5.5)
   Source: tools/presentation-master/app.js, inlined by tools/build_presentation_master.py. */
(function () {
  "use strict";

  const pristine = document.documentElement.cloneNode(true);
  const $ = (sel) => document.querySelector(sel);
  const LOCKUP_LIGHT = $("#tpl-lockup-light").innerHTML.trim();
  const LOCKUP_WHITE = $("#tpl-lockup-white").innerHTML.trim();

  const LAYOUT_LABELS = {
    cover: "Cover",
    content: "Content",
    "two-col": "Two-Column",
    metrics: "Metrics",
    table: "Table",
    section: "Section",
    closing: "Closing",
  };

  function esc(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function todayIso() {
    const d = new Date();
    const p = (n) => String(n).padStart(2, "0");
    return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
  }

  function validIsoDate(s) {
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(s || "").trim());
    if (!m) return false;
    const d = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3]));
    return d.getUTCFullYear() === +m[1] && d.getUTCMonth() === +m[2] - 1 && d.getUTCDate() === +m[3];
  }

  function sampleDeck() {
    return {
      theme: "light",
      meta: {
        category: "Executive Briefing",
        title: "Standards Design Architecture Overview",
        subtitle: "Unified governance, design tokens, and authoring templates across Irvantri Standards",
        status: "Approved",
        version: "v1.0.0",
        date: "2026-11-29",
        year: "2026",
        owner: "Hary Irfantri",
      },
      slides: [
        { layout: "cover" },
        {
          layout: "content",
          eyebrow: "Context",
          heading: "One governed baseline across digital and print",
          lead: "Standards Design eliminates visual drift between web applications, formal PDFs, and presentations.",
          bullets: [
            "All 23 normative standards across Series A through E are Approved with staggered review waves.",
            "Single-source W3C tokens generate CSS custom properties for both light and dark themes.",
            "Automated CI gates verify palette integrity, WCAG 2.2 AA contrast, and PDF structure.",
            "One-way publication mirrors GitHub main to Google Drive with automatic cold archival.",
          ],
        },
        {
          layout: "two-col",
          eyebrow: "Operating Model",
          heading: "Authoring workflow: before and after unification",
          leftTitle: "Prior fragmented workflow",
          leftBullets: [
            "Manual copy-paste of hex codes and font weights across tools.",
            "Unverified contrast ratios on dark surfaces and Deep Navy.",
            "Manual Drive uploads risking duplicate or out-of-sync drafts.",
          ],
          rightTitle: "Standards Design baseline",
          rightBullets: [
            "Programmatic token builds with zero-hex component stylesheets.",
            "73 WCAG 2.2 AA contrast pairings checked on every pull request.",
            "Offline single-file HTML authoring masters with live preflight.",
          ],
        },
        {
          layout: "metrics",
          eyebrow: "Measured Outcomes",
          heading: "Library conformance and verification coverage",
          metrics: [
            { val: "23 / 23", lbl: "Approved standards", note: "Complete Series A–E normative coverage with zero drafts." },
            { val: "73", lbl: "Verified contrast pairs", note: "Light and dark WCAG 2.2 AA pairings checked in CI." },
            { val: "0", lbl: "Open non-conformities", note: "Zero active waivers across 21 closed governance records." },
          ],
          takeaway: "Every release is verified by 15 automated library checks and headless Chromium E2E suites.",
        },
        {
          layout: "table",
          eyebrow: "Roadmap",
          heading: "Scheduled annual review cadence by series",
          tableText: [
            "Wave | Series | Scope | Next Review",
            "Wave 1 | Series A | Governance & Compliance | 2027-02-20",
            "Wave 2 | Series B | Visual Foundations | 2027-03-22",
            "Wave 3 | Series C | Information & Verbal | 2027-04-15",
            "Wave 4 | Series D | Digital Systems | 2027-05-05",
            "Wave 5 | Series E | Documents & Print | 2027-05-23",
          ].join("\n"),
        },
        {
          layout: "closing",
          eyebrow: "Irvantri Standards",
          heading: "Thank you",
          lead: "Questions, review feedback, and formal waiver requests follow A04 governance.",
          contact: "Standards Design · Irvantri Standards Pte. Ltd.",
        },
      ],
    };
  }

  function blankDeck() {
    const today = todayIso();
    return {
      theme: "light",
      meta: {
        category: "Briefing",
        title: "Presentation Title",
        subtitle: "Concise scope and audience statement",
        status: "Draft",
        version: "v0.1.0",
        date: today,
        year: today.slice(0, 4),
        owner: "Hary Irfantri",
      },
      slides: [
        { layout: "cover" },
        {
          layout: "content",
          eyebrow: "Overview",
          heading: "Key objective and scope",
          lead: "Summarize the central decision or takeaway in one concise sentence.",
          bullets: [
            "State the primary objective clearly in plain United States English.",
            "Keep each slide focused on one core argument with three to five points.",
            "Verify that all slide text remains readable at 24 px or larger.",
          ],
        },
        {
          layout: "closing",
          eyebrow: "Closing",
          heading: "Thank you",
          lead: "Next steps and discussion.",
          contact: "Irvantri Standards Pte. Ltd.",
        },
      ],
    };
  }

  function newSlideTemplate(layout) {
    if (layout === "two-col") {
      return {
        layout: "two-col",
        eyebrow: "Comparison",
        heading: "Compare options side by side",
        leftTitle: "Option A",
        leftBullets: ["Primary strength of option A.", "Key trade-off or constraint."],
        rightTitle: "Option B",
        rightBullets: ["Primary strength of option B.", "Key trade-off or constraint."],
      };
    }
    if (layout === "metrics") {
      return {
        layout: "metrics",
        eyebrow: "Metrics",
        heading: "Key performance indicators",
        metrics: [
          { val: "95", lbl: "CSS tokens", note: "Generated from single-source JSON." },
          { val: "16:9", lbl: "Widescreen canvas", note: "1920 × 1080 px on a 4 px grid." },
          { val: "24 px", lbl: "Minimum type size", note: "Enforced across every slide element." },
        ],
        takeaway: "Summarize the executive implication of these numbers here.",
      };
    }
    if (layout === "table") {
      return {
        layout: "table",
        eyebrow: "Data",
        heading: "Structured summary table",
        tableText: [
          "Item | Owner | Target Date | Status",
          "Deliverable A | Operations | 2026-12-15 | Approved",
          "Deliverable B | Governance | 2027-01-20 | In Review",
        ].join("\n"),
      };
    }
    if (layout === "section") {
      return {
        layout: "section",
        eyebrow: "Section 02",
        heading: "Section divider title",
        lead: "Concise transition statement introducing the next set of slides.",
      };
    }
    return {
      layout: "content",
      eyebrow: "Topic",
      heading: "Slide heading",
      lead: "Optional supporting lead sentence.",
      bullets: [
        "First key point written in concise plain language.",
        "Second key point backed by measurable evidence.",
        "Third key point identifying the next action.",
      ],
    };
  }

  let state = sampleDeck();
  try {
    const savedRaw = $("#saved").textContent.trim();
    if (savedRaw && savedRaw !== "null") {
      const parsed = JSON.parse(savedRaw);
      if (parsed && parsed.meta && Array.isArray(parsed.slides) && parsed.slides.length >= 2) {
        state = parsed;
      }
    }
  } catch (e) {
    // Fall back to sampleDeck on malformed JSON
  }

  let activeIdx = 0;
  let dirty = false;
  let issues = [];
  let overflowSlides = new Set();
  let presenting = false;

  function announce(msg) {
    const lr = $("#live-region");
    lr.textContent = "";
    window.requestAnimationFrame(() => {
      lr.textContent = msg;
    });
  }

  function applyTheme(theme) {
    state.theme = theme === "dark" ? "dark" : "light";
    document.documentElement.dataset.theme = state.theme;
    const btn = $("#btn-theme");
    const isDark = state.theme === "dark";
    btn.setAttribute("aria-pressed", String(isDark));
    btn.textContent = isDark ? "Light theme" : "Dark theme";
  }

  function slideSummaryTitle(slide, idx) {
    if (slide.layout === "cover") return state.meta.title || "Cover";
    return slide.heading || `${LAYOUT_LABELS[slide.layout] || "Slide"} ${idx + 1}`;
  }

  function parseTable(text) {
    const lines = String(text || "")
      .split(/\r?\n/)
      .map((l) => l.trim())
      .filter(Boolean);
    if (!lines.length) return { headers: ["Column"], rows: [["—"]] };
    const splitRow = (line) => line.split("|").map((c) => c.trim() || "—");
    const headers = splitRow(lines[0]);
    const rows = lines.slice(1).map((line) => {
      const cells = splitRow(line);
      while (cells.length < headers.length) cells.push("—");
      return cells.slice(0, headers.length);
    });
    return { headers, rows };
  }

  function renderSlideMarkup(slide, idx, total) {
    const m = state.meta;
    const isDarkTheme = state.theme === "dark";
    const slideNumText = `${idx + 1} / ${total}`;
    const footerHtml = `
      <footer class="slide-footer">
        <span>${esc(m.title || "Untitled Presentation")}</span>
        <span class="slide-footer-num">${esc(slideNumText)}</span>
      </footer>`;

    if (slide.layout === "cover") {
      const nonApproved = m.status !== "Approved";
      const bannerHtml = nonApproved
        ? `<div class="slide-cover-banner" role="note">
             <span class="slide-status-pill">${esc(m.status)} · ${esc(m.version || "v0.1.0")}</span>
             <span>Non-Approved Review Copy — Do not distribute externally as an Approved baseline (E04 §5.2.5).</span>
           </div>`
        : "";
      const lockup = isDarkTheme ? LOCKUP_WHITE : LOCKUP_LIGHT;
      return `
        <article class="slide slide--cover" data-status="${esc(m.status)}" data-slide-index="${idx}" aria-label="Slide ${idx + 1}: Cover">
          <div class="slide-spine" aria-hidden="true">
            <div class="slide-spine-red"></div>
            <div class="slide-spine-blue"></div>
          </div>
          <div class="slide-inner">
            <div class="slide-lockup">${lockup}</div>
            <div>
              ${bannerHtml}
              ${m.category ? `<p class="slide-eyebrow">${esc(m.category)}</p>` : ""}
              <h2 class="slide-title">${esc(m.title || "Presentation Title")}</h2>
              ${m.subtitle ? `<p class="slide-sub">${esc(m.subtitle)}</p>` : ""}
            </div>
            <div class="slide-cover-meta">
              <div><span class="slide-meta-label">Presenter / Owner</span><span class="slide-meta-val">${esc(m.owner || "—")}</span></div>
              <div><span class="slide-meta-label">Issue Date</span><span class="slide-meta-val mono">${esc(m.date || "—")}</span></div>
              <div><span class="slide-meta-label">Version</span><span class="slide-meta-val mono">${esc(m.version || "—")}</span></div>
              <div><span class="slide-meta-label">Status</span><span class="slide-meta-val">${esc(m.status)}</span></div>
            </div>
          </div>
        </article>`;
    }

    if (slide.layout === "section") {
      return `
        <article class="slide slide--navy slide--section" data-slide-index="${idx}" aria-label="Slide ${idx + 1}: Section">
          <div class="slide-spine" aria-hidden="true">
            <div class="slide-spine-red"></div>
            <div class="slide-spine-blue"></div>
          </div>
          <div class="slide-inner">
            <div class="navy-rule" aria-hidden="true"></div>
            ${slide.eyebrow ? `<p class="slide-eyebrow">${esc(slide.eyebrow)}</p>` : ""}
            <h2 class="slide-title">${esc(slide.heading || "Section Title")}</h2>
            ${slide.lead ? `<p class="slide-sub">${esc(slide.lead)}</p>` : ""}
            ${footerHtml}
          </div>
        </article>`;
    }

    if (slide.layout === "closing") {
      const year = m.year || "2026";
      return `
        <article class="slide slide--navy slide--closing" data-slide-index="${idx}" aria-label="Slide ${idx + 1}: Closing">
          <div class="slide-spine" aria-hidden="true">
            <div class="slide-spine-red"></div>
            <div class="slide-spine-blue"></div>
          </div>
          <div class="slide-inner">
            <div class="slide-lockup">${LOCKUP_WHITE}</div>
            <div>
              <div class="navy-rule" aria-hidden="true"></div>
              ${slide.eyebrow ? `<p class="slide-eyebrow">${esc(slide.eyebrow)}</p>` : ""}
              <h2 class="slide-title">${esc(slide.heading || "Thank you")}</h2>
              ${slide.lead ? `<p class="slide-sub">${esc(slide.lead)}</p>` : ""}
              ${slide.contact ? `<p class="closing-contact">${esc(slide.contact)}</p>` : ""}
            </div>
            <div class="closing-legal">
              <span>© ${esc(year)} Irvantri Standards Pte. Ltd. All rights reserved.</span>
              <span class="slide-footer-num">${esc(slideNumText)}</span>
            </div>
          </div>
        </article>`;
    }

    let bodyHtml = "";
    if (slide.layout === "two-col") {
      const leftList = (slide.leftBullets || []).filter((b) => b.trim());
      const rightList = (slide.rightBullets || []).filter((b) => b.trim());
      bodyHtml = `
        <div class="slide-cols">
          <div class="slide-card">
            <h3 class="slide-card-title">${esc(slide.leftTitle || "Column 1")}</h3>
            <ul class="slide-bullets">${leftList.map((b) => `<li>${esc(b)}</li>`).join("")}</ul>
          </div>
          <div class="slide-card">
            <h3 class="slide-card-title">${esc(slide.rightTitle || "Column 2")}</h3>
            <ul class="slide-bullets">${rightList.map((b) => `<li>${esc(b)}</li>`).join("")}</ul>
          </div>
        </div>`;
    } else if (slide.layout === "metrics") {
      const items = slide.metrics || [
        { val: "—", lbl: "Metric 1", note: "" },
        { val: "—", lbl: "Metric 2", note: "" },
        { val: "—", lbl: "Metric 3", note: "" },
      ];
      bodyHtml = `
        <div class="slide-metrics">
          ${items
            .map(
              (it) => `
            <div class="metric-card">
              <p class="metric-val">${esc(it.val || "—")}</p>
              <p class="metric-label">${esc(it.lbl || "Metric")}</p>
              ${it.note ? `<p class="metric-note">${esc(it.note)}</p>` : ""}
            </div>`
            )
            .join("")}
        </div>
        ${slide.takeaway ? `<div class="slide-takeaway">${esc(slide.takeaway)}</div>` : ""}`;
    } else if (slide.layout === "table") {
      const tbl = parseTable(slide.tableText);
      bodyHtml = `
        <table class="slide-table">
          <thead><tr>${tbl.headers.map((h) => `<th scope="col">${esc(h)}</th>`).join("")}</tr></thead>
          <tbody>
            ${tbl.rows.map((r) => `<tr>${r.map((c) => `<td>${esc(c)}</td>`).join("")}</tr>`).join("")}
          </tbody>
        </table>`;
    } else {
      const list = (slide.bullets || []).filter((b) => b.trim());
      bodyHtml = `
        ${slide.lead ? `<p class="slide-lead">${esc(slide.lead)}</p>` : ""}
        <ul class="slide-bullets">${list.map((b) => `<li>${esc(b)}</li>`).join("")}</ul>`;
    }

    return `
      <article class="slide slide--${esc(slide.layout)}" data-slide-index="${idx}" aria-label="Slide ${idx + 1}: ${esc(slide.heading || "Content")}">
        <div class="slide-topbar" aria-hidden="true">
          <div class="slide-topbar-red"></div>
          <div class="slide-topbar-blue"></div>
        </div>
        <div class="slide-inner">
          ${slide.eyebrow ? `<p class="slide-eyebrow">${esc(slide.eyebrow)}</p>` : ""}
          <h2 class="slide-heading">${esc(slide.heading || "Slide Heading")}</h2>
          <div class="slide-body-zone">${bodyHtml}</div>
          ${footerHtml}
        </div>
      </article>`;
  }

  function measureAllSlides() {
    const host = $("#measure-host");
    const total = state.slides.length;
    host.innerHTML = state.slides.map((s, i) => renderSlideMarkup(s, i, total)).join("");
    const over = new Set();
    const minFontIssues = [];
    const articles = host.querySelectorAll(".slide");
    articles.forEach((art, idx) => {
      const inner = art.querySelector(".slide-inner");
      const bodyZone = art.querySelector(".slide-body-zone");
      const footer = art.querySelector(".slide-footer");
      const artRect = art.getBoundingClientRect();
      const artOver = art.scrollHeight > 1081 || art.scrollWidth > 1921;
      const innerOver = inner ? inner.scrollHeight > inner.clientHeight + 2 || inner.scrollWidth > inner.clientWidth + 2 : false;
      const bodyOver = bodyZone ? bodyZone.scrollHeight > bodyZone.clientHeight + 2 : false;
      const footerOver = footer ? footer.getBoundingClientRect().bottom > artRect.bottom + 1 : false;
      const bodyHitsFooter =
        bodyZone && footer && bodyZone.lastElementChild
          ? bodyZone.lastElementChild.getBoundingClientRect().bottom > footer.getBoundingClientRect().top - 4
          : false;
      if (artOver || innerOver || bodyOver || footerOver || bodyHitsFooter) {
        over.add(idx);
      }
      // Verify E04 §5.2.6 minimum 24 px slide text
      const textEls = art.querySelectorAll("h2, h3, p, li, th, td, span");
      for (const el of textEls) {
        if (!el.textContent.trim()) continue;
        const px = parseFloat(getComputedStyle(el).fontSize);
        if (px < 23.9) {
          minFontIssues.push(`Slide ${idx + 1} has text at ${px.toFixed(1)} px (below 24 px minimum, E04 §5.2.6).`);
          break;
        }
      }
    });
    overflowSlides = over;
    return { over, minFontIssues };
  }

  function runPreflight() {
    const list = [];
    const m = state.meta;
    const setErr = (id, msg) => {
      const errEl = $(`#e-${id}`);
      const inpEl = $(`#${id}`);
      if (errEl) errEl.textContent = msg || "";
      if (inpEl) inpEl.setAttribute("aria-invalid", msg ? "true" : "false");
      if (msg) list.push(msg);
    };

    setErr("m-title", !m.title.trim() ? "Deck title is required (E04 §5.2)." : "");
    setErr("m-owner", !m.owner.trim() ? "Presenter / Owner is required." : "");

    let verMsg = "";
    if (!/^v\d+\.\d+\.\d+$/.test(m.version.trim())) {
      verMsg = "Version must use vMAJOR.MINOR.ERRATA (such as v1.0.0).";
    } else if (m.status === "Draft" && !/^v0\.\d+\.0$/.test(m.version.trim())) {
      verMsg = "Draft decks require a v0.Y.0 version (E02 §5.1).";
    } else if (m.status === "Approved" && /^v0\./.test(m.version.trim())) {
      verMsg = "Approved decks require v1.0.0 or higher.";
    }
    setErr("m-version", verMsg);

    setErr("m-date", !validIsoDate(m.date) ? "Issue date must be a valid ISO 8601 date (YYYY-MM-DD)." : "");
    setErr("m-year", !/^\d{4}$/.test(m.year.trim()) ? "Copyright year must be four digits (YYYY)." : "");

    state.slides.forEach((s, idx) => {
      if (s.layout !== "cover" && !(s.heading || "").trim()) {
        list.push(`Slide ${idx + 1} (${LAYOUT_LABELS[s.layout]}) is missing a heading.`);
      }
    });

    const { over, minFontIssues } = measureAllSlides();
    over.forEach((idx) => {
      list.push(`Slide ${idx + 1} ("${slideSummaryTitle(state.slides[idx], idx)}") overflows the 1920 × 1080 px canvas. Shorten copy or split into two slides (E01 §5.5.5, E04 §5.4.4).`);
    });
    minFontIssues.forEach((msg) => list.push(msg));

    issues = list;
    const pill = $("#dock-pill");
    const dockList = $("#dock-list");
    if (!issues.length) {
      pill.textContent = "Ready to export";
      pill.className = "dock-pill ok";
      dockList.innerHTML = `<li class="dock-item ok">All E04 §5.2 and E01 §5.5 preflight checks passed across ${state.slides.length} slides.</li>`;
    } else {
      pill.textContent = `${issues.length} ${issues.length === 1 ? "issue" : "issues"}`;
      pill.className = "dock-pill err";
      dockList.innerHTML = issues.map((msg) => `<li class="dock-item">${esc(msg)}</li>`).join("");
    }
  }

  function scaleStage() {
    const vp = $("#stage-viewport");
    const frame = $("#stage-frame");
    const scaler = $("#stage-scaler");
    const pad = 48;
    const availW = Math.max(240, vp.clientWidth - pad);
    const availH = Math.max(135, vp.clientHeight - pad);
    const scale = Math.min(availW / 1920, availH / 1080, 1);
    frame.style.width = `${Math.floor(1920 * scale)}px`;
    frame.style.height = `${Math.floor(1080 * scale)}px`;
    scaler.style.transform = `scale(${scale})`;

    if (presenting) {
      const pFrame = $("#present-frame");
      const pScaler = $("#present-scaler");
      const ps = Math.min(window.innerWidth / 1920, window.innerHeight / 1080);
      pFrame.style.width = `${Math.floor(1920 * ps)}px`;
      pFrame.style.height = `${Math.floor(1080 * ps)}px`;
      pScaler.style.transform = `scale(${ps})`;
    }
  }

  function renderStage() {
    const total = state.slides.length;
    if (activeIdx >= total) activeIdx = total - 1;
    if (activeIdx < 0) activeIdx = 0;
    const slide = state.slides[activeIdx];
    const html = renderSlideMarkup(slide, activeIdx, total);
    $("#stage-scaler").innerHTML = html;
    const rendered = $("#stage-scaler .slide");
    if (rendered && overflowSlides.has(activeIdx)) {
      rendered.setAttribute("data-overflow", "true");
    }
    $("#stage-readout").textContent = `Slide ${activeIdx + 1} of ${total} · ${LAYOUT_LABELS[slide.layout] || slide.layout} · 1920 × 1080 px (16:9)`;
    $("#btn-prev").disabled = activeIdx === 0;
    $("#btn-next").disabled = activeIdx === total - 1;
    if (presenting) {
      $("#present-scaler").innerHTML = html;
      $("#present-prev").disabled = activeIdx === 0;
      $("#present-next").disabled = activeIdx === total - 1;
    }
    scaleStage();
  }

  function renderSlideList() {
    const ul = $("#slide-list");
    const total = state.slides.length;
    ul.innerHTML = state.slides
      .map((s, i) => {
        const locked = s.layout === "cover" || s.layout === "closing";
        const isOver = overflowSlides.has(i);
        const label = slideSummaryTitle(s, i);
        return `
          <li class="slide-item">
            <button type="button" class="slide-select" data-select="${i}" aria-current="${i === activeIdx ? "true" : "false"}">
              <span class="slide-num">${String(i + 1).padStart(2, "0")}</span>
              <span>${esc(label.length > 26 ? label.slice(0, 25) + "…" : label)}${isOver ? " (!)" : ""}</span>
              <span class="slide-kind">${esc(LAYOUT_LABELS[s.layout] || s.layout)}</span>
            </button>
            <div class="slide-row-tools">
              <button type="button" class="btn btn-sm" data-move-up="${i}" aria-label="Move slide ${i + 1} up" ${locked || i <= 1 ? "disabled" : ""}>↑</button>
              <button type="button" class="btn btn-sm" data-move-down="${i}" aria-label="Move slide ${i + 1} down" ${locked || i >= total - 2 ? "disabled" : ""}>↓</button>
              <button type="button" class="btn btn-sm" data-del="${i}" aria-label="Delete slide ${i + 1}" ${locked ? "disabled" : ""}>×</button>
            </div>
          </li>`;
      })
      .join("");
  }

  function updateCounter(inputId, countId) {
    const inp = $(`#${inputId}`);
    const out = $(`#${countId}`);
    if (inp && out && inp.maxLength > 0) {
      out.textContent = `${inp.value.length}/${inp.maxLength}`;
    }
  }

  function syncDeckForm() {
    const m = state.meta;
    $("#m-category").value = m.category || "";
    $("#m-title").value = m.title || "";
    $("#m-subtitle").value = m.subtitle || "";
    $("#m-status").value = m.status || "Approved";
    $("#m-version").value = m.version || "";
    $("#m-date").value = m.date || "";
    $("#m-year").value = m.year || "";
    $("#m-owner").value = m.owner || "";
    updateCounter("m-category", "c-m-category");
    updateCounter("m-title", "c-m-title");
    updateCounter("m-subtitle", "c-m-subtitle");
  }

  function syncSlideForm() {
    const s = state.slides[activeIdx];
    const isCover = s.layout === "cover";
    $("#h-slide-edit").textContent = `Slide ${activeIdx + 1} · ${LAYOUT_LABELS[s.layout] || s.layout}`;

    $("#wrap-eyebrow").hidden = isCover;
    $("#wrap-heading").hidden = isCover;
    $("#wrap-lead").hidden = isCover || s.layout === "two-col" || s.layout === "metrics" || s.layout === "table";
    $("#wrap-bullets").hidden = s.layout !== "content";
    $("#wrap-twocol").hidden = s.layout !== "two-col";
    $("#wrap-metrics").hidden = s.layout !== "metrics";
    $("#wrap-table").hidden = s.layout !== "table";
    $("#wrap-closing").hidden = s.layout !== "closing";

    if (isCover) {
      $("#e-heading").textContent = "";
      return;
    }

    $("#s-eyebrow").value = s.eyebrow || "";
    $("#s-heading").value = s.heading || "";
    $("#s-lead").value = s.lead || "";
    $("#s-bullets").value = (s.bullets || []).join("\n");
    $("#s-left-title").value = s.leftTitle || "";
    $("#s-left-bullets").value = (s.leftBullets || []).join("\n");
    $("#s-right-title").value = s.rightTitle || "";
    $("#s-right-bullets").value = (s.rightBullets || []).join("\n");

    const ms = s.metrics || [
      { val: "", lbl: "", note: "" },
      { val: "", lbl: "", note: "" },
      { val: "", lbl: "", note: "" },
    ];
    [0, 1, 2].forEach((idx) => {
      const n = idx + 1;
      $(`#s-m${n}-val`).value = (ms[idx] && ms[idx].val) || "";
      $(`#s-m${n}-lbl`).value = (ms[idx] && ms[idx].lbl) || "";
      $(`#s-m${n}-note`).value = (ms[idx] && ms[idx].note) || "";
    });
    $("#s-takeaway").value = s.takeaway || "";
    $("#s-table").value = s.tableText || "";
    $("#s-contact").value = s.contact || "";

    [
      ["s-eyebrow", "c-eyebrow"],
      ["s-heading", "c-heading"],
      ["s-lead", "c-lead"],
      ["s-bullets", "c-bullets"],
      ["s-left-title", "c-left-title"],
      ["s-left-bullets", "c-left-bullets"],
      ["s-right-title", "c-right-title"],
      ["s-right-bullets", "c-right-bullets"],
      ["s-takeaway", "c-takeaway"],
      ["s-table", "c-table"],
      ["s-contact", "c-contact"],
    ].forEach(([i, c]) => updateCounter(i, c));
  }

  function renderAll() {
    runPreflight();
    renderSlideList();
    renderStage();
  }

  function selectTab(tab) {
    const isSlides = tab === "slides";
    $("#tab-slides").setAttribute("aria-selected", String(isSlides));
    $("#tab-deck").setAttribute("aria-selected", String(!isSlides));
    $("#panel-slides").hidden = !isSlides;
    $("#panel-deck").hidden = isSlides;
  }

  // Tab switching
  $("#tab-slides").addEventListener("click", () => selectTab("slides"));
  $("#tab-deck").addEventListener("click", () => selectTab("deck"));

  // Slide list controls
  $("#slide-list").addEventListener("click", (e) => {
    const sel = e.target.closest("[data-select]");
    if (sel) {
      activeIdx = Number(sel.dataset.select);
      syncSlideForm();
      renderSlideList();
      renderStage();
      if (state.slides[activeIdx].layout === "cover") selectTab("deck");
      announce(`Selected slide ${activeIdx + 1} of ${state.slides.length}.`);
      return;
    }
    const up = e.target.closest("[data-move-up]");
    if (up) {
      const i = Number(up.dataset.moveUp);
      if (i > 1 && i < state.slides.length - 1) {
        const tmp = state.slides[i - 1];
        state.slides[i - 1] = state.slides[i];
        state.slides[i] = tmp;
        activeIdx = i - 1;
        dirty = true;
        syncSlideForm();
        renderAll();
        announce(`Moved slide up to position ${activeIdx + 1}.`);
      }
      return;
    }
    const dn = e.target.closest("[data-move-down]");
    if (dn) {
      const i = Number(dn.dataset.moveDown);
      if (i >= 1 && i < state.slides.length - 2) {
        const tmp = state.slides[i + 1];
        state.slides[i + 1] = state.slides[i];
        state.slides[i] = tmp;
        activeIdx = i + 1;
        dirty = true;
        syncSlideForm();
        renderAll();
        announce(`Moved slide down to position ${activeIdx + 1}.`);
      }
      return;
    }
    const del = e.target.closest("[data-del]");
    if (del) {
      const i = Number(del.dataset.del);
      const layout = state.slides[i] && state.slides[i].layout;
      if (layout && layout !== "cover" && layout !== "closing") {
        state.slides.splice(i, 1);
        activeIdx = Math.min(activeIdx, state.slides.length - 1);
        dirty = true;
        syncSlideForm();
        renderAll();
        announce(`Deleted slide ${i + 1}. ${state.slides.length} slides remain.`);
      }
    }
  });

  // Add slide (inserts before Closing slide so Cover & Closing stay anchored per E04 §5.2.2)
  $("#btn-add-slide").addEventListener("click", () => {
    const layout = $("#new-slide-layout").value;
    const insertAt = Math.max(1, state.slides.length - 1);
    state.slides.splice(insertAt, 0, newSlideTemplate(layout));
    activeIdx = insertAt;
    dirty = true;
    syncSlideForm();
    renderAll();
    announce(`Added ${LAYOUT_LABELS[layout]} slide at position ${insertAt + 1}.`);
  });

  // Bind deck metadata fields
  const bindMeta = (id, key, countId) => {
    $(`#${id}`).addEventListener("input", (e) => {
      state.meta[key] = e.target.value;
      dirty = true;
      if (countId) updateCounter(id, countId);
      renderAll();
    });
  };
  bindMeta("m-category", "category", "c-m-category");
  bindMeta("m-title", "title", "c-m-title");
  bindMeta("m-subtitle", "subtitle", "c-m-subtitle");
  bindMeta("m-version", "version");
  bindMeta("m-date", "date");
  bindMeta("m-year", "year");
  bindMeta("m-owner", "owner");
  $("#m-status").addEventListener("change", (e) => {
    state.meta.status = e.target.value;
    dirty = true;
    renderAll();
    announce(`Deck status changed to ${state.meta.status}.`);
  });

  // Bind slide editor fields
  const bindSlide = (id, handler, countId) => {
    $(`#${id}`).addEventListener("input", (e) => {
      const s = state.slides[activeIdx];
      if (!s || s.layout === "cover") return;
      handler(s, e.target.value);
      dirty = true;
      if (countId) updateCounter(id, countId);
      renderAll();
    });
  };
  bindSlide("s-eyebrow", (s, v) => (s.eyebrow = v), "c-eyebrow");
  bindSlide("s-heading", (s, v) => (s.heading = v), "c-heading");
  bindSlide("s-lead", (s, v) => (s.lead = v), "c-lead");
  bindSlide("s-bullets", (s, v) => (s.bullets = v.split(/\r?\n/)), "c-bullets");
  bindSlide("s-left-title", (s, v) => (s.leftTitle = v), "c-left-title");
  bindSlide("s-left-bullets", (s, v) => (s.leftBullets = v.split(/\r?\n/)), "c-left-bullets");
  bindSlide("s-right-title", (s, v) => (s.rightTitle = v), "c-right-title");
  bindSlide("s-right-bullets", (s, v) => (s.rightBullets = v.split(/\r?\n/)), "c-right-bullets");
  bindSlide("s-takeaway", (s, v) => (s.takeaway = v), "c-takeaway");
  bindSlide("s-table", (s, v) => (s.tableText = v), "c-table");
  bindSlide("s-contact", (s, v) => (s.contact = v), "c-contact");

  [0, 1, 2].forEach((idx) => {
    const n = idx + 1;
    const ensureMetrics = (s) => {
      if (!Array.isArray(s.metrics)) {
        s.metrics = [
          { val: "", lbl: "", note: "" },
          { val: "", lbl: "", note: "" },
          { val: "", lbl: "", note: "" },
        ];
      }
      return s.metrics[idx];
    };
    bindSlide(`s-m${n}-val`, (s, v) => (ensureMetrics(s).val = v));
    bindSlide(`s-m${n}-lbl`, (s, v) => (ensureMetrics(s).lbl = v));
    bindSlide(`s-m${n}-note`, (s, v) => (ensureMetrics(s).note = v));
  });

  // Preflight dock toggle
  $("#dock-head").addEventListener("click", () => {
    const list = $("#dock-list");
    list.hidden = !list.hidden;
    $("#dock-head").setAttribute("aria-expanded", String(!list.hidden));
  });

  // Navigation buttons
  const stepSlide = (delta) => {
    const next = Math.max(0, Math.min(state.slides.length - 1, activeIdx + delta));
    if (next !== activeIdx) {
      activeIdx = next;
      syncSlideForm();
      renderSlideList();
      renderStage();
      announce(`Slide ${activeIdx + 1} of ${state.slides.length}.`);
    }
  };
  $("#btn-prev").addEventListener("click", () => stepSlide(-1));
  $("#btn-next").addEventListener("click", () => stepSlide(1));
  $("#present-prev").addEventListener("click", () => stepSlide(-1));
  $("#present-next").addEventListener("click", () => stepSlide(1));

  // Theme switch
  $("#btn-theme").addEventListener("click", () => {
    applyTheme(state.theme === "dark" ? "light" : "dark");
    dirty = true;
    renderAll();
    announce(`Switched to ${state.theme} theme.`);
  });

  // Present mode
  const enterPresent = () => {
    presenting = true;
    $("#present-overlay").hidden = false;
    renderStage();
    $("#present-exit").focus();
    announce(`Entered presentation mode on slide ${activeIdx + 1} of ${state.slides.length}.`);
  };
  const exitPresent = () => {
    presenting = false;
    $("#present-overlay").hidden = true;
    $("#btn-present").focus();
    announce("Exited presentation mode.");
  };
  $("#btn-present").addEventListener("click", enterPresent);
  $("#present-exit").addEventListener("click", exitPresent);

  window.addEventListener("keydown", (e) => {
    if (!presenting) return;
    if (e.key === "Escape") {
      e.preventDefault();
      exitPresent();
    } else if (e.key === "ArrowRight" || e.key === "PageDown" || e.key === " ") {
      e.preventDefault();
      stepSlide(1);
    } else if (e.key === "ArrowLeft" || e.key === "PageUp") {
      e.preventDefault();
      stepSlide(-1);
    } else if (e.key === "Home") {
      e.preventDefault();
      activeIdx = 0;
      renderStage();
    } else if (e.key === "End") {
      e.preventDefault();
      activeIdx = state.slides.length - 1;
      renderStage();
    }
  });

  // Load sample & Reset
  $("#btn-sample").addEventListener("click", () => {
    state = sampleDeck();
    activeIdx = 0;
    dirty = true;
    applyTheme(state.theme);
    syncDeckForm();
    syncSlideForm();
    renderAll();
    announce("Loaded sample 6-slide presentation deck.");
  });

  $("#btn-reset").addEventListener("click", () => $("#reset-dlg").showModal());
  $("#reset-cancel").addEventListener("click", () => $("#reset-dlg").close());
  $("#reset-confirm").addEventListener("click", () => {
    state = blankDeck();
    activeIdx = 0;
    dirty = true;
    applyTheme(state.theme);
    syncDeckForm();
    syncSlideForm();
    renderAll();
    $("#reset-dlg").close();
    announce("Reset deck to blank starter.");
  });

  // Save filled copy (E01 §5.5.6)
  $("#btn-save").addEventListener("click", () => {
    const copy = pristine.cloneNode(true);
    copy.querySelector("#saved").textContent = JSON.stringify(state).replace(/</g, "\\u003c");
    const blob = new Blob(["<!DOCTYPE html>\n" + copy.outerHTML], { type: "text/html;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const slug = (state.meta.title || "TPL-E04-02")
      .replace(/[^A-Za-z0-9]+/g, "-")
      .replace(/^-|-$/g, "")
      .slice(0, 48);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${slug || "TPL-E04-02"}_Presentation.html`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    dirty = false;
    announce(`Saved filled copy as ${a.download}.`);
  });

  // Export 16:9 PDF with overflow & preflight blocking (E01 §5.5.5, E04 §5.4.4)
  $("#btn-export").addEventListener("click", () => {
    renderAll();
    if (issues.length) {
      $("#block-list").innerHTML = issues.map((msg) => `<li class="dock-item">${esc(msg)}</li>`).join("");
      $("#block-list").hidden = false;
      $("#dock-list").hidden = false;
      $("#dock-head").setAttribute("aria-expanded", "true");
      $("#block-dlg").showModal();
      announce(`Export blocked: ${issues.length} preflight issue(s) to fix.`);
      return;
    }
    const total = state.slides.length;
    $("#print-deck").innerHTML = state.slides.map((s, i) => renderSlideMarkup(s, i, total)).join("");
    announce(`Exporting ${total}-slide 16:9 PDF.`);
    window.print();
  });
  $("#block-close").addEventListener("click", () => $("#block-dlg").close());

  window.addEventListener("beforeunload", (e) => {
    if (dirty) {
      e.preventDefault();
      e.returnValue = "";
    }
  });
  window.addEventListener("resize", scaleStage);

  applyTheme(state.theme);
  syncDeckForm();
  syncSlideForm();
  renderAll();
  if (document.fonts) {
    document.fonts.ready.then(() => renderAll());
  }
})();
