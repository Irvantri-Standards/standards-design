import test, { after } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { supervise } from './checker.mjs';
import { digest } from './contracts.mjs';
import { fixture, pairs, path, repository, waiverAuthority } from './fixture.mjs';
import { pins, run } from './run.mjs';
import { loadWaiverAuthority, parseRecordsIndex, parseWaiverRecord } from './waivers.mjs';

const CODE = 'REC-A04-999';
const REC_FILE = '05_Records/REC-A04-999_Neutrality-Test-Waiver.md';
const INDEX_FILE = '05_Records/Records-Index.md';
const here = fileURLToPath(new URL('.', import.meta.url));
const root = mkdtempSync(join(tmpdir(), 'pn-waiver-'));
after(() => rmSync(root, { recursive: true, force: true }));

function makeIndex(rows) {
  const header = [
    '# Governance Records Register',
    '',
    '| Code | Record | File | Date | Related Standard | Status | Expiry Date | Summary |',
    '| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |',
  ];
  return [...header, ...rows.map(r =>
    `| \`${r.code}\` | ${r.record ?? 'Test Waiver'} | \`${r.file ?? REC_FILE}\` | \`${r.date ?? '2026-12-22'}\` | \`A04\`, \`H01\` | \`${r.status ?? 'Approved'}\` | \`${r.expiry ?? '2027-01-20'}\` | Test |`
  )].join('\n') + '\n';
}

function makeWaiver(opts = {}) {
  const code = opts.code ?? CODE;
  const date = opts.date ?? '2026-12-22';
  const expiry = opts.expiry ?? '2027-01-20';
  const status = opts.status ?? 'Approved';
  const recordType = opts.recordType ?? 'Waiver';
  const owner = opts.owner ?? 'Hary Irfantri';
  const approver = opts.approver ?? 'Hary Irfantri';
  const clauses = opts.clauses ?? '`H01 (v3.0.0) §5.10.3`';
  const justification = opts.justification ?? 'Temporary transition pending remediation.';
  const signOff = opts.signOff ?? `\`Approved\`, \`${date}\`, ${approver} (Approver).`;
  const omitField = opts.omitField ?? null;
  const scope = opts.scope ?? {
    schemaVersion: 1,
    approval: code,
    durationBasis: opts.durationBasis ?? 'standard',
    renewalCount: opts.renewalCount ?? 0,
    entries: opts.entries ?? [{
      id: 'W1', repository, path, operation: 'verify', rule: 'mandatory-host',
      from: date, through: opts.through ?? date,
    }],
  };
  const fieldRows = [
    ['1', 'Waiver ID', `\`${code}\``],
    ['2', 'Requestor and Responsible Owner', owner],
    ['3', 'Target Scope', `${repository} file \`${path}\``],
    ['4', 'Waived Clauses', clauses],
    ['5', 'Objective Justification', justification],
    ['6', 'Compensating Controls', 'Report remains visible on every run.'],
    ['7', 'Remediation Plan', 'Replace with portable guidance.'],
    ['8', 'Expiry Date', `\`${expiry}\``],
    ['9', 'Disposition and Sign-Off', signOff],
  ].filter(([num]) => num !== String(omitField));
  const block = opts.rawBlock ?? ['```json neutrality-waiver', JSON.stringify(scope, null, 2), '```'].join('\n');
  return [
    `# ${code} — Neutrality Test Waiver`,
    '',
    '| Field | Value |',
    '| :--- | :--- |',
    `| **Code** | \`${code}\` |`,
    `| **Record Type** | ${recordType} |`,
    `| **Date** | \`${date}\` |`,
    `| **Status** | \`${status}\` |`,
    `| **Owner** | ${owner} |`,
    `| **Approver** | ${approver} |`,
    '| **Related Standards** | `A04 (v2.0.0)`, `H01 (v3.0.0)` |',
    `| **Expiry Date** | \`${expiry}\` |`,
    '',
    '## 1. Waiver Request (`A04 §5.4.5`)',
    '',
    '| # | Field | Value |',
    '| :--- | :--- | :--- |',
    ...fieldRows.map(([n, label, value]) => `| ${n} | ${label} | ${value} |`),
    '',
    '## 2. Machine-Readable Scope',
    '',
    block,
    '',
  ].join('\n');
}

function initRepo(name) {
  const dir = join(root, name);
  mkdirSync(join(dir, '05_Records'), { recursive: true });
  mkdirSync(join(dir, '.neutrality'), { recursive: true });
  const git = (...args) => execFileSync('git', ['-C', dir, '-c', 'user.name=t', '-c', 'user.email=t@example.invalid',
    '-c', 'commit.gpgsign=false', '-c', 'core.autocrlf=false', ...args], { encoding: 'utf8' }).trim();
  git('init', '-q');
  const commit = () => { git('add', '-A'); git('commit', '-qm', 'c', '--allow-empty'); return git('rev-parse', 'HEAD'); };
  return { dir, git, commit };
}

