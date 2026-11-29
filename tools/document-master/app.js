/* TPL-E01-06 Formal Document Master: application logic.
   Governing: E01 (v2.6.2) §5.5 HTML Authoring Master Profile; E05 (v2.1.0) Document Body Elements.
   Source: tools/document-master/app.js, inlined by tools/build_document_master.py. */
(function () {
  'use strict';

  // The untouched master, captured before anything changes, is the base of every Filled Copy (E01 §5.5.6).
  const PRISTINE = '<!DOCTYPE html>\n' + document.documentElement.outerHTML;
  const LEGACY_STORE_KEY = 'tpl-e01-06-autosave';
  const TAB_ID_KEY = 'tpl-e01-06-tab-id';
  let tabId = '';
  try {
    tabId = sessionStorage.getItem(TAB_ID_KEY) || '';
    if (!tabId) {
      tabId = (crypto && crypto.randomUUID) ? crypto.randomUUID() : (Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 10));
      sessionStorage.setItem(TAB_ID_KEY, tabId);
    }
  } catch (e) {
    tabId = Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 10);
  }
  const STORE_KEY = `${LEGACY_STORE_KEY}:${tabId}`;
  let restoredFromLegacy = false;

  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const MM = 96 / 25.4;
  const TEXT_W_MM = 170;

  const FIELDS = ['f-title', 'f-subtitle', 'f-category', 'f-identifier', 'f-version', 'f-status', 'f-date', 'f-owner', 'f-approver',
    'f-superseded', 'f-waiver', 'f-waiver-expiry', 'f-body', 'f-distribution', 'f-history'];
  const OPTIONS = ['o-twosided', 'o-watermark', 'o-section', 'o-lot', 'o-lof', 'o-back'];
  const LABELS = {
    'f-title': 'Document title', 'f-subtitle': 'Subtitle', 'f-category': 'Category', 'f-identifier': 'Identifier', 'f-version': 'Version',
    'f-status': 'Status', 'f-date': 'Issue date', 'f-owner': 'Owner', 'f-approver': 'Approver', 'f-superseded': 'Superseded by',
    'f-waiver': 'Waiver ID', 'f-waiver-expiry': 'Waiver expiry', 'f-body': 'Body', 'f-distribution': 'Distribution list', 'f-history': 'Revision history'
  };
  const STATUS_ROLE = { 'Planned': 'informative', 'In Review': 'informative', 'Draft': 'warning', 'Approved': 'success', 'Sync Required': 'warning', 'Deprecated': 'danger' };
  // Dynamically harvest every template DOM ID at boot so new UI controls can never drift out of RESERVED_IDS (D04 §5.3.1).
  const RESERVED_IDS = new Set([
    ...[...document.querySelectorAll('[id]')].map(el => el.id),
    'press-print', 'cover-titles', 'rev', 'tbl-distribution', 'tbl-history', 'lot-h', 'lof-h'
  ]);

  let images = {};          // name -> { type, data (data URI), w, h, svg (text, SVG only) }
  let dirty = false;
  const touched = new Set();
  let lastIssues = [];
  let pressView = false;

  // ------------------------------------------------------------------ state
  function collect() {
    const fields = {}, options = {};
    FIELDS.forEach(id => { fields[id] = $(id).value; });
    OPTIONS.forEach(id => { options[id] = $(id).checked; });
    return { v: 1, fields, options, images };
  }
  function apply(state) {
    if (!state || !state.fields) return;
    FIELDS.forEach(id => { if (state.fields[id] != null) $(id).value = String(state.fields[id]); });
    OPTIONS.forEach(id => { if (state.options && state.options[id] != null) $(id).checked = !!state.options[id]; });
    images = state.images || {};
    renderImageList();
  }
  function sampleState() {
    const svg = $('sample-diagram').textContent.trim();
    return {
      v: 1,
      fields: {
        'f-title': 'Document Master Element Reference', 'f-subtitle': 'How every body element looks in a formal document',
        'f-category': 'Reference', 'f-identifier': 'REF-001', 'f-version': 'v1.0.0', 'f-status': 'Approved', 'f-date': '2026-11-28',
        'f-owner': 'Hary Irfantri', 'f-approver': 'Hary Irfantri', 'f-superseded': '', 'f-waiver': '', 'f-waiver-expiry': '',
        'f-body': $('sample-body').textContent.trim(), 'f-distribution': 'Hary Irfantri | Owner and Approver | Irvantri Standards Pte. Ltd.',
        'f-history': $('sample-history').textContent.trim()
      },
      options: { 'o-twosided': false, 'o-watermark': false, 'o-section': true, 'o-lot': true, 'o-lof': true, 'o-back': true },
      images: { 'authoring-flow.svg': { type: 'image/svg+xml', data: 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(svg))), svg, w: 640, h: 220 } }
    };
  }

  // A blank document: required fields empty, a Draft at v0.1.0 dated today, and a first chapter to type over.
  function blankState() {
    const today = new Date().toISOString().slice(0, 10);
    return {
      v: 1,
      fields: {
        'f-title': '', 'f-subtitle': '', 'f-category': '', 'f-identifier': '', 'f-version': 'v0.1.0', 'f-status': 'Draft', 'f-date': today,
        'f-owner': '', 'f-approver': '', 'f-superseded': '', 'f-waiver': '', 'f-waiver-expiry': '',
        'f-body': '# Introduction\n\nReplace this line with the first paragraph of the document.\n',
        'f-distribution': '',
        'f-history': '| Version | Date | Type | Summary of Changes | Approver |\n| :--- | :--- | :--- | :--- | :--- |\n| v0.1.0 | ' + today + ' | Pre-Release | Initial draft. | — |'
      },
      options: { 'o-twosided': false, 'o-watermark': false, 'o-section': false, 'o-lot': false, 'o-lof': false, 'o-back': true },
      images: {}
    };
  }

  // ------------------------------------------------------------------ field rules (E01 §5.1.3, §5.5.4; E02)
  const ISO = /^\d{4}-\d{2}-\d{2}$/;
  const REV_TYPES = new Set(['major', 'minor', 'errata', 'pre-release']);
  function validDate(s) {
    if (!ISO.test(s)) return false;
    const d = new Date(s + 'T00:00:00Z');
    return !isNaN(d) && d.toISOString().slice(0, 10) === s;
  }
  function parseVer(s) {
    const m = /^v(\d+)\.(\d+)\.(\d+)$/.exec((s || '').trim());
    return m ? [+m[1], +m[2], +m[3]] : null;
  }
  function cmpVer(a, b) {
    for (let i = 0; i < 3; i++) { if (a[i] !== b[i]) return a[i] - b[i]; }
    return 0;
  }
  function fieldErrors() {
    const f = collect().fields, e = {};
    const need = (id, fix) => { if (!f[id].trim()) e[id] = `${LABELS[id]} is empty. ${fix}`; };
    need('f-title', 'Enter the document title.');
    need('f-identifier', 'Enter the document identifier.');
    need('f-owner', 'Enter the Owner\'s full name.');
    need('f-approver', 'Enter the Approver\'s full name.');
    const vRaw = f['f-version'].trim();
    const vp = parseVer(vRaw);
    if (!vp) e['f-version'] = 'Version must read vMAJOR.MINOR.ERRATA, such as v1.0.0 (A01 §5.5.1).';
    else if (vp[0] === 0 && vp[1] === 0 && vp[2] === 0) e['f-version'] = 'Version cannot be v0.0.0. Use v0.1.0 for an initial draft or v1.0.0 for an Approved release (E02 §5.1.4).';
    else if (f['f-status'] === 'Approved' && vp[0] === 0) e['f-version'] = 'An Approved document needs v1.0.0 or later; v0.Y.0 is for drafts (E02 §5.1.4).';
    else if (vp[0] === 0 && vp[2] !== 0) e['f-version'] = 'Pre-release drafts must use v0.Y.0 with a zero errata digit (E02 §5.1.4).';
    if (!validDate(f['f-date'].trim())) e['f-date'] = 'Issue date must be a real date written YYYY-MM-DD (C04 §5.1.1).';
    if (f['f-status'] === 'Deprecated' && !f['f-superseded'].trim()) e['f-superseded'] = 'A Deprecated document must name the document that replaces it (E02 §5.4.2).';
    if (f['f-status'] !== 'Deprecated' && f['f-superseded'].trim()) e['f-superseded'] = 'Superseded by applies only to Deprecated documents. Clear it or set the status to Deprecated.';
    const w = f['f-waiver'].trim(), we = f['f-waiver-expiry'].trim();
    if (w && !/^REC-A04-(?!000)\d{3}$/.test(w)) e['f-waiver'] = 'Waiver ID must read REC-A04-001 through REC-A04-999 (E02 §5.3.5).';
    if (w && !validDate(we)) e['f-waiver-expiry'] = 'Enter the waiver expiry as YYYY-MM-DD (E02 §5.3.5).';
    if (!w && we) e['f-waiver'] = 'Enter the Waiver ID that this expiry belongs to, or clear the expiry.';
    if (!f['f-body'].trim()) e['f-body'] = 'The body is empty. Write or paste the document content.';
    f['f-distribution'].split('\n').map(s => s.trim()).filter(Boolean).forEach((line, i) => {
      const parts = line.split('|').map(s => s.trim());
      if (parts.length !== 3 || parts.some(p => !p)) e['f-distribution'] = `Line ${i + 1} needs three parts: Name | Role | Organization.`;
    });
    const histDoc = parseBlock(f['f-history']);
    const ht = histDoc.querySelector('table');
    const hdrs = ht ? [...ht.querySelectorAll('thead th')].map(th => th.textContent.trim().toLowerCase()) : [];
    const expectedHdrs = ['version', 'date', 'type', 'summary of changes', 'approver'];
    if (!ht || hdrs.length !== 5 || expectedHdrs.some((h, idx) => hdrs[idx] !== h)) {
      e['f-history'] = 'Revision history must be a Markdown table with the columns Version, Date, Type, Summary of Changes and Approver (E02 §5.1.3).';
    } else {
      const rows = [...ht.querySelectorAll('tbody tr')];
      if (!rows.length) {
        e['f-history'] = 'Revision history has no rows. Add the current version first.';
      } else {
        let prevV = null;
        for (let r = 0; r < rows.length; r++) {
          const cells = [...rows[r].children].map(td => td.textContent.replace(/`/g, '').trim());
          const rv = cells[0] || '', rd = cells[1] || '', rt = cells[2] || '';
          const rvp = parseVer(rv);
          if (!rvp || (rvp[0] === 0 && rvp[1] === 0 && rvp[2] === 0)) {
            e['f-history'] = `Revision history, row ${r + 1}: version "${rv || 'empty'}" must read vMAJOR.MINOR.ERRATA (E02 §5.1.3).`;
            break;
          }
          if (r === 0 && rv !== vRaw) {
            e['f-history'] = `The newest revision history row is ${rv}, but the version is ${vRaw || 'empty'}. Put the current version first (E02 §5.1.3).`;
            break;
          }
          if (prevV && cmpVer(rvp, prevV) >= 0) {
            e['f-history'] = `Revision history, row ${r + 1} (${rv}): rows must run newest version first (E02 §5.1.3).`;
            break;
          }
          prevV = rvp;
          if (!validDate(rd)) {
            e['f-history'] = `Revision history, row ${r + 1}: date "${rd || 'empty'}" must be a real YYYY-MM-DD date (C04 §5.1.1).`;
            break;
          }
          if (!REV_TYPES.has(rt.toLowerCase())) {
            e['f-history'] = `Revision history, row ${r + 1}: type "${rt || 'empty'}" must be Major, Minor, Errata or Pre-Release (E02 §5.1.3).`;
            break;
          }
        }
      }
    }
    if (f['f-status'] === 'Approved' && $('o-watermark').checked) e['f-status'] = 'Approved documents cannot carry the review watermark (E02 §5.3.4). Turn off Review watermark in Options.';
    // Enforce declared maxlength on every field even when restored via Filled Copy, autosave, or paste (E01 §5.5.4).
    FIELDS.forEach(id => {
      const el = $(id);
      const ml = el && typeof el.maxLength === 'number' ? el.maxLength : -1;
      if (ml > 0 && f[id].length > ml) {
        const over = f[id].length - ml;
        e[id] = `${LABELS[id]} exceeds its ${ml.toLocaleString('en-US')}-character limit by ${over.toLocaleString('en-US')} ${over === 1 ? 'character' : 'characters'} (E01 §5.5.4).`;
      }
    });
    return e;
  }
  function showFieldErrors(all) {
    const e = fieldErrors();
    // Surface layout overflow issues (measureIssues) inline under their owning field (E01 §5.5.5, D03 §5.2.2).
    const layoutByField = {};
    lastIssues.forEach(i => {
      if (i.layout && i.field && !layoutByField[i.field]) layoutByField[i.field] = i.msg;
    });
    FIELDS.forEach(id => {
      const out = $(id.replace('f-', 'e-'));
      const msg = e[id] || layoutByField[id] || '';
      const show = (all || touched.has(id)) && !!msg;
      if (out) out.textContent = show ? msg : '';
      $(id).setAttribute('aria-invalid', show ? 'true' : 'false');
    });
    return e;
  }

  // ------------------------------------------------------------------ Markdown (E05 §5.1)
  const md = new marked.Marked({ gfm: true, breaks: false });
  let ctx = null; // per-render context: footnote definitions, issues
  md.use({
    extensions: [
      { name: 'fnref', level: 'inline', start: s => s.indexOf('[^'),
        tokenizer(src) { const m = /^\[\^([^\]\s]+)\]/.exec(src); if (m) return { type: 'fnref', raw: m[0], id: m[1] }; },
        renderer(t) {
          const def = ctx.footnotes[t.id];
          if (def == null) { ctx.issues.push({ msg: `Footnote [^${t.id}] has no text. Add a line "[^${t.id}]: text" (E05 §5.7.1).`, field: 'f-body', find: `[^${t.id}]` }); return '<sup>?</sup>'; }
          if (ctx.fnStack.has(t.id)) { ctx.issues.push({ msg: `Footnote [^${t.id}] refers to itself in a loop. Remove the circular reference (E05 §5.7.1).`, field: 'f-body', find: `[^${t.id}]` }); return '<sup>?</sup>'; }
          ctx.usedFootnotes.add(t.id);
          ctx.fnStack.add(t.id);
          const inner = md.parseInline(def);
          ctx.fnStack.delete(t.id);
          return `<span class="fn">${inner}</span>`;
        } },
      { name: 'kbd', level: 'inline', start: s => s.indexOf('[['),
        tokenizer(src) { const m = /^\[\[([^\]\n]{1,30})\]\]/.exec(src); if (m) return { type: 'kbd', raw: m[0], text: m[1] }; },
        renderer(t) { return `<kbd>${esc(t.text)}</kbd>`; } },
      { name: 'sup', level: 'inline', start: s => s.indexOf('^'),
        tokenizer(src) { const m = /^\^([^\^\s](?:[^\^\n]{0,40}[^\^\s])?)\^/.exec(src); if (m) return { type: 'sup', raw: m[0], text: m[1] }; },
        renderer(t) { return `<sup>${esc(t.text)}</sup>`; } },
      { name: 'sub', level: 'inline', start: s => { const i = s.search(/(^|[^~])~(?!~)/); return i < 0 ? -1 : (s[i] === '~' ? i : i + 1); },
        tokenizer(src) { const m = /^~(?!~)([^~\s](?:[^~\n]{0,40}[^~\s])?)~(?!~)/.exec(src); if (m) return { type: 'sub', raw: m[0], text: m[1] }; },
        renderer(t) { return `<sub>${esc(t.text)}</sub>`; } },
      { name: 'deflist', level: 'block', start: s => { const m = /\n[^\n]+\n: /.exec('\n' + s); return m ? m.index : -1; },
        tokenizer(src) {
          const re = /^([^\n:][^\n]*)\n((?:: [^\n]*(?:\n|$))+)\n*/;
          let rest = src, raw = '', items = [], m;
          while ((m = re.exec(rest))) {
            const term = m[1].trim();
            if (/^\s*([-*+]|\d+\.|#|>|\|)/.test(m[1]) || term.length > 80 || /[.!?;,]$/.test(term)) break;
            items.push({ term, defs: m[2].split('\n').filter(Boolean).map(l => l.replace(/^: /, '')) });
            raw += m[0]; rest = rest.slice(m[0].length);
          }
          if (items.length) return { type: 'deflist', raw, items };
        },
        renderer(t) {
          return '<dl class="deflist">' + t.items.map(i => `<dt>${md.parseInline(i.term)}</dt>` + i.defs.map(d => `<dd>${md.parseInline(d)}</dd>`).join('')).join('') + '</dl>';
        } }
    ],
    renderer: {
      // Raw HTML is shown as text, never rendered (E05 §5.1.3).
      html(t) { return esc(t.text || t.raw || ''); },
      checkbox(t) { return `<span class="box${t.checked ? ' on' : ''}" role="img" aria-label="${t.checked ? 'Done' : 'Not done'}"></span>`; },
      image(t) { return `<img data-src="${esc(t.href)}" alt="${esc(t.text || '')}" data-title="${esc(t.title || '')}">`; },
      link(t) {
        const text = this.parser.parseInline(t.tokens);
        const href = String(t.href || '').trim();
        if (!text.trim() && /^#/.test(href)) return `<a class="xref" href="${esc(href)}" data-mode="${t.title === 'page' ? 'page' : 'label'}"></a>`;
        if (!/^(https?:|mailto:|#)/i.test(href)) return text;
        return `<a href="${esc(href)}">${text}</a>`;
      },
      code(t) {
        const info = (t.lang || '').trim();
        const lang = (info.match(/^[^\s{]*/) || [''])[0];
        if (lang === 'signoff') return signoffHtml(t.text);
        const lines = /\{lines\}/.test(info);
        const body = lines ? t.text.split('\n').map((l, i) => `<span class="l"><span class="n" aria-hidden="true">${i + 1}</span>${esc(l) || ' '}</span>`).join('') : esc(t.text);
        return `<pre${lines ? ' class="ln"' : ''}>${lang ? `<span class="lang" aria-hidden="true">${esc(lang)}</span>` : ''}<code>${body}</code></pre>`;
      }
    }
  });

  function signoffHtml(text) {
    const blocks = text.split(/\n\s*\n/).map(b => {
      const o = {};
      b.split('\n').forEach(l => { const m = /^\s*(Name|Role|Date)\s*:\s*(.*)$/i.exec(l); if (m) o[m[1].toLowerCase()] = m[2].trim(); });
      return o;
    }).filter(o => Object.keys(o).length);
    if (!blocks.length) {
      ctx.issues.push({ msg: 'Sign-off block is empty. Add Name, Role and Date lines (E05 §5.5.7).', field: 'f-body', find: '```signoff' });
      return '';
    }
    blocks.forEach((o, i) => {
      if (!o.name || !o.role) ctx.issues.push({ msg: `Sign-off block, signatory ${i + 1}: Name and Role are required (E05 §5.5.7).`, field: 'f-body' });
      if (o.date && !validDate(o.date)) ctx.issues.push({ msg: `Sign-off block, signatory ${i + 1}: write the date as YYYY-MM-DD (C04 §5.1.1).`, field: 'f-body' });
    });
    return '<div class="signoff">' + blocks.map(o => `<div class="sig"><dl><dt>Name</dt><dd>${esc(o.name || '')}</dd><dt>Role</dt><dd>${esc(o.role || '')}</dd><dt>Date</dt><dd>${esc(o.date || '—')}</dd></dl><div class="line">Signature</div></div>`).join('') + '</div>';
  }

  // ------------------------------------------------------------------ images
  const SVG_COLOR_ATTRS = ['fill', 'stroke', 'stop-color', 'flood-color', 'lighting-color', 'color'];
  const SVG_COLOR_KEYWORDS = new Set(['none', 'transparent', 'currentcolor', 'inherit', 'initial', 'unset']);
  function decodeSvgDataUri(data) {
    if (!data || typeof data !== 'string') return null;
    try {
      const comma = data.indexOf(',');
      if (comma < 0) return null;
      const meta = data.slice(0, comma);
      const payload = data.slice(comma + 1);
      if (/;base64/i.test(meta)) {
        const bin = atob(payload);
        const bytes = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
        return new TextDecoder('utf-8', { fatal: false }).decode(bytes);
      }
      return decodeURIComponent(payload);
    } catch (e) {
      return null;
    }
  }
  function svgColorsOk(svgText) {
    const doc = new DOMParser().parseFromString(svgText, 'image/svg+xml');
    const root = doc.documentElement;
    if (!root || root.nodeName.toLowerCase() !== 'svg' || doc.querySelector('parsererror')) return [];
    const allowed = new Set(Object.values(palette()).map(v => v.toUpperCase()));
    const bad = new Set();
    const checkVal = (raw) => {
      if (!raw) return;
      const v = raw.trim().replace(/\s*!important$/i, '').trim();
      if (!v || SVG_COLOR_KEYWORDS.has(v.toLowerCase()) || /^url\(\s*#[^)]+\)$/i.test(v)) return;
      if (/^#[0-9A-Fa-f]{6}$/.test(v)) {
        if (!allowed.has(v.toUpperCase())) bad.add(v);
        return;
      }
      if (/^#[0-9A-Fa-f]{3}$/.test(v)) {
        const full = '#' + v.slice(1).split('').map(c => c + c).join('');
        if (!allowed.has(full.toUpperCase())) bad.add(v);
        return;
      }
      bad.add(v);
    };
    const all = [root, ...root.querySelectorAll('*')];
    all.forEach(el => {
      SVG_COLOR_ATTRS.forEach(attr => {
        if (el.hasAttribute(attr)) checkVal(el.getAttribute(attr));
      });
      const st = el.getAttribute('style');
      if (st) {
        st.split(';').forEach(decl => {
          const idx = decl.indexOf(':');
          if (idx < 0) return;
          const prop = decl.slice(0, idx).trim().toLowerCase();
          const val = decl.slice(idx + 1).trim();
          if (SVG_COLOR_ATTRS.includes(prop) || prop === 'background' || prop === 'background-color' || prop === 'border-color') checkVal(val);
        });
      }
    });
    return [...bad];
  }
  let paletteCache = null;
  function palette() {
    if (paletteCache) return paletteCache;
    const cs = getComputedStyle(document.documentElement), out = {};
    ['brand-primary', 'brand-accent', 'brand-deep', 'brand-secondary', 'bg-surface', 'bg-canvas', 'bg-muted', 'bg-tint', 'border-subtle', 'border-default',
      'text-muted', 'text-primary', 'text-mono'].concat(['informative', 'success', 'warning', 'danger', 'neutral'].flatMap(r => [`status-${r}`, `status-${r}-bg`, `status-${r}-border`]))
      .forEach(k => { out[k] = cs.getPropertyValue('--is-color-' + k).trim(); });
    return (paletteCache = out);
  }
  const SVG_NS = 'http://www.w3.org/2000/svg';
  const ALLOWED_IMAGE_MIMES = new Set(['image/png', 'image/jpeg', 'image/svg+xml']);
  const RASTER_DATA_URI_RE = /^data:image\/(png|jpeg);base64,[A-Za-z0-9+/]+={0,2}$/;
  const SVG_ALLOWED_TAGS = new Set([
    'svg', 'g', 'defs', 'title', 'desc', 'symbol', 'use',
    'path', 'rect', 'circle', 'ellipse', 'line', 'polyline', 'polygon',
    'text', 'tspan', 'marker', 'clipPath', 'mask', 'pattern',
    'linearGradient', 'radialGradient', 'stop',
    'filter', 'feGaussianBlur', 'feOffset', 'feFlood', 'feComposite', 'feMerge', 'feMergeNode', 'feBlend', 'feColorMatrix'
  ]);
  const SVG_ALLOWED_ATTRS = new Set([
    'id', 'class', 'viewBox', 'preserveAspectRatio', 'transform', 'd', 'points',
    'x', 'y', 'x1', 'y1', 'x2', 'y2', 'cx', 'cy', 'r', 'rx', 'ry', 'width', 'height', 'dx', 'dy',
    'fill', 'fill-opacity', 'fill-rule', 'stroke', 'stroke-width', 'stroke-linecap', 'stroke-linejoin',
    'stroke-miterlimit', 'stroke-dasharray', 'stroke-dashoffset', 'stroke-opacity', 'opacity', 'color',
    'stop-color', 'stop-opacity', 'offset', 'gradientUnits', 'gradientTransform', 'spreadMethod',
    'markerWidth', 'markerHeight', 'markerUnits', 'refX', 'refY', 'orient', 'marker-start', 'marker-mid', 'marker-end',
    'clip-path', 'clip-rule', 'mask', 'filter', 'in', 'in2', 'result', 'stdDeviation', 'mode', 'operator', 'values', 'type',
    'font-family', 'font-size', 'font-weight', 'font-style', 'text-anchor', 'dominant-baseline', 'alignment-baseline',
    'letter-spacing', 'text-decoration', 'visibility', 'display', 'overflow', 'shape-rendering', 'vector-effect',
    'role', 'aria-label', 'aria-hidden', 'href', 'xlink:href', 'style'
  ]);
  const SVG_URL_ATTRS = new Set(['fill', 'stroke', 'marker-start', 'marker-mid', 'marker-end', 'clip-path', 'mask', 'filter']);

  function sanitizeSvg(text, prefix, alt, widthMm) {
    const doc = new DOMParser().parseFromString(text, 'image/svg+xml');
    const srcRoot = doc.documentElement;
    if (!srcRoot || srcRoot.localName !== 'svg' || (srcRoot.namespaceURI && srcRoot.namespaceURI !== SVG_NS) || doc.querySelector('parsererror')) {
      return null;
    }
    const rejected = [];
    const noteRejected = (item) => { if (rejected.length < 12 && !rejected.includes(item)) rejected.push(item); };

    function rebuild(srcEl, isRoot) {
      if (!isRoot) {
        if (srcEl.namespaceURI !== SVG_NS || !SVG_ALLOWED_TAGS.has(srcEl.localName)) {
          noteRejected(`<${srcEl.nodeName}>`);
          return null;
        }
      }
      const clean = document.createElementNS(SVG_NS, srcEl.localName);
      [...srcEl.attributes].forEach(a => {
        const name = a.name;
        const val = a.value;
        if (name === 'xmlns' || name.startsWith('xmlns:')) return;
        if (/^on/i.test(name)) { noteRejected(name); return; }
        if (!SVG_ALLOWED_ATTRS.has(name)) {
          if (/^(?:href|src|srcdoc|action|formaction|xlink:href)$/i.test(name)) noteRejected(name);
          return;
        }
        if (name === 'id') {
          if (!isRoot && val.trim()) clean.setAttribute('id', prefix + val.trim());
          return;
        }
        if (name === 'href' || name === 'xlink:href') {
          const trimmed = val.trim();
          if (/^#[\w.-]+$/.test(trimmed)) clean.setAttribute('href', '#' + prefix + trimmed.slice(1));
          else noteRejected(`${name}="${trimmed.slice(0, 32)}"`);
          return;
        }
        if (name === 'style') {
          const safeDecls = [];
          val.split(';').forEach(rawDecl => {
            const d = rawDecl.trim();
            if (!d) return;
            if (/url\s*\(|@import|expression\s*\(|javascript\s*:/i.test(d)) { noteRejected('style url/@import'); return; }
            safeDecls.push(d);
          });
          if (safeDecls.length) clean.setAttribute('style', safeDecls.join('; '));
          return;
        }
        if (SVG_URL_ATTRS.has(name) && /url\s*\(/i.test(val)) {
          const trimmed = val.trim();
          if (/^url\(\s*#[\w.-]+\s*\)$/i.test(trimmed)) {
            clean.setAttribute(name, trimmed.replace(/url\(\s*#/i, 'url(#' + prefix));
          } else {
            noteRejected(`${name} url()`);
          }
          return;
        }
        if (isRoot && (name === 'width' || name === 'height')) return;
        clean.setAttribute(name, val);
      });
      for (const child of srcEl.childNodes) {
        if (child.nodeType === 1) {
          const rebuilt = rebuild(child, false);
          if (rebuilt) clean.appendChild(rebuilt);
        } else if (child.nodeType === 3) {
          clean.appendChild(document.createTextNode(child.nodeValue));
        }
      }
      return clean;
    }

    const outSvg = rebuild(srcRoot, true);
    if (!outSvg) return null;
    if (!outSvg.hasAttribute('viewBox')) {
      const rw = parseFloat(srcRoot.getAttribute('width') || '');
      const rh = parseFloat(srcRoot.getAttribute('height') || '');
      if (rw > 0 && rh > 0) outSvg.setAttribute('viewBox', `0 0 ${rw} ${rh}`);
    }
    outSvg.setAttribute('role', 'img');
    outSvg.setAttribute('aria-label', alt || '');
    outSvg.style.width = `${widthMm.toFixed(1)}mm`;
    outSvg.style.height = 'auto';
    outSvg.style.display = 'block';
    outSvg.style.margin = '0 auto';
    return { node: outSvg, rejected };
  }
  function addImageFile(file) {
    return new Promise((resolve) => {
      const mime = (file && file.type ? file.type : '').toLowerCase();
      if (!ALLOWED_IMAGE_MIMES.has(mime)) {
        announce(`${file && file.name ? file.name : 'Image'} uses an unsupported format (${mime || 'unknown'}). Only SVG, PNG and JPEG images are accepted (E05 §5.6.2).`);
        resolve(null);
        return;
      }
      const reader = new FileReader();
      reader.onload = () => {
        const data = reader.result;
        let base = (file.name || 'image').replace(/[^\w.-]+/g, '-');
        if (!/\.(svg|png|jpe?g)$/i.test(base)) base += mime === 'image/svg+xml' ? '.svg' : mime === 'image/png' ? '.png' : '.jpg';
        let name = base, n = 2;
        while (images[name]) name = base.replace(/(\.\w+)$/, `-${n++}$1`);
        const entry = { type: mime, data };
        const done = () => { images[name] = entry; renderImageList(); markDirty(); resolve(name); };
        if (mime === 'image/svg+xml') {
          const svg = decodeSvgDataUri(data);
          if (!svg) { announce(`${file.name} could not be read as an SVG file.`); resolve(null); return; }
          entry.svg = svg;
          const vb = /viewBox\s*=\s*["']\s*[-\d.eE+]+[\s,]+[-\d.eE+]+[\s,]+([\d.eE+]+)[\s,]+([\d.eE+]+)/.exec(svg);
          const sw = /\bwidth\s*=\s*["']\s*([\d.]+)/.exec(svg);
          const sh = /\bheight\s*=\s*["']\s*([\d.]+)/.exec(svg);
          entry.w = vb ? +vb[1] : (sw ? +sw[1] : 600);
          entry.h = vb ? +vb[2] : (sh ? +sh[1] : 400);
          done();
        } else {
          if (!RASTER_DATA_URI_RE.test(data)) { announce(`${file.name} could not be read as a PNG or JPEG image.`); resolve(null); return; }
          const img = new Image();
          img.onload = () => { entry.w = img.naturalWidth; entry.h = img.naturalHeight; done(); };
          img.onerror = () => { announce(`${file.name} could not be read as an image.`); resolve(null); };
          img.src = data;
        }
      };
      reader.readAsDataURL(file);
    });
  }
  function renderImageList() {
    const ul = $('image-list');
    ul.innerHTML = '';
    Object.keys(images).forEach(name => {
      const li = document.createElement('li');
      const im = images[name];
      li.innerHTML = `<code>${esc(name)}</code><span>${im.w || '?'} × ${im.h || '?'}</span>`;
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'btn'; b.textContent = 'Remove'; b.setAttribute('aria-label', `Remove image ${name}`);
      b.addEventListener('click', () => { delete images[name]; renderImageList(); markDirty(); schedule(); });
      li.appendChild(b);
      ul.appendChild(li);
    });
    if (!ul.children.length) ul.innerHTML = '<li><span>No images yet.</span></li>';
  }

  // ------------------------------------------------------------------ build the document
  function parseBlock(mdText) {
    const tpl = document.createElement('template');
    tpl.innerHTML = '<div>' + md.parse(mdText) + '</div>';
    return tpl.content.firstChild;
  }
  function takeAttrs(text) {
    const out = { text, id: null, landscape: false };
    out.text = out.text.replace(/\s*\{#([\w-]+)\}/g, (_, id) => { out.id = id; return ''; });
    out.text = out.text.replace(/\s*\{landscape\}/g, () => { out.landscape = true; return ''; });
    out.text = out.text.trim();
    return out;
  }

  function preprocessBody(raw, ctxObj) {
    const lines = raw.replace(/\r\n?/g, '\n').split('\n');
    const out = [];
    let fenceChar = '', fenceLen = 0, curFn = null;
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i];
      if (!fenceChar) {
        const fm = /^[ ]{0,3}(`{3,}|~{3,})/.exec(line);
        if (fm) {
          fenceChar = fm[1][0];
          fenceLen = fm[1].length;
          curFn = null;
          out.push(line);
          continue;
        }
        const fnm = /^\[\^([^\]\s]+)\]:[ \t]+(.+)$/.exec(line);
        if (fnm) {
          const id = fnm[1], text = fnm[2];
          if (Object.prototype.hasOwnProperty.call(ctxObj.footnotes, id)) {
            ctxObj.issues.push({ msg: `Footnote [^${id}] is defined more than once. Keep a single definition (E05 §5.7.1).`, field: 'f-body', find: `[^${id}]:` });
          }
          ctxObj.footnotes[id] = text;
          curFn = id;
          out.push('');
          continue;
        }
        if (curFn && /^(?:[ ]{2,4}|\t)\S/.test(line)) {
          ctxObj.footnotes[curFn] += ' ' + line.trim();
          out.push('');
          continue;
        }
        curFn = null;
        if (/^\\pagebreak[ \t]*$/.test(line)) {
          out.push('', '@@PAGEBREAK@@', '');
          continue;
        }
        out.push(line);
      } else {
        const closeRe = new RegExp(`^[ ]{0,3}${fenceChar}{${fenceLen},}[ \\t]*$`);
        if (closeRe.test(line)) { fenceChar = ''; fenceLen = 0; }
        out.push(line);
      }
    }
    return out.join('\n');
  }

  function assignId(el, requestedId, fallbackId, label, targets, issues) {
    if (!requestedId) {
      el.id = fallbackId;
      return;
    }
    if (RESERVED_IDS.has(requestedId) || /^auto-/.test(requestedId)) {
      issues.push({ msg: `The id {#${requestedId}} is reserved by the template. Choose a different id (E05 §5.7.2).`, field: 'f-body', find: `{#${requestedId}}` });
      el.id = fallbackId;
      return;
    }
    if (targets[requestedId]) {
      issues.push({ msg: `The id {#${requestedId}} is used twice (E05 §5.7.2).`, field: 'f-body', find: `{#${requestedId}}` });
      el.id = fallbackId;
      return;
    }
    el.id = requestedId;
    targets[requestedId] = label;
  }

  function htmlToPlain(htmlStr) {
    const t = document.createElement('template');
    t.innerHTML = htmlStr || '';
    return t.content.textContent.replace(/\s+/g, ' ').trim();
  }
  function headingPlainText(h) {
    const clone = h.cloneNode(true);
    clone.querySelectorAll('.fn, .hn').forEach(n => n.remove());
    return clone.textContent.replace(/\s+/g, ' ').trim();
  }
  function rasterDimsFromDataUri(dataUri) {
    try {
      const comma = dataUri.indexOf(',');
      if (comma < 0 || !/;base64/i.test(dataUri.slice(0, comma))) return null;
      const bin = atob(dataUri.slice(comma + 1));
      const b = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) b[i] = bin.charCodeAt(i);
      // PNG: 8-byte signature + IHDR chunk (width at 16..19, height at 20..23)
      if (b.length >= 24 && b[0] === 0x89 && b[1] === 0x50 && b[2] === 0x4e && b[3] === 0x47) {
        const w = (b[16] << 24) | (b[17] << 16) | (b[18] << 8) | b[19];
        const h = (b[20] << 24) | (b[21] << 16) | (b[22] << 8) | b[23];
        if (w > 0 && h > 0) return { w: w >>> 0, h: h >>> 0 };
      }
      // JPEG: scan SOF0..SOF3 / SOF5..SOF7 / SOF9..SOF11 / SOF13..SOF15 markers
      if (b.length >= 4 && b[0] === 0xff && b[1] === 0xd8) {
        let i = 2;
        while (i + 9 < b.length) {
          if (b[i] !== 0xff) { i++; continue; }
          while (i < b.length && b[i] === 0xff) i++;
          const m = b[i++];
          if (m === 0xd9 || m === 0xda) break;
          if (i + 1 >= b.length) break;
          const len = (b[i] << 8) | b[i + 1];
          if ((m >= 0xc0 && m <= 0xc3) || (m >= 0xc5 && m <= 0xc7) || (m >= 0xc9 && m <= 0xcb) || (m >= 0xcd && m <= 0xcf)) {
            if (i + 6 < b.length) {
              const h = (b[i + 3] << 8) | b[i + 4];
              const w = (b[i + 5] << 8) | b[i + 6];
              if (w > 0 && h > 0) return { w, h };
            }
            break;
          }
          i += Math.max(2, len);
        }
      }
    } catch (e) { /* fall through */ }
    return null;
  }

  function buildDocument(fillers, backFiller) {
    const s = collect(), f = s.fields, o = s.options;
    const issues = [];
    ctx = { issues, footnotes: {}, usedFootnotes: new Set(), fnStack: new Set() };
    const st = f['f-status'], role = STATUS_ROLE[st];
    const stVars = `--st-fg: var(--is-color-status-${role}); --st-bg: var(--is-color-status-${role}-bg); --st-border: var(--is-color-status-${role}-border);`;
    const year = /^\d{4}/.test((f['f-date'] || '').trim()) ? f['f-date'].trim().slice(0, 4) : '';
    const copyrightLine = year ? `© ${esc(year)} Irvantri Standards Pte. Ltd. All rights reserved.` : '© Irvantri Standards Pte. Ltd. All rights reserved.';
    const ver = esc(f['f-version'].trim());
    const bannerText = st === 'Approved' ? '' : `${esc(st)} — <code class="bver">${ver}</code> | Non-Binding Working Copy. Do not distribute as an Approved baseline.`;
    const lockup = $('lockup-svg').textContent.trim();

    // Footnote definitions and page breaks outside fenced code blocks
    const body = preprocessBody(f['f-body'], ctx);
    const box = parseBlock(body);
    box.querySelectorAll('p').forEach(p => { if (p.textContent.trim() === '@@PAGEBREAK@@') { const d = document.createElement('div'); d.className = 'startpage pb'; p.replaceWith(d); } });
    Object.keys(ctx.footnotes).forEach(id => { if (!ctx.usedFootnotes.has(id)) issues.push({ msg: `Footnote [^${id}] is defined but never used. Remove it or cite it (E05 §5.7.1).`, field: 'f-body', find: `[^${id}]:` }); });

    // Reject unsupported H5 and H6 headings (E05 §5.2.2)
    box.querySelectorAll('h5, h6').forEach(h => {
      const plain = headingPlainText(h);
      issues.push({ msg: `Heading level ${h.tagName[1]} ("${plain}") is not supported. Use heading levels 1 to 4 (E05 §5.2.2).`, field: 'f-body', find: plain });
    });

    // Parts and heading numbers (E05 §5.2.3, §5.8)
    const RANK = { body: 0, appendix: 1, glossary: 2, references: 3 };
    let part = 'body', lastRank = 0, n = [0, 0, 0], appLetter = 0, firstH1Seen = false, prevLvl = 0;
    const toc = [], targets = {};
    const seenBack = { glossary: 0, references: 0 };
    let idx = 0;
    box.querySelectorAll('h1, h2, h3, h4').forEach(h => {
      const lvl = +h.tagName[1];
      const a = takeAttrs(h.innerHTML);
      h.innerHTML = a.text;
      const plain = headingPlainText(h);
      if (lvl > 1 && !firstH1Seen) {
        issues.push({ msg: `Heading "${plain}" appears before the first level-1 heading. Start each chapter with "# Title" (E05 §5.2.2).`, field: 'f-body', find: plain });
      } else if (firstH1Seen && lvl > prevLvl + 1) {
        issues.push({ msg: `Heading "${plain}" skips a heading level (H${prevLvl} to H${lvl}). Use H${prevLvl + 1} instead (E05 §5.2.3, D04 §5.3.1).`, field: 'f-body', find: plain });
      }
      prevLvl = lvl;
      if (lvl === 1) {
        firstH1Seen = true;
        const m = /^Appendix\s+([A-Z])\s*[—–-]\s*(.+)$/.exec(plain);
        if (m) part = 'appendix';
        else if (/^Glossary$/i.test(plain)) part = 'glossary';
        else if (/^References$/i.test(plain)) part = 'references';
        else part = 'body';
        if (RANK[part] < lastRank) issues.push({ msg: `"${plain}" is out of order. Parts run: body, appendices, glossary, references (E05 §5.8.1).`, field: 'f-body', find: plain });
        lastRank = Math.max(lastRank, RANK[part]);
        if (part === 'glossary' || part === 'references') { if (++seenBack[part] > 1) issues.push({ msg: `There is more than one ${part} section (E05 §5.8.1).`, field: 'f-body' }); }
        if (part === 'appendix') {
          appLetter++;
          if (appLetter > 26) {
            issues.push({ msg: `"${plain}" exceeds the 26-appendix limit (A–Z) (E05 §5.8.3).`, field: 'f-body', find: plain });
          } else {
            const letter = String.fromCharCode(64 + appLetter);
            if (m[1] !== letter) issues.push({ msg: `"${plain}" should be Appendix ${letter}: appendices are lettered in order (E05 §5.8.3).`, field: 'f-body', find: plain });
          }
          n = [Math.min(appLetter, 26), 0, 0];
        } else if (part === 'body') { n[0]++; n[1] = 0; n[2] = 0; }
        h.classList.add('part-' + part);
        h.dataset.start = '1';
      } else if (lvl <= 3 && (part === 'body' || part === 'appendix')) {
        n[lvl - 1]++; for (let k = lvl; k < 3; k++) n[k] = 0;
      }
      let num = '', label = '';
      if (part === 'body' && lvl <= 3) { num = n.slice(0, lvl).join('.'); label = 'Section ' + num; }
      if (part === 'appendix' && lvl <= 3) {
        const L = String.fromCharCode(64 + n[0]);
        num = lvl === 1 ? '' : [L].concat(n.slice(1, lvl)).join('.');
        label = lvl === 1 ? 'Appendix ' + L : 'Section ' + num;
      }
      if (part === 'glossary' && lvl === 1) label = 'Glossary';
      if (part === 'references' && lvl === 1) label = 'References';
      if (num) { h.innerHTML = `<span class="hn">${num}</span> ` + h.innerHTML; }
      assignId(h, a.id, 'auto-h-' + (++idx), label || plain, targets, issues);
      h.dataset.part = part;
      if (lvl === 1 || (lvl === 2 && (part === 'body' || part === 'appendix'))) {
        toc.push({ lvl, num: num || '', id: h.id, text: plain });
      }
      if (lvl === 1 && o['o-section']) h.dataset.secname = plain;
    });
    if (!firstH1Seen && f['f-body'].trim()) issues.push({ msg: 'The body has no level-1 heading. Start each chapter with "# Title" (E05 §5.2.2).', field: 'f-body' });

    // Callouts, summary, notes, quotations (E05 §5.5) — process inner-to-outer so nested blockquotes keep transforms
    let summaries = 0;
    const firstH1El = box.querySelector('h1');
    const firstH1Idx = firstH1El ? [...box.children].indexOf(firstH1El) : -1;
    [...box.querySelectorAll('blockquote')].reverse().forEach(bq => {
      const p = bq.querySelector(':scope > p');
      const m = p && /^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION|SUMMARY)\]\s*/i.exec(p.innerHTML);
      if (m) {
        const kind = m[1].toLowerCase();
        p.innerHTML = p.innerHTML.slice(m[0].length).replace(/^<br>\s*/, '');
        if (!p.innerHTML.trim() && bq.children.length > 1) p.remove();
        const div = document.createElement('aside');
        const ct = document.createElement('span'); ct.className = 'ct';
        if (kind === 'summary') {
          summaries++;
          div.className = 'summary';
          ct.textContent = 'Summary';
          const directIdx = [...box.children].indexOf(bq);
          if (bq.parentElement !== box || (firstH1Idx >= 0 && directIdx > firstH1Idx)) {
            issues.push({ msg: 'The summary box must come before the first chapter heading (E05 §5.8.1).', field: 'f-body', find: '[!SUMMARY]' });
          }
        } else {
          div.className = 'callout ' + kind;
          ct.textContent = kind[0].toUpperCase() + kind.slice(1);
        }
        div.appendChild(ct);
        div.append(...bq.childNodes);
        bq.replaceWith(div);
        return;
      }
      const first = p && p.firstElementChild;
      const isNoteStrong = first && first.tagName === 'STRONG' && p.innerHTML.indexOf('<strong>') === 0
        && (/^(Informative Note|Example):$/i.test(first.textContent.trim())
            || (/^(Informative Note|Example)$/i.test(first.textContent.trim()) && first.nextSibling && first.nextSibling.nodeType === 3 && /^\s*:/.test(first.nextSibling.textContent)));
      if (isNoteStrong) {
        const div = document.createElement('aside');
        div.className = 'note-block';
        const label = first.textContent.trim().replace(/:$/, '');
        const hadColonOutside = !/:$/.test(first.textContent.trim());
        if (hadColonOutside && first.nextSibling && first.nextSibling.nodeType === 3) {
          first.nextSibling.textContent = first.nextSibling.textContent.replace(/^\s*:\s*/, '');
        }
        first.remove();
        p.innerHTML = p.innerHTML.replace(/^\s+/, '');
        if (!p.innerHTML.trim() && bq.children.length > 1) p.remove();
        const ct = document.createElement('span'); ct.className = 'ct'; ct.textContent = label;
        div.appendChild(ct);
        div.append(...bq.childNodes);
        bq.replaceWith(div);
        return;
      }
      const last = bq.lastElementChild;
      if (last && last.tagName === 'P') {
        if (/^\s*—\s/.test(last.textContent)) {
          last.classList.add('attrib');
        } else if (/\n\s*—\s/.test(last.innerHTML) || /<br\s*\/?>\s*—\s/.test(last.innerHTML)) {
          const splitMatch = /(?:<br\s*\/?>|\n)\s*(—\s[\s\S]*)$/.exec(last.innerHTML);
          if (splitMatch) {
            last.innerHTML = last.innerHTML.slice(0, splitMatch.index).trim();
            const ap = document.createElement('p');
            ap.className = 'attrib';
            ap.innerHTML = splitMatch[1].trim();
            bq.appendChild(ap);
          }
        }
      }
    });
    if (summaries > 1) issues.push({ msg: `There are ${summaries} summary boxes. A document has at most one (E05 §5.5.4).`, field: 'f-body' });

    // Requirement clauses (E05 §5.5.6)
    box.querySelectorAll('p').forEach(p => {
      const s0 = p.firstChild;
      if (s0 && s0.nodeType === 1 && s0.tagName === 'STRONG' && /^\d+(\.\d+)+$/.test(s0.textContent.trim())) {
        p.classList.add('clause');
        const span = document.createElement('span'); span.className = 'cn'; span.textContent = s0.textContent.trim();
        s0.replaceWith(span);
        if (span.nextSibling && span.nextSibling.nodeType === 3) span.nextSibling.textContent = span.nextSibling.textContent.replace(/^\s+/, '');
      }
    });

    // Lists (E05 §5.3)
    box.querySelectorAll('li').forEach(li => {
      if (li.firstElementChild && li.firstElementChild.classList.contains('box')) li.classList.add('task');
      const pb = li.querySelector(':scope > p > .box'); if (pb) li.classList.add('task');
    });
    if (box.querySelector('li li li li')) issues.push({ msg: 'A list nests four levels deep. Lists stop at three levels (E05 §5.3.1).', field: 'f-body' });

    // Glossary structure & alphabetical order (E05 §5.8.4)
    box.querySelectorAll('h1.part-glossary').forEach(h => {
      let el = h.nextElementSibling, hasDl = false, prevTerm = null;
      while (el && el.tagName !== 'H1') {
        if (el.tagName === 'DL' && el.classList.contains('deflist')) {
          hasDl = true;
          el.querySelectorAll(':scope > dt').forEach(dt => {
            const term = dt.textContent.trim();
            if (prevTerm && term.localeCompare(prevTerm, 'en-US', { sensitivity: 'base' }) < 0) {
              issues.push({ msg: `Glossary term "${term}" is out of alphabetical order (after "${prevTerm}") (E05 §5.8.4).`, field: 'f-body', find: term });
            }
            prevTerm = term;
          });
        } else if (el.tagName === 'UL' || el.tagName === 'OL') {
          issues.push({ msg: 'Glossary terms must use a definition list ("Term" then ": Definition"), not a bulleted or numbered list (E05 §5.8.4).', field: 'f-body', find: 'Glossary' });
        }
        el = el.nextElementSibling;
      }
      if (!hasDl) issues.push({ msg: 'Glossary has no definition list. Add terms using "Term" then ": Definition" (E05 §5.8.4).', field: 'f-body', find: 'Glossary' });
    });

    // References list (E05 §5.7.3)
    box.querySelectorAll('h1.part-references').forEach(h => { let el = h.nextElementSibling; while (el && el.tagName !== 'H1') { if (el.tagName === 'OL') el.classList.add('refs'); el = el.nextElementSibling; } });

    // Numbering scope for tables and figures: body N, appendix A1 (E05 §5.8.3)
    const scopeOf = (el) => {
      let p = el; while (p && p.parentElement !== box) p = p.parentElement;
      let prev = p; while (prev && !(prev.tagName === 'H1')) prev = prev.previousElementSibling;
      if (prev && prev.dataset.part === 'appendix') { const m = /Appendix\s+([A-Z])/.exec(prev.textContent); return m ? 'app:' + m[1] : ''; }
      return '';
    };
    const counters = {};
    const nextLabel = (kind, el) => {
      const sc = scopeOf(el);
      const L = sc.startsWith('app:') ? sc.slice(4) : '';
      const key = kind + (L || '');
      counters[key] = (counters[key] || 0) + 1;
      return `${kind} ${L}${counters[key]}`;
    };
    const tables = [], figures = [];
    const distRows = f['f-distribution'].split('\n').map(l => l.trim()).filter(Boolean).map(l => l.split('|').map(x => x.trim()));
    if (distRows.length) { counters['Table'] = 1; tables.push({ label: 'Table 1', text: 'Distribution list', id: 'tbl-distribution' }); }

    // Tables (E05 §5.4)
    box.querySelectorAll('table').forEach(t => {
      const prev = t.previousElementSibling;
      let cap = null;
      if (prev && prev.tagName === 'P' && /^Table:\s*/.test(prev.textContent)) { cap = takeAttrs(prev.innerHTML.replace(/^Table:\s*/, '')); prev.remove(); }
      const label = nextLabel('Table', t);
      if (!cap || !cap.text) issues.push({ msg: `${label} has no caption. Add a line "Table: caption" just above it (E05 §5.4.1).`, field: 'f-body' });
      const c = document.createElement('caption');
      c.innerHTML = `<b>${label}.</b> ${cap ? cap.text : ''}`;
      t.prepend(c);
      assignId(t, cap && cap.id, 'auto-t-' + tables.length, label, targets, issues);
      tables.push({ label, text: cap ? htmlToPlain(cap.text) : '', id: t.id });
      t.querySelectorAll('[align="right"]').forEach(x => { x.classList.add('num'); });
      t.querySelectorAll('[align="center"]').forEach(x => { x.classList.add('ctr'); });
      t.querySelectorAll('[align]').forEach(x => x.removeAttribute('align'));
      t.querySelectorAll('thead th').forEach((th, ci) => {
        if (!th.textContent.trim()) {
          issues.push({ msg: `${label}, header column ${ci + 1}: the header cell is blank. Name every column (D03 §5.3.1, C04 §5.4.1).`, field: 'f-body' });
        }
      });
      t.querySelectorAll('tbody tr').forEach((tr, r) => {
        [...tr.children].forEach((td, ci) => {
          if (!td.textContent.trim() && !td.querySelector('img, svg')) {
            const col = (t.querySelectorAll('thead th')[ci] || {}).textContent.trim() || `column ${ci + 1}`;
            issues.push({ msg: `${label}, row ${r + 1}, ${col}: the cell is blank. Enter None or — (C04 §5.4.1).`, field: 'f-body' });
          }
        });
      });
      const rows = t.querySelectorAll('tbody tr');
      const lastRow = rows[rows.length - 1];
      if (lastRow && /^Total\b/i.test(lastRow.firstElementChild.textContent.trim())) lastRow.classList.add('total');
      const next = t.nextElementSibling;
      if (next && next.tagName === 'P' && /^(Source|Note):/.test(next.textContent.trim())) { next.className = 'tsource'; t.classList.add('has-source'); }
      if (cap && cap.landscape) {
        const wrap = document.createElement('div'); wrap.className = 'land';
        const rot = document.createElement('div'); rot.className = 'rot';
        t.replaceWith(wrap); rot.appendChild(t);
        if (next && next.classList.contains('tsource')) rot.appendChild(next);
        wrap.appendChild(rot);
      }
    });

    // Figures (E05 §5.6)
    let figN = 0;
    box.querySelectorAll('p').forEach(p => {
      const imgs = [...p.querySelectorAll('img')];
      if (!imgs.length) return;
      const onlyImgs = [...p.childNodes].every(nd => (nd.nodeType === 1 && (nd.tagName === 'IMG' || nd.tagName === 'BR')) || (nd.nodeType === 3 && !nd.textContent.trim()));
      if (!onlyImgs) {
        issues.push({ msg: 'An image sits inside a paragraph of text. Put each figure on its own line (E05 §5.6.3).', field: 'f-body' });
        imgs.forEach(i => i.remove());
        return;
      }
      if (imgs.length > 2) issues.push({ msg: 'A figure holds more than two images. Use at most two side by side (E05 §5.6.3).', field: 'f-body' });
      const label = nextLabel('Figure', p); figN++;
      let capText = null, capId = null;
      const nx = p.nextElementSibling;
      if (nx && nx.tagName === 'P' && /^Figure:\s*/.test(nx.textContent)) { const a = takeAttrs(nx.innerHTML.replace(/^Figure:\s*/, '')); capText = a.text; capId = a.id; nx.remove(); }
      if (imgs.length === 1 && capText == null) { const a = takeAttrs(esc(imgs[0].dataset.title || '')); capText = a.text; capId = a.id; }
      const fig = document.createElement('figure');
      const wrap = document.createElement('div'); wrap.className = 'imgs';
      imgs.slice(0, 2).forEach((img, k) => {
        const cell = document.createElement('div');
        const src = img.dataset.src || '';
        const alt = img.getAttribute('alt') || '';
        if (!alt.trim()) issues.push({ msg: `${label} has no alternative text. Describe the image inside ![...] (E05 §5.6.1).`, field: 'f-body' });
        const maxMm = imgs.length > 1 ? (TEXT_W_MM - 8) / 2 : TEXT_W_MM;
        let entry = images[src] || null;
        let unsupportedMime = '';
        let invalidRasterUri = false;
        if (!entry && /^data:image\//i.test(src)) {
          const semi = src.indexOf(';');
          const type = semi > 5 ? src.slice(5, semi).toLowerCase() : '';
          if (!ALLOWED_IMAGE_MIMES.has(type)) {
            unsupportedMime = type || 'unknown';
          } else if (type !== 'image/svg+xml' && !RASTER_DATA_URI_RE.test(src)) {
            invalidRasterUri = true;
          } else {
            const dims = type === 'image/svg+xml' ? null : rasterDimsFromDataUri(src);
            entry = { type, data: src, w: dims ? dims.w : undefined, h: dims ? dims.h : undefined };
          }
        } else if (entry) {
          const etype = (entry.type || '').toLowerCase();
          if (!ALLOWED_IMAGE_MIMES.has(etype)) {
            unsupportedMime = etype || 'unknown';
            entry = null;
          } else if (etype !== 'image/svg+xml' && !RASTER_DATA_URI_RE.test(entry.data || '')) {
            invalidRasterUri = true;
            entry = null;
          }
        }
        if (unsupportedMime) {
          issues.push({ msg: `${label} uses unsupported image format (${unsupportedMime}). Use SVG, PNG or JPEG only (E05 §5.6.2).`, field: 'f-body', find: src.slice(0, 48) });
          const miss = document.createElement('div'); miss.className = 'sub'; miss.textContent = `[Unsupported image format: ${unsupportedMime}]`; cell.appendChild(miss);
        } else if (invalidRasterUri) {
          issues.push({ msg: `${label} has an invalid raster image URI. Add a valid PNG or JPEG image with Add image (E05 §5.1.3, §5.6.2).`, field: 'f-body', find: src.slice(0, 48) });
          const miss = document.createElement('div'); miss.className = 'sub'; miss.textContent = '[Invalid raster image]'; cell.appendChild(miss);
        } else if (!entry) {
          issues.push({ msg: /^https?:/i.test(src) ? `${label} links to ${src}. Masters work offline: download the image and add it with Add image (E01 §5.5.8).`
            : `${label} uses "${src}", which is not in Images. Add it with Add image (E05 §5.6.2).`, field: 'f-body', find: src });
          const miss = document.createElement('div'); miss.className = 'sub'; miss.textContent = `[Missing image: ${src}]`; cell.appendChild(miss);
        } else if (entry.type.toLowerCase() === 'image/svg+xml') {
          const svgText = entry.svg || decodeSvgDataUri(entry.data);
          if (!svgText) {
            issues.push({ msg: `${label} (${src}) is not a readable SVG file. Export it again as plain SVG and add it with Add image.`, field: 'f-body', find: src.slice(0, 48) });
          } else {
            const bad = svgColorsOk(svgText);
            if (bad.length) issues.push({ msg: `${label} (${src}) uses colors outside B02: ${bad.slice(0, 4).join(', ')}. Redraw it with palette colors (E05 §5.6.4).`, field: 'f-body', find: src.slice(0, 48) });
            const wmm = Math.min(maxMm, (entry.w || 600) / MM);
            const clean = sanitizeSvg(svgText, `f${figN}${k}-`, alt, wmm);
            if (!clean) {
              issues.push({ msg: `${label} (${src}) is not a readable SVG file. Export it again as plain SVG and add it with Add image.`, field: 'f-body', find: src.slice(0, 48) });
            } else {
              if (clean.rejected.length) {
                issues.push({ msg: `${label} (${src.slice(0, 48)}) contains disallowed SVG content (${clean.rejected.slice(0, 3).join(', ')}). Remove active or external SVG elements (E05 §5.1.3, §5.6.4).`, field: 'f-body', find: src.slice(0, 48) });
              }
              cell.appendChild(clean.node);
            }
          }
        } else {
          const rw = entry.w || (rasterDimsFromDataUri(entry.data) || {}).w || 600;
          const wmm = Math.min(maxMm, (rw / 300) * 25.4);
          const elImg = document.createElement('img');
          elImg.src = entry.data;
          elImg.alt = alt;
          elImg.style.width = `${wmm.toFixed(1)}mm`;
          elImg.dataset.raster = '1';
          cell.appendChild(elImg);
        }
        if (imgs.length > 1) {
          const subLabel = alt.trim() || (img.dataset.title ? takeAttrs(img.dataset.title).text : '');
          const subDiv = document.createElement('div');
          subDiv.className = 'sub';
          subDiv.textContent = `(${'ab'[k]}) ${subLabel}`;
          cell.appendChild(subDiv);
        }
        wrap.appendChild(cell);
      });
      fig.appendChild(wrap);
      const fc = document.createElement('figcaption');
      fc.innerHTML = `<b>${label}.</b> ${capText || ''}`;
      if (!capText) issues.push({ msg: `${label} has no caption. Add a title in quotes after the file name, or a "Figure: caption" line below (E05 §5.6.1).`, field: 'f-body' });
      fig.appendChild(fc);
      assignId(fig, capId, 'auto-fig-' + figN, label, targets, issues);
      figures.push({ label, text: capText ? htmlToPlain(capText) : '', id: fig.id });
      p.replaceWith(fig);
    });
    // Catch any images embedded inside table cells, tight lists, headings or definition lists (E05 §5.6.3)
    box.querySelectorAll('img[data-src]').forEach(img => {
      const src = img.dataset.src || '';
      issues.push({
        msg: /^https?:/i.test(src)
          ? `An image inside a table, list or heading links to ${src}. Put figures on their own line and add them with Add image (E01 §5.5.8, E05 §5.6.3).`
          : `An image ("${src}") sits inside a table, list or heading. Put each figure on its own line (E05 §5.6.3).`,
        field: 'f-body',
        find: src || undefined
      });
      img.remove();
    });

    // Cross-references & internal links (E05 §5.7.2)
    const builtInTargets = new Set(['rev', 'tbl-distribution', 'tbl-history', 'lot-h', 'lof-h']);
    box.querySelectorAll('a.xref').forEach(a => {
      const id = a.getAttribute('href').slice(1);
      if (!targets[id]) { issues.push({ msg: `Cross-reference to #${id} has no target. Add {#${id}} to a heading or caption (E05 §5.7.2).`, field: 'f-body', find: `(#${id}` }); a.textContent = '[missing reference]'; return; }
      if (a.dataset.mode === 'page') { a.classList.add('xref-page'); a.textContent = ''; } else a.textContent = targets[id];
    });
    box.querySelectorAll('a[href^="#"]:not(.xref)').forEach(a => {
      const id = a.getAttribute('href').slice(1);
      if (id && !targets[id] && !builtInTargets.has(id)) {
        issues.push({ msg: `Internal link to #${id} has no target. Add {#${id}} to a heading or caption (E05 §5.7.2).`, field: 'f-body', find: `(#${id}` });
      }
    });

    // Lead content before the first Heading 1 (Summary box, etc.) starts on a fresh page without forcing a two-sided recto blank (E05 §5.8.7).
    const kids = [...box.children];
    const firstH1 = kids.findIndex(e => e.tagName === 'H1');
    if (firstH1 !== 0 && kids.length) {
      const pre = document.createElement('div'); pre.className = 'startpage lead';
      (firstH1 < 0 ? kids : kids.slice(0, firstH1)).forEach(k => pre.appendChild(k));
      box.prepend(pre);
    }

    // Revision history (E02 §5.1.3)
    const hist = parseBlock(f['f-history']);
    const ht = hist.querySelector('table');
    let histHtml = '';
    if (ht) {
      const label = nextLabel('Table', box);
      const c = document.createElement('caption'); c.innerHTML = `<b>${label}.</b> Revision history, newest first`; ht.prepend(c);
      ht.querySelectorAll('[align]').forEach(x => x.removeAttribute('align'));
      ht.querySelectorAll('tbody td:first-child').forEach(td => { td.innerHTML = `<code>${esc(td.textContent.replace(/`/g, '').trim())}</code>`; });
      ht.querySelectorAll('tbody tr').forEach((tr, r) => [...tr.children].forEach((td, ci) => { if (!td.textContent.trim()) issues.push({ msg: `Revision history, row ${r + 1}, column ${ci + 1}: the cell is blank. Enter None or — (C04 §5.4.1).`, field: 'f-history' }); }));
      ht.id = 'tbl-history';
      tables.push({ label, text: 'Revision history, newest first', id: 'tbl-history' });
      histHtml = ht.outerHTML;
    }

    // Lists of tables and figures, contents (E05 §5.8.2); front matter flows cleanly without forcing extra recto blanks (E05 §5.8.7)
    const tocItems = toc.map(t => `<li class="l${t.lvl}"><span class="n">${t.num}</span><a href="#${t.id}">${esc(t.text)}</a></li>`).join('')
      + '<li class="l1"><span class="n"></span><a href="#rev">Revision History</a></li>';
    const lot = o['o-lot'] && tables.length ? `<section class="lot startpage"><h2 id="lot-h">List of Tables</h2><ol>${tables.map(t => `<li><span class="n">${esc(t.label)}</span><a href="#${t.id}">${esc(t.text)}</a></li>`).join('')}</ol></section>` : '';
    const lof = o['o-lof'] && figures.length ? `<section class="lot${lot ? '' : ' startpage'}"><h2 id="lof-h">List of Figures</h2><ol>${figures.map(t => `<li><span class="n">${esc(t.label)}</span><a href="#${t.id}">${esc(t.text)}</a></li>`).join('')}</ol></section>` : '';
    const dist = distRows.length ? `<section class="dist startpage"><h2>Distribution List</h2><table id="tbl-distribution"><caption><b>Table 1.</b> Distribution list</caption><thead><tr><th>Name</th><th>Role</th><th>Organization</th></tr></thead><tbody>${distRows.map(r => `<tr>${[0, 1, 2].map(i => `<td>${esc(r[i] || '')}</td>`).join('')}</tr>`).join('')}</tbody></table></section>` : '';

    // Mark Heading 1 / appendix starters in order and insert two-sided fillers (E05 §5.8.7)
    const lockupHdr = lockup;
    const wmText = o['o-watermark'] && st !== 'Approved' ? JSON.stringify(st.toUpperCase()) : '';
    const front = `${dist}<nav class="toc startpage" aria-label="Contents"><h2>Contents</h2><ol>${tocItems}</ol></nav>${lot}${lof}`;
    const backPad = backFiller ? '<div class="filler">This page is intentionally left blank.</div>' : '';
    const html0 = `<div class="main">${front}${box.innerHTML}<section class="rev"><h1 id="rev" data-start="1"${o['o-section'] ? ' data-secname="Revision History"' : ''}>Revision History</h1>${histHtml}</section>${backPad}</div>`;
    const tpl = document.createElement('template'); tpl.innerHTML = html0;
    const starters = [...tpl.content.querySelectorAll('[data-start]')];
    starters.forEach((el, i) => { el.dataset.start = String(i); if (fillers && fillers.has(i)) el.insertAdjacentHTML('beforebegin', '<div class="filler">This page is intentionally left blank.</div>'); });
    const mainHtml = tpl.innerHTML;

    const meta = [
      ['Identifier', esc(f['f-identifier']), 'm'], ['Version', ver, 'm'], ['Status', esc(st), ''],
      ['Issue Date', esc(f['f-date']), 'm'], ['Owner', esc(f['f-owner']), ''], ['Approver', esc(f['f-approver']), '']
    ];
    if (st === 'Deprecated') meta.push(['Superseded By', esc(f['f-superseded']), 'm']);
    if (f['f-waiver'].trim()) { meta.push(['Waiver ID', esc(f['f-waiver']), 'm']); meta.push(['Waiver Expiry', esc(f['f-waiver-expiry']), 'm']); }

    const html = `
<div class="doc${wmText ? ' has-wm' : ''}" style="${stVars}${wmText ? ` --wm-text: ${esc(wmText)};` : ''}">
  <section class="cover" aria-label="Cover">
    <header class="chead">${lockup}<span class="badge"><i></i>${esc(st)}</span></header>
    ${bannerText ? `<div class="banner">${bannerText}</div>` : ''}
    <div class="titles" id="cover-titles">
      <div class="eyebrow">${esc(f['f-category'])}</div>
      <div class="dtitle">${esc(f['f-title'])}</div>
      <p class="dsub">${esc(f['f-subtitle'])}</p>
    </div>
    <div class="panel">
      <dl>${meta.map(m => `<div><dt>${m[0]}</dt><dd${m[2] ? ' class="m"' : ''}>${m[1] || '—'}</dd></div>`).join('')}</dl>
      <div class="cfoot">${copyrightLine}</div>
    </div>
  </section>
  <div class="run-hdr-left" aria-hidden="true">${lockupHdr}</div>
  <div class="run-hdr-right${bannerText ? ' has-banner' : ''}" style="${stVars}"><span class="badge"><i></i>${esc(st)}</span>${bannerText ? `<div class="banner hb">${bannerText}</div>` : ''}</div>
  <div class="run-ftr-left">${esc(f['f-title'])}<span class="sep">|</span><code>${ver}</code></div>
  ${mainHtml}
  ${o['o-back'] ? `<section class="back" aria-label="Back page"><div class="bwrap">${lockup}<p>${copyrightLine}</p></div></section>` : ''}
</div>`;
    return { html, issues, starters: starters.length };
  }

  // ------------------------------------------------------------------ paged rendering
  class Frame extends Paged.Handler {
    renderNode(clone, node) {
      // Repeat table header rows BEFORE Paged.js measures overflow on continuation pages (E05 §5.4.4)
      const el = clone && (clone.nodeType === 1 ? clone : clone.parentElement);
      const t = el && el.closest && el.closest('table[data-split-from]');
      if (!t || t.querySelector('thead')) return;
      const srcEl = node && (node.nodeType === 1 ? node : node.parentElement);
      const srcTable = srcEl && srcEl.closest && srcEl.closest('table');
      const srcHead = srcTable && srcTable.querySelector(':scope > thead');
      if (srcHead) {
        const cap = t.querySelector('caption');
        if (cap) cap.remove();
        const cloned = srcHead.cloneNode(true);
        cloned.removeAttribute('data-ref');
        cloned.querySelectorAll('[data-ref]').forEach(n => n.removeAttribute('data-ref'));
        t.insertBefore(cloned, t.firstChild);
      }
    }
  }
  Paged.registerHandlers(Frame);

  let busy = false, again = false, renderSeq = 0;
  async function layout(html) {
    const stage = $('stage');
    document.querySelectorAll('style[data-pagedjs-inserted-styles]').forEach(s => s.remove());
    stage.innerHTML = '';
    const previewer = new Paged.Previewer();
    const flow = await previewer.preview(html, [{ 'tpl-e01-06.css': $('doc-css').textContent }], stage);
    return flow;
  }
  function pageNo(el) { const p = el && el.closest('.pagedjs_page'); return p ? +p.dataset.pageNumber : 0; }

  async function preview() {
    if (busy) { again = true; return; }
    clearTimeout(timer); timer = null;
    busy = true;
    document.documentElement.dataset.busy = '1';
    const seq = ++renderSeq;
    setStatus('Laying out pages…');
    const t0 = performance.now();
    let ok = false;
    try {
      let built = buildDocument(null, false);
      await layout(built.html);
      if ($('o-twosided').checked) {
        // Each part starts on an odd (right-hand) page and any back page ends on an even (left-hand) page (E05 §5.8.7).
        const fillers = new Set();
        let backFiller = false;
        for (let pass = 0; pass < 2; pass++) {
          let shift = 0, changed = false;
          document.querySelectorAll('#stage [data-start]').forEach(el => {
            const i = +el.dataset.start;
            if (fillers.has(i) || el.hasAttribute('data-split-from')) return;
            const pg = pageNo(el) + shift;
            if (pg && pg % 2 === 0) { fillers.add(i); shift++; changed = true; }
          });
          const backEl = document.querySelector('#stage .back');
          if (backEl) {
            const backPg = pageNo(backEl) + shift;
            if (backPg && backPg % 2 === 1 && !backFiller) { backFiller = true; changed = true; }
          }
          if (!changed) break;
          built = buildDocument(fillers, backFiller);
          await layout(built.html);
        }
      }
      decorate();
      const issues = built.issues.concat(measureIssues());
      lastIssues = issues;
      if (pressView) pressify();
      showFieldErrors();
      showIssues();
      const total = document.querySelectorAll('#stage .pagedjs_page').length;
      setStatus(`${total} pages laid out in ${Math.round(performance.now() - t0)} ms.`);
      ok = true;
    } catch (err) {
      setStatus('The preview could not be laid out. Check the body syntax and try again.');
      console.error(err);
    }
    busy = false;
    if (again) {
      again = false;
      preview();
    } else {
      delete document.documentElement.dataset.busy;
      if (ok) document.documentElement.dataset.ready = String(seq);
    }
  }

  function decorate() {
    // Section name in the running header (E05 §5.9.1)
    if ($('o-section').checked) {
      let current = '';
      document.querySelectorAll('#stage .pagedjs_page').forEach(pg => {
        const h = pg.querySelector('h1[data-secname]');
        if (h) current = h.dataset.secname;
        if (h && h.hasAttribute('data-split-from')) return;
        const box = pg.querySelector('.pagedjs_margin-top-right .run-hdr-right');
        if (box && current) { const s = document.createElement('span'); s.className = 'secname'; s.textContent = current; box.appendChild(s); }
      });
    }
    // Page cross-references: write the resolved number as text so it has an accessible name (E05 §5.7.2)
    document.querySelectorAll('#stage a.xref-page').forEach(a => {
      const id = decodeURIComponent((a.getAttribute('href') || '').slice(1));
      const t = id && document.querySelector(`#stage [data-id="${CSS.escape(id)}"], #stage [id="${CSS.escape(id)}"]`);
      const n = pageNo(t);
      if (n) { a.textContent = String(n); a.classList.add('resolved'); }
    });
    document.querySelectorAll('#stage a.fn[data-footnote-call]').forEach((a, i) => a.setAttribute('aria-label', `Footnote ${i + 1}`));
    // Review watermark (E02 §5.3.3): propagate --wm-text onto each main page so ::before inherits it
    const wm = document.querySelector('#stage .doc.has-wm');
    const wmVal = wm ? wm.style.getPropertyValue('--wm-text') : '';
    document.querySelectorAll('#stage .pagedjs_main_page').forEach(pg => {
      pg.classList.toggle('wm', !!wmVal);
      if (wmVal) pg.style.setProperty('--wm-text', wmVal);
      else pg.style.removeProperty('--wm-text');
    });
  }

  function measureIssues() {
    const out = [];
    const t = document.getElementById('cover-titles');
    const panel = document.querySelector('#stage .cover .panel');
    if (t && t.scrollHeight > t.clientHeight + 1) out.push({ msg: 'The cover title and subtitle overflow their box. Shorten the title or the subtitle (E01 §5.5.5).', field: 'f-title', layout: true });
    if (t && panel && t.getBoundingClientRect().bottom > panel.getBoundingClientRect().top - 2) out.push({ msg: 'The cover title and subtitle overlap the metadata panel. Shorten the title, subtitle, Owner or Approver (E01 §5.5.5).', field: 'f-title', layout: true });
    document.querySelectorAll('#stage .pagedjs_main_page').forEach(pg => {
      const area = pg.querySelector('.pagedjs_area');
      if (!area) return;
      const ar = area.getBoundingClientRect();
      const f = pg.querySelector('.run-ftr-left'), pn = pg.querySelector('.pagedjs_margin-bottom-right');
      const fr = f && document.createRange(); if (fr) fr.selectNodeContents(f);
      if (fr && pn) {
        const fRect = fr.getBoundingClientRect();
        const pnRect = pn.getBoundingClientRect();
        if (fRect.right > pnRect.left - 3 * MM || fRect.width > ar.width - 34 * MM) {
          out.push({ msg: 'The title is too long for the running footer. Shorten the document title (E01 §5.5.5).', field: 'f-title', layout: true });
        }
      }
      const hb = pg.querySelector('.run-hdr-right');
      if (hb && hb.getBoundingClientRect().bottom > ar.top + 1) {
        out.push({ msg: `The running header runs into the body on page ${pg.dataset.pageNumber}. Shorten the status banner inputs or turn off Section name in header (E01 §5.5.5).`, field: 'f-status', layout: true });
      }
      const sn = pg.querySelector('.run-hdr-right .secname');
      if (sn && sn.scrollWidth > sn.clientWidth + 1) {
        const sText = sn.textContent.trim();
        out.push({ msg: `Section name "${sText}" overflows the running header on page ${pg.dataset.pageNumber}. Shorten the level-1 heading or turn off Section name in header (E01 §5.5.5, E05 §5.9.1).`, field: 'f-body', find: sText, layout: true });
      }
    });
    document.querySelectorAll('#stage .pagedjs_page').forEach(pg => {
      const area = pg.querySelector('.pagedjs_area');
      if (!area) return;
      const ar = area.getBoundingClientRect();
      pg.querySelectorAll('.pagedjs_area table:not(.land table), .pagedjs_area pre, .pagedjs_area figure').forEach(el => {
        if (el.closest('.land')) return;
        const er = el.getBoundingClientRect();
        if (el.scrollWidth > el.clientWidth + 2 || er.right > ar.right + 2) {
          const lab = el.querySelector('caption b, figcaption b');
          out.push({ msg: `${lab ? lab.textContent.replace(/\.$/, '') : 'An element'} on page ${pg.dataset.pageNumber} is wider than the text block. ${el.tagName === 'TABLE' ? 'Add {landscape} to its caption or cut columns' : 'Make it narrower'} (E05 §5.4.8).`, field: 'f-body', layout: true });
        }
      });
      // Safety net: detect any clipped table rows pushed outside the page area
      pg.querySelectorAll('.pagedjs_area table:not(.land table) tbody tr').forEach(tr => {
        if (tr.closest('.land')) return;
        const rr = tr.getBoundingClientRect();
        if (rr.width > 0 && (rr.left > ar.right + 2 || rr.bottom > ar.bottom + 2)) {
          const tb = tr.closest('table');
          const lab = tb && tb.querySelector('caption b');
          out.push({ msg: `${lab ? lab.textContent.replace(/\.$/, '') : 'A table'} on page ${pg.dataset.pageNumber} overflows the page area. Split or shorten the table (E05 §5.4.4).`, field: 'f-body', layout: true });
        }
      });
      // Vertical overflow & unwanted splitting on unbreakable elements (figures, callouts, summary, notes, signoff)
      pg.querySelectorAll('.pagedjs_area figure, .pagedjs_area .callout, .pagedjs_area .summary, .pagedjs_area .note-block, .pagedjs_area .signoff').forEach(el => {
        const er = el.getBoundingClientRect();
        const isFig = el.tagName === 'FIGURE';
        const lab = el.querySelector('figcaption b, .ct');
        const name = lab ? lab.textContent.replace(/\.$/, '') : (isFig ? 'A figure' : 'A block');
        if (er.bottom > ar.bottom + 2 || el.hasAttribute('data-split-from') || el.hasAttribute('data-split-to')) {
          out.push({ msg: `${name} on page ${pg.dataset.pageNumber} is too tall to fit on one page. Reduce its height or split its content (${isFig ? 'E05 §5.6.3' : 'E05 §5.5.3'}).`, field: 'f-body', layout: true });
        }
      });
      pg.querySelectorAll('.land').forEach(l => {
        const r = l.querySelector('.rot');
        if (r && (r.scrollHeight > 170 * MM + 2 || r.scrollWidth > 222 * MM + 2)) {
          const lab = r.querySelector('caption b');
          out.push({ msg: `${lab ? lab.textContent.replace(/\.$/, '') : 'A landscape table'} does not fit one rotated page. Split it into smaller tables (E05 §5.4.8).`, field: 'f-body', layout: true });
        }
      });
    });
    const seen = new Set();
    return out.filter(i => !seen.has(i.msg) && seen.add(i.msg));
  }

  function pressIssues() {
    const out = [];
    if ($('f-status').value !== 'Approved') out.push({ msg: 'Press files need Approved status. Draft and review documents stay digital (E03 §5.4.2).', field: 'f-status', press: true });
    const seen = new Set();
    document.querySelectorAll('#stage img[data-raster]').forEach(img => {
      const fig = img.closest('figure'); const lab = fig && fig.querySelector('figcaption b');
      const name = lab ? lab.textContent.replace(/\.$/, '') : 'A figure';
      if (seen.has(name)) return; seen.add(name);
      out.push({ msg: `${name} is a raster image. Press export takes SVG figures only, because colors are never converted automatically (E03 §5.3.1, E05 §5.6.2).`, field: 'f-body', press: true });
    });
    return out;
  }

  function allIssues(press) {
    const fe = fieldErrors();
    const list = Object.entries(fe).map(([id, msg]) => ({ msg, field: id }));
    return list.concat(lastIssues, press ? pressIssues() : []);
  }

  function findOutsideFences(text, needle) {
    if (!needle) return -1;
    const lines = text.split('\n');
    let fence = null, offset = 0;
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i];
      const fm = /^\s*(`{3,}|~{3,})/.exec(line);
      if (fm) {
        if (!fence) fence = fm[1][0];
        else if (line.trim().startsWith(fence.repeat(3))) fence = null;
      } else if (!fence) {
        const idx = line.indexOf(needle);
        if (idx >= 0) return offset + idx;
      }
      offset += line.length + 1;
    }
    return text.indexOf(needle);
  }

  let lastIssuesKey = null;
  function showIssues(press) {
    const list = allIssues(press);
    const box = $('issues');
    $('issues-n').textContent = list.length ? ` · ${list.length} to fix` : '';
    let summaryText = '';
    if (!list.length) {
      const pList = press ? [] : pressIssues();
      if (pList.length) {
        summaryText = `Digital PDF is ready. ${pList.length} press ${pList.length === 1 ? 'check remains' : 'checks remain'} (for commercial print only).`;
      } else {
        summaryText = 'No problems found. Both exports are ready.';
      }
      box.innerHTML = '';
      const okP = document.createElement('p');
      okP.className = 'ok';
      okP.textContent = summaryText;
      box.appendChild(okP);
    } else {
      summaryText = `${list.length} export ${list.length === 1 ? 'check' : 'checks'} to fix.`;
      box.innerHTML = '<ul></ul>';
      const ul = box.firstChild;
      list.forEach(i => {
        const li = document.createElement('li');
        if (i.press) li.className = 'press';
        li.textContent = i.msg + ' ';
        if (i.field) {
          const b = document.createElement('button'); b.type = 'button'; b.className = 'btn'; b.textContent = `Go to ${LABELS[i.field] || 'field'}`;
          b.classList.add('goto-btn');
          b.addEventListener('click', () => {
            const el = $(i.field); el.closest('details').open = true; el.focus();
            // Select the text the item refers to, preferring matches outside fenced code blocks.
            const at = i.find ? findOutsideFences(el.value, i.find) : -1;
            if (at >= 0 && el.setSelectionRange) {
              el.setSelectionRange(at, at + i.find.length);
              const line = el.value.slice(0, at).split('\n').length;
              const lh = parseFloat(getComputedStyle(el).lineHeight) || 20;
              el.scrollTop = Math.max(0, (line - 3) * lh);
            }
          });
          li.appendChild(b);
        }
        ul.appendChild(li);
      });
    }
    const key = `${list.length}|${summaryText}`;
    if (lastIssuesKey !== null && key !== lastIssuesKey) announcePolite(summaryText);
    lastIssuesKey = key;
    return list;
  }

  // ------------------------------------------------------------------ press layout (E01 §5.3.4, §5.5.7)
  function pressify() {
    if (document.querySelector('#stage .press-sheet')) return;
    const add = (sheet, cls, l, t, w, h) => { const i = document.createElement('i'); i.className = cls; Object.assign(i.style, { left: l + 'mm', top: t + 'mm', width: w + 'mm', height: h + 'mm' }); sheet.appendChild(i); };
    document.querySelectorAll('#stage .pagedjs_page').forEach(pg => {
      const sheet = document.createElement('div'); sheet.className = 'press-sheet';
      pg.parentNode.insertBefore(sheet, pg); sheet.appendChild(pg);
      if (pg.classList.contains('pagedjs_first_page')) { // cover spine bleed
        add(sheet, 'bl-deep', 7, 7, 7, 228.72); add(sheet, 'bl-accent', 7, 235.72, 7, 74.28);
      } else if (pg.classList.contains('pagedjs_main_page')) { // top accent bar bleed: 24% / 76% of the 210 mm trim
        add(sheet, 'bl-accent', 7, 7, 53.4, 5); add(sheet, 'bl-deep', 60.4, 7, 162.6, 5);
      }
      [[0, 10, 'h'], [10, 0, 'v'], [223, 10, 'h'], [220, 0, 'v'], [0, 307, 'h'], [10, 310, 'v'], [223, 307, 'h'], [220, 310, 'v']].forEach(([l, t, k]) => {
        const i = document.createElement('i'); i.className = 'crop-' + k; i.style.left = l + 'mm'; i.style.top = t + 'mm'; sheet.appendChild(i);
      });
    });
  }
  function unpressify() {
    document.querySelectorAll('#stage .press-sheet').forEach(sheet => { const pg = sheet.querySelector('.pagedjs_page'); sheet.parentNode.insertBefore(pg, sheet); sheet.remove(); });
  }
  const PRESS_CSS = '@page { size: 230mm 317mm; margin: 0 !important; } html.press-print, html.press-print body { width: 230mm !important; height: auto !important; min-height: 0 !important; max-height: none !important; } '
    + 'html.press-print .pagedjs_pages { height: auto !important; max-height: none !important; } '
    + 'html.press-print .press-sheet > .pagedjs_page, html.press-print .press-sheet .pagedjs_sheet { width: 210mm !important; height: 297mm !important; min-height: 297mm !important; max-height: 297mm !important; break-after: auto !important; page-break-after: auto !important; }';

  // ------------------------------------------------------------------ exports
  function blockExport(list) {
    $('issues').closest('section').scrollIntoView({ block: 'nearest' });
    announce(`Export stopped. ${list.length} ${list.length === 1 ? 'item needs' : 'items need'} fixing; see Export checks.`);
    const firstBtn = $('issues').querySelector('button'); if (firstBtn) firstBtn.focus();
  }
  function withTitle(fn) {
    const old = document.title;
    const f = collect().fields;
    document.title = `${f['f-identifier'].trim()} ${f['f-title'].trim()} ${f['f-version'].trim()}`.trim();
    const done = () => { document.title = old; window.removeEventListener('afterprint', done); };
    window.addEventListener('afterprint', done);
    fn();
  }
  function collectOutline() {
    const out = [];
    const seen = new Set();
    document.querySelectorAll('#stage .pagedjs_page').forEach(pg => {
      const pgNum = Number(pg.dataset.pageNumber);
      if (!pgNum) return;
      pg.querySelectorAll('.pagedjs_area h1, .pagedjs_area h2, .pagedjs_area h3').forEach(h => {
        if (h.hasAttribute('data-split-from') || h.closest('.toc, .lot, .dist')) return;
        const clone = h.cloneNode(true);
        clone.querySelectorAll('.fn, .fn-body').forEach(n => n.remove());
        const title = clone.textContent.replace(/\s+/g, ' ').trim();
        const key = h.dataset.id || h.id || `${h.tagName}:${title}`;
        if (seen.has(key) || !title) return;
        seen.add(key);
        out.push({ level: Number(h.tagName[1]), title, pageIndex: pgNum - 1 });
      });
    });
    return out;
  }
  async function exportDigital() {
    FIELDS.forEach(id => touched.add(id)); showFieldErrors(true);
    if (pressView) togglePressView(false);
    await settle();
    const list = showIssues(false);
    if (list.length) return blockExport(list);
    setStatus('In the print dialog, choose Save as PDF and set margins to None. Then press Finish digital PDF and pick that file to add bookmarks, title, author and language (E05 §5.9.2).');
    withTitle(() => window.print());
  }
  async function requestFinishDigitalPdf() {
    FIELDS.forEach(id => touched.add(id)); showFieldErrors(true);
    if (pressView) togglePressView(false);
    await settle();
    const list = showIssues(false);
    if (list.length) return blockExport(list);
    $('f-finish-pdf').click();
  }
  async function finishDigitalPdf(file) {
    if (!file) return;
    FIELDS.forEach(id => touched.add(id)); showFieldErrors(true);
    if (pressView) togglePressView(false);
    await settle();
    const list = showIssues(false);
    if (list.length) return blockExport(list);
    try {
      const f = collect().fields;
      const bytes = new Uint8Array(await file.arrayBuffer());
      const expectedPages = document.querySelectorAll('#stage .pagedjs_page').length;
      const outline = collectOutline();
      const res = await window.PdfFinish.finishPdf(bytes, {
        title: f['f-title'].trim(),
        author: f['f-owner'].trim(),
        lang: 'en-US',
        outline,
        expectedPages,
      });
      const base = `${f['f-identifier'].trim()} ${f['f-title'].trim()} ${f['f-version'].trim()}`
        .trim().replace(/[<>:"/\\|?*]+/g, '-').replace(/\s+/g, ' ');
      const filename = `${base || 'Document'}.pdf`;
      const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([res.bytes], { type: 'application/pdf' }));
      a.download = filename;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 4000);
      const msg = `Finished digital PDF saved as ${filename}: ${res.pages} pages, ${res.bookmarks} bookmarks, title, author and en-US language set (E05 §5.9.2).`;
      setStatus(msg);
      announce(msg);
      return res;
    } catch (err) {
      console.error(err);
      const internal = err instanceof TypeError || err instanceof RangeError || err instanceof SyntaxError || err instanceof ReferenceError;
      const detail = !internal && err && err.message
        ? err.message
        : 'the selected PDF could not be processed. Export a fresh PDF via Print -> Save as PDF and try again.';
      const msg = `PDF finish stopped: ${detail}`;
      setStatus(msg);
      announce(msg);
      return null;
    }
  }
  async function exportPress() {
    FIELDS.forEach(id => touched.add(id)); showFieldErrors(true);
    await settle();
    const list = showIssues(true);
    if (list.length) return blockExport(list);
    pressify();
    const style = document.createElement('style'); style.id = 'press-print'; style.textContent = PRESS_CSS; document.head.appendChild(style);
    document.documentElement.classList.add('press-print');
    const done = () => {
      style.remove(); document.documentElement.classList.remove('press-print');
      if (!pressView) unpressify();
      window.removeEventListener('afterprint', done);
    };
    window.addEventListener('afterprint', done);
    setStatus('In the print dialog, choose Save as PDF and set margins to None. The Owner then runs tools/press_export.py on the saved file to make the PDF/X-4 press file (E01 §5.3.4).');
    withTitle(() => window.print());
  }
  function togglePressView(on) {
    pressView = on == null ? !pressView : on;
    $('btn-press-preview').setAttribute('aria-pressed', String(pressView));
    document.documentElement.classList.toggle('press-view', pressView);
    if (pressView) pressify(); else unpressify();
    announce(pressView ? 'Press preview on: pages show the 3 mm bleed and crop marks.' : 'Press preview off.');
  }
  async function settle() { clearTimeout(timer); await preview(); while (busy) await new Promise(r => setTimeout(r, 50)); }

  // Filled Copy (E01 §5.5.6)
  function saveFilledCopy() {
    const json = JSON.stringify(collect()).replace(/</g, '\\u003c');
    const html = PRISTINE.replace(new RegExp('(<scr' + 'ipt type="application/json" id="filled-state">)[\\s\\S]*?(</scr' + 'ipt>)'), (_, a, b) => a + json + b);
    const f = collect().fields;
    const cleanPart = (v) => (v || '').trim().replace(/[^\w.-]+/g, '-').replace(/^-+|-+$/g, '');
    const idPart = cleanPart(f['f-identifier']) || 'Document';
    const verPart = cleanPart(f['f-version']);
    const slug = verPart ? `${idPart}_${verPart}` : idPart;
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([html], { type: 'text/html' }));
    a.download = `${slug}_Filled-Copy.html`;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    clearTimeout(autosaveTimer);
    dirty = false;
    try {
      localStorage.removeItem(STORE_KEY);
      if (restoredFromLegacy) { localStorage.removeItem(LEGACY_STORE_KEY); restoredFromLegacy = false; }
    } catch (e) { /* storage unavailable */ }
    announce(`Filled copy saved as ${a.download}. Open it in a browser to keep editing.`);
  }

  // ------------------------------------------------------------------ paste from Word and Google Docs (E05 §5.1.4)
  const td = new TurndownService({ headingStyle: 'atx', bulletListMarker: '-', codeBlockStyle: 'fenced', emDelimiter: '*', strongDelimiter: '**' });
  td.use(turndownPluginGfm.gfm);
  td.remove(['style', 'script', 'meta', 'title', 'link', 'xml']);
  td.addRule('sup', { filter: ['sup'], replacement: c => c.trim() ? `^${c.trim()}^` : '' });
  td.addRule('sub', { filter: ['sub'], replacement: c => c.trim() ? `~${c.trim()}~` : '' });
  td.addRule('underline', { filter: ['u', 'ins'], replacement: c => c });
  td.addRule('font', { filter: ['font', 'mark'], replacement: c => c });
  function cleanPastedHtml(html) {
    const doc = new DOMParser().parseFromString(html, 'text/html');
    // Google Docs wraps content in <b style="font-weight:normal">; Word marks bold and italic with spans.
    doc.querySelectorAll('b, strong').forEach(b => { if (/font-weight:\s*(normal|400)/i.test(b.getAttribute('style') || '')) b.replaceWith(...b.childNodes); });
    doc.querySelectorAll('span').forEach(s => {
      const st = s.getAttribute('style') || '';
      const tags = [];
      if (/font-weight:\s*(bold|[6-9]00)/i.test(st)) tags.push('strong');
      if (/font-style:\s*italic/i.test(st)) tags.push('em');
      if (/text-decoration[^;]*line-through/i.test(st)) tags.push('del');
      if (/vertical-align:\s*super/i.test(st)) tags.push('sup');
      else if (/vertical-align:\s*sub/i.test(st)) tags.push('sub');
      if (tags.length) {
        let outer = null, inner = null;
        tags.forEach(tag => {
          const el = doc.createElement(tag);
          if (!outer) outer = el; else inner.appendChild(el);
          inner = el;
        });
        inner.append(...s.childNodes);
        s.replaceWith(outer);
      }
    });
    // Word list paragraphs (mso-list) become real lists.
    let stack = [];
    [...doc.body.querySelectorAll('p')].forEach(p => {
      const st = p.getAttribute('style') || '';
      const lv = /mso-list:\s*\w+\s+level(\d)/i.exec(st);
      if (!lv) { stack = []; return; }
      const level = +lv[1];
      const marker = p.querySelector('[style*="mso-list:Ignore"], [style*="mso-list: Ignore"]');
      const mtext = marker ? marker.textContent.trim() : '';
      if (marker) marker.remove();
      const ordered = /^(\d+|[a-z]|[ivx]+)[.)]$/i.test(mtext);
      const tag = ordered ? 'ol' : 'ul';
      const li = doc.createElement('li'); li.append(...p.childNodes);
      while (stack.length > level) stack.pop();
      if (stack.length === level && stack[level - 1].tagName.toLowerCase() !== tag) stack.pop();
      while (stack.length < level) {
        const l = doc.createElement(tag);
        if (stack.length) { const parentLi = stack[stack.length - 1].lastElementChild || stack[stack.length - 1].appendChild(doc.createElement('li')); parentLi.appendChild(l); }
        else p.parentNode.insertBefore(l, p);
        stack.push(l);
      }
      stack[stack.length - 1].appendChild(li);
      p.remove();
    });
    // Tables: expand colspan & rowspan, keep cells single-line, ensure a header row for Markdown.
    doc.querySelectorAll('table').forEach(t => {
      const rows = [...t.querySelectorAll('tr')];
      const pending = []; // pending[rowIdx][colIdx] = cellTagName for active rowspans
      rows.forEach((tr, r) => {
        const rowPending = pending[r] || [];
        const origCells = [...tr.children].filter(el => el.tagName === 'TD' || el.tagName === 'TH');
        const newCells = [];
        let c = 0;
        const flushPending = () => {
          while (rowPending[c]) {
            newCells.push(doc.createElement(rowPending[c]));
            c++;
          }
        };
        origCells.forEach(cell => {
          flushPending();
          const cs = Math.max(1, parseInt(cell.getAttribute('colspan'), 10) || 1);
          const rs = Math.max(1, parseInt(cell.getAttribute('rowspan'), 10) || 1);
          cell.removeAttribute('colspan');
          cell.removeAttribute('rowspan');
          newCells.push(cell);
          for (let j = 1; j < cs; j++) newCells.push(doc.createElement(cell.tagName));
          if (rs > 1) {
            for (let k = 1; k < rs && r + k < rows.length; k++) {
              if (!pending[r + k]) pending[r + k] = [];
              for (let j = 0; j < cs; j++) pending[r + k][c + j] = cell.tagName;
            }
          }
          c += cs;
        });
        flushPending();
        tr.replaceChildren(...newCells);
      });
      if (!t.querySelector('th')) {
        const tr = t.querySelector('tr');
        if (tr) { const thead = doc.createElement('thead'); const ntr = doc.createElement('tr'); [...tr.children].forEach(c => { const th = doc.createElement('th'); th.innerHTML = c.innerHTML; ntr.appendChild(th); }); thead.appendChild(ntr); tr.remove(); t.prepend(thead); }
      }
      t.querySelectorAll('td br, th br').forEach(br => br.replaceWith(' '));
      t.querySelectorAll('td p, th p').forEach(p => { p.replaceWith(...p.childNodes, ' '); });
    });
    // Images that are not embedded cannot be kept offline.
    doc.querySelectorAll('img').forEach(img => { const src = img.getAttribute('src') || ''; if (!/^data:image\//.test(src)) img.replaceWith(doc.createTextNode(`[Image not embedded: add it with Add image${img.alt ? ` (${img.alt})` : ''}]`)); });
    doc.querySelectorAll('[style], [class], [face], [color], [size]').forEach(el => { ['style', 'class', 'face', 'color', 'size'].forEach(a => el.removeAttribute(a)); });
    return doc.body.innerHTML;
  }
  function insertWithinLimit(ta, text) {
    const start = ta.selectionStart != null ? ta.selectionStart : ta.value.length;
    const end = ta.selectionEnd != null ? ta.selectionEnd : ta.value.length;
    const ml = typeof ta.maxLength === 'number' ? ta.maxLength : -1;
    let toInsert = text;
    let truncated = false;
    if (ml > 0) {
      const available = Math.max(0, ml - (ta.value.length - (end - start)));
      if (toInsert.length > available) {
        toInsert = toInsert.slice(0, available);
        truncated = true;
      }
    }
    ta.setRangeText(toInsert, start, end, 'end');
    if (truncated) {
      announcePolite(`Inserted text was shortened to fit the ${ml.toLocaleString('en-US')}-character limit for ${LABELS[ta.id] || 'this field'} (E01 §5.5.4).`);
    }
    return !truncated;
  }
  async function onPaste(e) {
    const dt = e.clipboardData;
    if (!dt) return;
    const allImgFiles = [...(dt.files || [])].filter(f => /^image\//i.test(f.type));
    const files = allImgFiles.filter(f => ALLOWED_IMAGE_MIMES.has(f.type.toLowerCase()));
    const rejectedFiles = allImgFiles.filter(f => !ALLOWED_IMAGE_MIMES.has(f.type.toLowerCase()));
    const html = dt.getData('text/html');
    if (!html && !files.length && !rejectedFiles.length) return;
    e.preventDefault();
    const ta = e.target;
    let text = '';
    const skippedImages = [];
    if (html) {
      text = td.turndown(cleanPastedHtml(html.replace(/<!--[\s\S]*?-->/g, '')));
      // Embedded images: move allowed formats (SVG, PNG, JPEG) into the image store and skip unsupported/malformed images without losing text.
      const found = [];
      const extMap = { 'image/png': 'png', 'image/svg+xml': 'svg', 'image/jpeg': 'jpg' };
      text = text.replace(/!\[([^\]]*)\]\((data:image\/[^)\s]+)(?:\s+"([^"]*)")?\)/g, (_, alt, src, title) => {
        const semi = src.indexOf(';');
        const rawMime = semi > 5 ? src.slice(5, semi).toLowerCase() : '';
        const mime = rawMime === 'image/jpg' ? 'image/jpeg' : rawMime;
        if (!ALLOWED_IMAGE_MIMES.has(mime)) {
          skippedImages.push(`unsupported format (${rawMime || 'unknown'})`);
          return `[Unsupported image format (${rawMime || 'unknown'}): convert to PNG, JPEG or SVG and add with Add image${alt ? ` (${alt})` : ''}]`;
        }
        const ext = extMap[mime] || 'png';
        const name = `pasted-${Date.now()}-${found.length + 1}.${ext}`;
        found.push({ name, src, mime });
        return `![${alt}](${name} "${title || 'Caption'}")`;
      });
      for (const it of found) {
        try {
          const resp = await fetch(it.src);
          if (!resp.ok) throw new Error('fetch failed');
          const blob = await resp.blob();
          const savedName = await addImageFile(new File([blob], it.name, { type: it.mime }));
          if (!savedName) skippedImages.push(it.name);
        } catch (err) {
          skippedImages.push(it.name);
        }
      }
    } else {
      for (const f of files) {
        try {
          const name = await addImageFile(f);
          if (name) text += `\n![Describe the image](${name} "Caption")\n`;
          else skippedImages.push(f.name || f.type);
        } catch (err) {
          skippedImages.push(f.name || f.type);
        }
      }
      rejectedFiles.forEach(f => skippedImages.push(`unsupported format (${f.type})`));
    }
    if (text) insertWithinLimit(ta, text);
    markDirty(); schedule();
    if (skippedImages.length) {
      announce(`Pasted text was inserted, but ${skippedImages.length} ${skippedImages.length === 1 ? 'image was' : 'images were'} skipped (${skippedImages.slice(0, 3).join(', ')}). Only SVG, PNG and JPEG images are accepted (E05 §5.6.2).`);
    } else {
      announce('Pasted content converted to Markdown. Check headings, captions and alternative text.');
    }
  }

  // ------------------------------------------------------------------ snippets
  const SNIPPETS = {
    table: '\nTable: Caption describing the table {#tbl-name}\n\n| Item | Amount (SGD) |\n| :--- | ---: |\n| Item one | 0.00 |\n| Total | 0.00 |\n\nSource: Where the numbers come from.\n',
    callout: '\n> [!NOTE]\n> Callout text. Other types: [!TIP], [!IMPORTANT], [!WARNING], [!CAUTION].\n',
    code: '\n```text {lines}\ncode\n```\n',
    quote: '\n> Quoted text.\n>\n> — Source\n',
    figure: '\n![Describe what the image shows](image-name.svg "Caption {#fig-name}")\n',
    footnote: '[^1]\n\n[^1]: Footnote text.\n',
    clause: '\n**5.1.1** The clause text, using SHALL, SHOULD or MAY.\n',
    signoff: '\n```signoff\nName: Full name\nRole: Role\nDate: YYYY-MM-DD\n```\n',
    appendix: '\n# Appendix A — Title\n\n## First section\n\nText.\n',
    break: '\n\\pagebreak\n'
  };

  // ------------------------------------------------------------------ wiring
  let timer = null;
  function schedule() { clearTimeout(timer); timer = setTimeout(() => { timer = null; preview(); }, 700); }
  function setStatus(t) { $('status-line').textContent = t; }
  let announceTimer;
  function announce(t) { clearTimeout(announceTimer); $('live').textContent = ''; announceTimer = setTimeout(() => { $('live').textContent = t; }, 30); }
  let politeTimer;
  function announcePolite(t) {
    const node = $('live-polite');
    if (!node) return;
    clearTimeout(politeTimer);
    node.textContent = '';
    politeTimer = setTimeout(() => { node.textContent = t; }, 30);
  }
  let autosaveTimer;
  function markDirty() {
    dirty = true;
    clearTimeout(autosaveTimer);
    autosaveTimer = setTimeout(() => { try { localStorage.setItem(STORE_KEY, JSON.stringify({ at: new Date().toISOString(), state: collect() })); } catch (e) { /* storage full or blocked */ } }, 1000);
  }

  FIELDS.concat(OPTIONS).forEach(id => {
    const el = $(id);
    el.addEventListener('input', () => { markDirty(); schedule(); if (touched.has(id)) showFieldErrors(); });
    el.addEventListener('change', () => {
      if (id === 'o-watermark') touched.add('f-status');
      markDirty(); schedule(); showFieldErrors();
    });
    el.addEventListener('blur', () => {
      touched.add(id);
      showFieldErrors();
      if (timer) { clearTimeout(timer); timer = null; preview(); }
    });
  });
  $('f-body').addEventListener('paste', onPaste);
  document.querySelectorAll('[data-ins]').forEach(b => b.addEventListener('click', () => {
    const ta = $('f-body');
    insertWithinLimit(ta, SNIPPETS[b.dataset.ins]);
    ta.focus(); markDirty(); schedule();
  }));
  $('btn-add-image').addEventListener('click', () => $('f-image').click());
  $('f-image').addEventListener('change', async (e) => {
    const names = [];
    for (const f of e.target.files) { const n = await addImageFile(f); if (n) names.push(n); }
    e.target.value = '';
    if (names.length) { announce(`Added ${names.join(', ')}. Refer to ${names.length > 1 ? 'them' : 'it'} in the body by name.`); schedule(); }
  });
  $('btn-save').addEventListener('click', saveFilledCopy);
  $('btn-pdf').addEventListener('click', exportDigital);
  $('btn-finish-pdf').addEventListener('click', requestFinishDigitalPdf);
  $('f-finish-pdf').addEventListener('change', async (e) => {
    const file = e.target.files && e.target.files[0];
    e.target.value = '';
    if (file) await finishDigitalPdf(file);
  });
  $('btn-press').addEventListener('click', exportPress);
  $('btn-press-preview').addEventListener('click', () => togglePressView());
  window.addEventListener('beforeunload', (e) => { if (dirty) { e.preventDefault(); e.returnValue = ''; } });

  // Start blank or load the sample. Replacing unsaved work asks first, naming what is lost (C03 §5.3.1).
  let pendingStart = null;
  let startTrigger = null;
  function startWith(kind) {
    clearTimeout(autosaveTimer);
    const state = kind === 'sample' ? sampleState() : blankState();
    apply(state); touched.clear(); showFieldErrors(); dirty = false;
    $('start-confirm').hidden = true; pendingStart = null; startTrigger = null;
    preview();
    announce(kind === 'sample' ? 'Sample document loaded. It shows every body element.' : 'Blank document started. Fill the cover fields first.');
    if (kind === 'blank') $('f-title').focus();
  }
  function askStart(kind, triggerEl) {
    if (!dirty) return startWith(kind);
    pendingStart = kind;
    startTrigger = triggerEl || null;
    $('start-confirm-text').textContent = `This replaces every field, the body and the images with the ${kind === 'sample' ? 'sample' : 'blank'} document. Unsaved changes are lost. Save filled copy first to keep them.`;
    $('start-confirm').hidden = false;
    $('btn-start-no').focus();
  }
  $('btn-blank').addEventListener('click', () => askStart('blank', $('btn-blank')));
  $('btn-sample').addEventListener('click', () => askStart('sample', $('btn-sample')));
  $('btn-start-yes').addEventListener('click', () => { if (pendingStart) startWith(pendingStart); });
  $('btn-start-no').addEventListener('click', () => {
    const back = startTrigger || $('btn-blank');
    $('start-confirm').hidden = true; pendingStart = null; startTrigger = null;
    back.focus();
  });

  // Optional authoring UI theme (System / Light / Dark); remembered in this browser only, never alters the light paper preview or PDF.
  const THEME_KEY = 'tpl-e01-06-theme';
  function setTheme(mode, silent) {
    const val = mode === 'dark' || mode === 'light' ? mode : 'system';
    if (val === 'system') delete document.documentElement.dataset.uiTheme;
    else document.documentElement.dataset.uiTheme = val;
    const sel = $('ui-theme');
    if (sel) sel.value = val;
    try {
      if (val === 'system') localStorage.removeItem(THEME_KEY);
      else localStorage.setItem(THEME_KEY, val);
    } catch (e) { /* storage blocked */ }
    if (!silent) announce(`Interface theme set to ${val}. The document preview stays light.`);
  }
  let savedTheme = 'system';
  try { savedTheme = localStorage.getItem(THEME_KEY) || 'system'; } catch (e) { /* storage blocked */ }
  setTheme(savedTheme, true);
  if ($('ui-theme')) $('ui-theme').addEventListener('change', (e) => setTheme(e.target.value, false));

  // The guide stays open until the author closes it; that choice is remembered in this browser only.
  const GUIDE_KEY = 'tpl-e01-06-guide';
  try { if (localStorage.getItem(GUIDE_KEY) === 'closed') $('guide').open = false; } catch (e) { /* storage blocked */ }
  $('guide').addEventListener('toggle', () => { try { localStorage.setItem(GUIDE_KEY, $('guide').open ? 'open' : 'closed'); } catch (e) { /* storage blocked */ } });

  // Start: a Filled Copy restores its values; otherwise a blank document opens, and this tab's autosaved work is offered.
  const filled = JSON.parse($('filled-state').textContent || 'null');
  apply(filled || blankState());
  if (filled) showFieldErrors(true);
  let saved = null;
  try {
    const rawTab = localStorage.getItem(STORE_KEY);
    if (rawTab) {
      saved = JSON.parse(rawTab);
    } else if (!filled) {
      const rawLegacy = localStorage.getItem(LEGACY_STORE_KEY);
      if (rawLegacy) { saved = JSON.parse(rawLegacy); restoredFromLegacy = true; }
    }
  } catch (e) { saved = null; }
  if (saved && saved.state) {
    $('restore').hidden = false;
    const savedTitle = saved.state.fields && saved.state.fields['f-title'] ? saved.state.fields['f-title'].trim() : '';
    const titlePart = savedTitle ? ` (“${savedTitle.slice(0, 80)}”)` : '';
    $('restore-text').textContent = `Unsaved work${titlePart} from ${saved.at ? saved.at.slice(0, 16).replace('T', ' ') + ' UTC' : 'an earlier session'} was found in this browser.`;
    $('btn-restore').addEventListener('click', () => { apply(saved.state); showFieldErrors(true); $('restore').hidden = true; dirty = true; preview(); announce('Unsaved work restored.'); });
    $('btn-discard').addEventListener('click', () => {
      clearTimeout(autosaveTimer);
      try {
        localStorage.removeItem(STORE_KEY);
        if (restoredFromLegacy) { localStorage.removeItem(LEGACY_STORE_KEY); restoredFromLegacy = false; }
      } catch (e) { /* ignore */ }
      $('restore').hidden = true;
      announce('Unsaved work discarded.');
    });
  }
  window.__tpl = { preview, collect, apply, buildDocument, sampleState, blankState, startWith, allIssues, pressify, unpressify, exportDigital, collectOutline, finishDigitalPdf, exportPress, togglePressView, saveFilledCopy, setTheme, PRESS_CSS, addImageFile, onPaste, cleanPastedHtml, td, STORE_KEY, RESERVED_IDS };
  document.fonts.ready.then(preview);
})();
