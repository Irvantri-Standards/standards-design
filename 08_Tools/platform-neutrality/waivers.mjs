// Live A04 §5.4 waiver record validation from a committed governance repository revision.
import { requireThat as guard, unique, validDate, validate } from './contracts.mjs';
import { parseStrict, readBlob } from './source.mjs';

const CODE_RE = /^REC-A04-\d{3}$/;
const FILE_RE = /^05_Records\/REC-A04-\d{3}_[A-Za-z0-9-]+\.md$/;
const NON_WAIVABLE_RE = /(?:A01(?:\s*\([^)]*\))?\s*§?\s*5\.1\.[234]\b|A03(?:\s*\([^)]*\))?\s*§?\s*5\.2\.4\b)/i;
const WAIVER_BLOCK_RE = /```json\s+neutrality-waiver\r?\n([\s\S]*?)\r?\n```/g;
const MS_PER_DAY = 86_400_000;

const stripCell = value => value.trim().replace(/^\*\*|\*\*$/g, '').replace(/^`|`$/g, '').trim();

function splitRow(line) {
  if (!line.startsWith('|') || !line.endsWith('|')) return null;
  if (/^\|\s*:?-{3,}/.test(line)) return null;
  return line.slice(1, -1).split('|').map(cell => cell.trim());
}

export function daysBetween(fromDate, toDate) {
  guard(validDate(fromDate) && validDate(toDate), 'waiver');
  return Math.round((Date.parse(toDate + 'T00:00:00Z') - Date.parse(fromDate + 'T00:00:00Z')) / MS_PER_DAY);
}

export function parseRecordsIndex(markdown) {
  const index = new Map();
  for (const line of String(markdown).split(/\r?\n/)) {
    const cols = splitRow(line.trim());
    if (!cols || cols.length < 8) continue;
    const code = stripCell(cols[0]);
    if (code === 'Code') continue;
    guard(!index.has(code), 'waiver');
    index.set(code, {
      code,
      record: cols[1].trim(),
      file: stripCell(cols[2]),
      date: stripCell(cols[3]),
      status: stripCell(cols[5]),
      expiry: stripCell(cols[6]),
    });
  }
  return index;
}

function parseHeader(lines) {
  const header = {};
  let started = false;
  for (const raw of lines) {
    const line = raw.trim();
    if (!line.startsWith('|')) {
      if (started) break;
      continue;
    }
    const cols = splitRow(line);
    if (!cols || cols.length < 2) continue;
    const key = stripCell(cols[0]);
    if (key === 'Field') { started = true; continue; }
    started = true;
    header[key] = stripCell(cols[1]);
  }
  return header;
}

function parseSectionOneFields(markdown) {
  const match = markdown.match(/(?:^|\r?\n)##\s+1\.\s+[^\r\n]*\r?\n([\s\S]*?)(?=\r?\n##\s+|$)/);
  guard(Boolean(match), 'waiver');
  const fields = new Map();
  for (const raw of match[1].split(/\r?\n/)) {
    const cols = splitRow(raw.trim());
    if (!cols || cols.length < 3) continue;
    const num = stripCell(cols[0]);
    if (!/^[1-9]$/.test(num)) continue;
    guard(!fields.has(num), 'waiver');
    fields.set(num, cols.slice(2).join(' | ').trim());
  }
  return fields;
}

export function parseWaiverRecord(markdown, expectedCode) {
  try {
    guard(typeof markdown === 'string' && CODE_RE.test(expectedCode), 'waiver');
    const header = parseHeader(markdown.split(/\r?\n/));
    guard(header.Code === expectedCode && header['Record Type'] === 'Waiver', 'waiver');
    const date = header.Date, expiry = header['Expiry Date'], status = header.Status;
    const owner = header.Owner, approver = header.Approver;
    guard(validDate(date) && validDate(expiry) && date <= expiry, 'waiver');
    guard(typeof owner === 'string' && owner.length > 0 && typeof approver === 'string' && approver.length > 0, 'waiver');

    const fields = parseSectionOneFields(markdown);
    for (let n = 1; n <= 9; n++) {
      const value = fields.get(String(n));
      guard(typeof value === 'string' && value.length > 0, 'waiver');
    }
    guard(fields.get('1').includes(expectedCode), 'waiver');
    guard(!NON_WAIVABLE_RE.test(fields.get('4')), 'waiver');
    const signOff = fields.get('9');
    guard(/\bApproved\b/.test(signOff) && signOff.includes(approver), 'waiver');

    const blocks = [...markdown.matchAll(WAIVER_BLOCK_RE)];
    guard(blocks.length === 1, 'waiver');
    const scope = parseStrict(blocks[0][1]);
    validate('waiver-record', scope);
    guard(scope.approval === expectedCode, 'waiver');
    unique(scope.entries, 'id');

    const span = daysBetween(date, expiry);
    let maxDays;
    if (scope.durationBasis === 'standard') {
      maxDays = scope.renewalCount === 1 ? 180 : 90;
    } else {
      guard(/architectural|third-party/i.test(markdown) && /countersign/i.test(markdown), 'waiver');
      maxDays = scope.renewalCount === 1 ? 270 : 180;
    }
    guard(span >= 0 && span <= maxDays, 'waiver');

    for (const entry of scope.entries) {
      guard(validDate(entry.from) && validDate(entry.through), 'waiver');
      guard(date <= entry.from && entry.from <= entry.through && entry.through <= expiry, 'waiver');
    }
    return { code: expectedCode, status, date, expiry, owner, approver,
      durationBasis: scope.durationBasis, renewalCount: scope.renewalCount, entries: scope.entries };
  } catch {
    throw new Error('waiver');
  }
}

export function loadWaiverAuthority(repoDir, revision, approvalCodes) {
  try {
    const indexText = readBlob(repoDir, revision, '05_Records/Records-Index.md');
    const index = parseRecordsIndex(indexText);
    const codes = [...new Set(approvalCodes)];
    const records = [];
    for (const code of codes) {
      guard(CODE_RE.test(code), 'waiver');
      const row = index.get(code);
      guard(row && row.status === 'Approved' && validDate(row.date) && validDate(row.expiry), 'waiver');
      guard(FILE_RE.test(row.file), 'waiver');
      const text = readBlob(repoDir, revision, row.file);
      const rec = parseWaiverRecord(text, code);
      guard(rec.status === 'Approved' && rec.date === row.date && rec.expiry === row.expiry, 'waiver');
      records.push(rec);
    }
    return records;
  } catch {
    throw new Error('waiver');
  }
}

export function verifyWaiverAgainstAuthority(waiver, runDate, authorityMap) {
  guard(waiver && CODE_RE.test(waiver.approval), 'waiver');
  const rec = authorityMap?.get(waiver.approval);
  guard(rec && rec.status === 'Approved', 'waiver');
  guard(validDate(runDate) && validDate(waiver.from) && validDate(waiver.through)
    && validDate(rec.date) && validDate(rec.expiry), 'waiver');
  guard(rec.date <= waiver.from && waiver.from <= runDate && runDate <= waiver.through
    && waiver.through <= rec.expiry && runDate <= rec.expiry, 'waiver');
  const matched = Array.isArray(rec.entries) && rec.entries.some(e =>
    e.id === waiver.id && e.repository === waiver.repository && e.path === waiver.path
    && e.operation === waiver.operation && e.rule === waiver.rule
    && e.from === waiver.from && e.through === waiver.through);
  guard(matched, 'waiver');
  return rec;
}