test('parseWaiverRecord accepts valid standard, renewed, and extended records', () => {
  const std = parseWaiverRecord(makeWaiver({ date: '2026-10-01', expiry: '2026-12-30', through: '2026-12-30' }), CODE);
  assert.equal(std.durationBasis, 'standard');
  const ren = parseWaiverRecord(makeWaiver({ date: '2026-07-01', expiry: '2026-12-28', through: '2026-12-28', renewalCount: 1 }), CODE);
  assert.equal(ren.renewalCount, 1);
  const ext = parseWaiverRecord(makeWaiver({
    date: '2026-07-01', expiry: '2026-12-28', through: '2026-12-28', durationBasis: 'extended',
    justification: 'Architectural migration constraint countersigned by Approver.',
  }), CODE);
  assert.equal(ext.durationBasis, 'extended');
  const extRen = parseWaiverRecord(makeWaiver({
    date: '2026-04-01', expiry: '2026-12-27', through: '2026-12-27', durationBasis: 'extended', renewalCount: 1,
    justification: 'Third-party engineering constraint countersigned by Approver.',
  }), CODE);
  assert.equal(extRen.renewalCount, 1);
});

test('parseWaiverRecord rejects record type, mandatory fields, sign-off, and duplicate blocks', () => {
  const bad = [
    { recordType: 'Decision Record' },
    { recordType: 'Pre-Release Gate' },
    { omitField: 1 },
    { omitField: 4 },
    { omitField: 6 },
    { omitField: 9 },
    { signOff: '`Approved`, `2026-12-22`, Someone Else.' },
    { signOff: '`Rejected`, `2026-12-22`, Hary Irfantri.' },
    { rawBlock: 'none' },
    { rawBlock: '```json neutrality-waiver\n{"schemaVersion":1,"schemaVersion":1}\n```' },
    { rawBlock: '```json neutrality-waiver\n{}\n```\n```json neutrality-waiver\n{}\n```' },
  ];
  for (const opts of bad) {
    assert.throws(() => parseWaiverRecord(makeWaiver(opts), CODE), /waiver/, JSON.stringify(opts));
  }
});

test('A04 §5.4.3 non-waivable clauses and §5.4.4 blanket paths are rejected', () => {
  for (const clauses of [
    '`A01 §5.1.2`',
    '`A01 §5.1.3`',
    '`A01 §5.1.4`',
    '`A01 (v6.0.0) §5.1.4`',
    '`A03 §5.2.4`',
  ]) {
    assert.throws(() => parseWaiverRecord(makeWaiver({ clauses }), CODE), /waiver/, clauses);
  }
  for (const badPath of ['*', 'demo/*.txt', 'demo/', '.', '../escape', '/abs/file.txt']) {
    assert.throws(() => parseWaiverRecord(makeWaiver({
      entries: [{ id: 'W1', repository, path: badPath, operation: 'verify', rule: 'mandatory-host',
        from: '2026-12-22', through: '2026-12-22' }],
    }), CODE), /waiver/, badPath);
  }
});

test('A04 §5.4.6 duration caps and entry date bounds are enforced', () => {
  const cases = [
    { name: 'standard-91d', date: '2026-10-01', expiry: '2026-12-31', through: '2026-12-31' },
    { name: 'extended-no-justification', date: '2026-07-01', expiry: '2026-12-28', through: '2026-12-28',
      durationBasis: 'extended', justification: 'Schedule pressure only.' },
    { name: 'extended-181d', date: '2026-07-01', expiry: '2026-12-29', through: '2026-12-29',
      durationBasis: 'extended', justification: 'Architectural constraint countersigned by Approver.' },
    { name: 'renewal-2', renewalCount: 2 },
    { name: 'entry-after-expiry', date: '2026-12-22', expiry: '2027-01-10', through: '2027-01-11' },
    { name: 'entry-before-date', date: '2026-12-22', expiry: '2027-01-10',
      entries: [{ id: 'W1', repository, path, operation: 'verify', rule: 'mandatory-host',
        from: '2026-12-21', through: '2026-12-22' }] },
  ];
  for (const c of cases) {
    assert.throws(() => parseWaiverRecord(makeWaiver(c), CODE), /waiver/, c.name);
  }
});

test('parseRecordsIndex rejects duplicates and live Records-Index.md shows terminal waivers', () => {
  assert.throws(() => parseRecordsIndex(makeIndex([{ code: CODE }, { code: CODE }])), /waiver/);
  const real = readFileSync(join(here, '../../05_Records/Records-Index.md'), 'utf8');
  const index = parseRecordsIndex(real);
  assert.equal(index.get('REC-A04-063')?.status, 'Closed');
  assert.equal(index.get('REC-A04-067')?.status, 'Closed');
});

test('loadWaiverAuthority checks register status, sync, and ignores uncommitted edits', () => {
  const r = initRepo('gov-unit');
  writeFileSync(join(r.dir, INDEX_FILE), makeIndex([{ code: CODE }]));
  writeFileSync(join(r.dir, REC_FILE), makeWaiver());
  const approvedRev = r.commit();
  assert.equal(loadWaiverAuthority(r.dir, approvedRev, [CODE])[0].code, CODE);

  // Uncommitted status downgrade on disk must not affect reading approvedRev.
  writeFileSync(join(r.dir, REC_FILE), makeWaiver({ status: 'Revoked' }));
  assert.equal(loadWaiverAuthority(r.dir, approvedRev, [CODE])[0].status, 'Approved');

  for (const status of ['Open', 'Closed', 'Expired', 'Revoked', 'Rejected']) {
    writeFileSync(join(r.dir, INDEX_FILE), makeIndex([{ code: CODE, status }]));
    writeFileSync(join(r.dir, REC_FILE), makeWaiver({ status }));
    const rev = r.commit();
    assert.throws(() => loadWaiverAuthority(r.dir, rev, [CODE]), /waiver/, status);
  }

  // Register/header expiry mismatch must fail closed.
  writeFileSync(join(r.dir, INDEX_FILE), makeIndex([{ code: CODE, status: 'Approved', expiry: '2027-01-21' }]));
  writeFileSync(join(r.dir, REC_FILE), makeWaiver({ status: 'Approved', expiry: '2027-01-20' }));
  assert.throws(() => loadWaiverAuthority(r.dir, r.commit(), [CODE]), /waiver/);
});

test('exact 7-tuple match and expiry boundaries across both modes and prior outcomes', () => {
  for (const mode of ['report-only', 'enforcing']) {
    for (const prior of ['pass', 'fail']) {
      const blocked = mode === 'enforcing' ? 'fail' : prior;
      const base = () => {
        const x = fixture(pairs[0].sample, mode, prior);
        x.profile.waiverRefs.push('W1');
        x.policy.waivers.push({ id: 'W1', approval: CODE, repository, path,
          operation: 'verify', rule: 'mandatory-host', from: '2026-12-22', through: '2026-12-22' });
        x.waiverRecords = [waiverAuthority()];
        x.binding.policyDigest = digest(x.policy);
        return x;
      };
      const ok = supervise(base());
      assert.deepEqual([ok.completion, ok.findings[0].disposition, ok.findings[0].waiver, ok.outcome],
        ['complete', 'waived', CODE, prior]);

      const missing = base();
      missing.waiverRecords = [];
      assert.deepEqual([supervise(missing).completion, supervise(missing).stage, supervise(missing).outcome],
        ['incomplete', 'waiver', blocked]);

      for (const field of ['id', 'repository', 'path', 'operation', 'rule', 'from', 'through']) {
        const bad = base();
        bad.waiverRecords = [waiverAuthority({
          entries: [{ ...bad.waiverRecords[0].entries[0], [field]: field === 'from' || field === 'through' ? '2026-12-23' : 'mismatch' }],
        })];
        const res = supervise(bad);
        assert.deepEqual([res.completion, res.stage, res.outcome], ['incomplete', 'waiver', blocked], field);
      }
    }
  }
});

test('CLI run.mjs enforces live committed waiver authority and fails closed without it', () => {
  const today = new Date().toISOString().slice(0, 10);
  const r = initRepo('gov-cli');
  const x = fixture(pairs[0].sample, 'enforcing', 'pass');
  x.profile.paths = [{ pattern: 'demo.txt', kind: 'content', operation: 'verify', decision: 'D1' }];
  x.policy.scopes = [{ pattern: 'demo.txt', kind: 'content' }];
  x.profile.waiverRefs.push('W1');
  x.policy.waivers.push({ id: 'W1', approval: CODE, repository, path: 'demo.txt',
    operation: 'verify', rule: 'mandatory-host', from: today, through: today });
  writeFileSync(join(r.dir, 'demo.txt'), pairs[0].sample.text + '\n');
  writeFileSync(join(r.dir, '.neutrality/profile.json'), JSON.stringify(x.profile));
  writeFileSync(join(r.dir, INDEX_FILE), makeIndex([{ code: CODE, date: today, expiry: today }]));
  writeFileSync(join(r.dir, REC_FILE), makeWaiver({
    date: today, expiry: today, through: today,
    entries: [{ id: 'W1', repository, path: 'demo.txt', operation: 'verify', rule: 'mandatory-host', from: today, through: today }],
  }));
  const subject = r.commit();
  const policyFile = join(root, 'cli-policy.json');
  writeFileSync(policyFile, JSON.stringify(x.policy));
  Object.assign(x.binding, pins(policyFile));
  const bindingFile = join(root, 'cli-binding.json');
  writeFileSync(bindingFile, JSON.stringify(x.binding));
  const out = join(root, 'cli-out');

  const withoutGov = run({ repo: r.dir, subject, binding: bindingFile, policy: policyFile,
    environment: 'sandbox', prior: 'pass', out });
  assert.deepEqual([withoutGov.status, withoutGov.report.stage], [1, 'waiver']);

  const withGov = run({ repo: r.dir, subject, binding: bindingFile, policy: policyFile,
    'governance-repo': r.dir, 'governance-rev': subject, environment: 'sandbox', prior: 'pass', out });
  assert.deepEqual([withGov.status, withGov.report.completion, withGov.report.findings[0].waiver],
    [0, 'complete', CODE]);
});
