import test, { after } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { fixture, pairs } from './fixture.mjs';
import { pins, run } from './run.mjs';
import { loadTrustFromGit, resolveTrust } from './trust.mjs';

const here = fileURLToPath(new URL('.', import.meta.url));
const root = mkdtempSync(join(tmpdir(), 'pn-trust-'));
after(() => rmSync(root, { recursive: true, force: true }));

function makeManifest(overrides = {}) {
  const x = fixture();
  return {
    schemaVersion: 1,
    manifestVersion: 'option-a-v1',
    governanceRevision: 'e'.repeat(40),
    repositories: [
      {
        repository: 'example/fixture',
        binding: x.binding,
        policySource: { kind: 'standards-design', path: '08_Tools/platform-neutrality/policy/pilot-v1.json' },
      },
      {
        repository: 'irvantri-standards/standards-bridgeworks',
        binding: { ...x.binding, repository: 'irvantri-standards/standards-bridgeworks' },
        policySource: { kind: 'private-repository', path: '.neutrality/policy.json' },
      },
    ],
    ...overrides,
  };
}

function initRepo(name) {
  const dir = join(root, name);
  mkdirSync(join(dir, '.neutrality'), { recursive: true });
  mkdirSync(join(dir, '05_Records'), { recursive: true });
  const git = (...args) => execFileSync('git', ['-C', dir, '-c', 'user.name=t', '-c', 'user.email=t@example.invalid',
    '-c', 'commit.gpgsign=false', '-c', 'core.autocrlf=false', ...args], { encoding: 'utf8' }).trim();
  git('init', '-q');
  const commit = () => { git('add', '-A'); git('commit', '-qm', 'c', '--allow-empty'); return git('rev-parse', 'HEAD'); };
  return { dir, git, commit };
}

test('resolveTrust resolves public and private policy sources case-insensitively', () => {
  const manifest = makeManifest();
  const pub = resolveTrust(manifest, 'Example/Fixture');
  assert.equal(pub.policySource.kind, 'standards-design');
  assert.equal(pub.governanceRevision, 'e'.repeat(40));
  assert.equal(pub.binding.repository, 'example/fixture');

  const priv = resolveTrust(manifest, 'Irvantri-Standards/standards-bridgeworks');
  assert.equal(priv.policySource.kind, 'private-repository');
  assert.equal(priv.policySource.path, '.neutrality/policy.json');
});

test('resolveTrust fails closed on invalid manifests, duplicates, mismatch, and unenrolled repos', () => {
  const base = makeManifest();
  const bad = [
    () => resolveTrust(null, 'example/fixture'),
    () => resolveTrust({ ...base, manifestVersion: 'other' }, 'example/fixture'),
    () => resolveTrust({ ...base, extra: true }, 'example/fixture'),
    () => resolveTrust(base, 'example/unknown'),
    () => resolveTrust({ ...base, repositories: [base.repositories[0], base.repositories[0]] }, 'example/fixture'),
    () => resolveTrust({
      ...base,
      repositories: [{ ...base.repositories[0], binding: { ...base.repositories[0].binding, repository: 'other/repo' } }],
    }, 'example/fixture'),
    () => resolveTrust({
      ...base,
      repositories: [{ ...base.repositories[0], policySource: { kind: 'invalid', path: 'p.json' } }],
    }, 'example/fixture'),
    () => resolveTrust({
      ...base,
      repositories: [{ ...base.repositories[0], policySource: { kind: 'standards-design', path: '../escape.json' } }],
    }, 'example/fixture'),
    () => resolveTrust({
      ...base,
      repositories: [{ ...base.repositories[0], binding: { ...base.repositories[0].binding, checkerDigest: 'bad' } }],
    }, 'example/fixture'),
  ];
  for (const fn of bad) assert.throws(fn, /trust/);
});

test('loadTrustFromGit reads committed tree only and rejects duplicate JSON keys', () => {
  const r = initRepo('manifest-git');
  const rel = '08_Tools/platform-neutrality/trust-manifest.json';
  mkdirSync(join(r.dir, '08_Tools/platform-neutrality'), { recursive: true });
  writeFileSync(join(r.dir, rel), JSON.stringify(makeManifest()));
  const rev = r.commit();
  writeFileSync(join(r.dir, rel), '{"schemaVersion":1,"schemaVersion":1}');
  assert.equal(loadTrustFromGit(r.dir, rev, 'example/fixture').binding.mode, 'report-only');
  const dupRev = r.commit();
  assert.throws(() => loadTrustFromGit(r.dir, dupRev, 'example/fixture'), /trust/);
});

test('run.mjs uses external trust manifest and ignores candidate binding edits', () => {
  const r = initRepo('trust-cli');
  const x = fixture(pairs[0].control, 'report-only', 'pass');
  x.policy.scopes = [];
  x.profile.paths = [];
  writeFileSync(join(r.dir, '.neutrality/profile.json'), JSON.stringify(x.profile));
  // Candidate tries to downgrade/change its local binding file.
  writeFileSync(join(r.dir, '.neutrality/binding.json'), JSON.stringify({ ...x.binding, mode: 'enforcing' }));
  const subject = r.commit();

  const policyFile = join(root, 'trust-policy.json');
  writeFileSync(policyFile, JSON.stringify(x.policy));
  Object.assign(x.binding, pins(policyFile));
  const manifestFile = join(root, 'trust-manifest.json');
  writeFileSync(manifestFile, JSON.stringify(makeManifest({
    governanceRevision: subject,
    repositories: [{
      repository: 'example/fixture',
      binding: x.binding,
      policySource: { kind: 'standards-design', path: '08_Tools/platform-neutrality/policy/pilot-v1.json' },
    }],
  })));
  const out = join(root, 'trust-out');

  const ok = run({
    repo: r.dir,
    subject,
    'trust-manifest': manifestFile,
    repository: 'example/fixture',
    'governance-repo': r.dir,
    'governance-rev': subject,
    policy: policyFile,
    environment: 'sandbox',
    prior: 'pass',
    out,
  });
  assert.deepEqual([ok.status, ok.report.completion, ok.report.mode], [0, 'complete', 'report-only']);

  const cliOut = execFileSync(process.execPath, [
    join(here, 'run.mjs'), '--resolve-trust', manifestFile, '--repository', 'example/fixture',
  ], { encoding: 'utf8' });
  assert.equal(JSON.parse(cliOut).binding.mode, 'report-only');

  const unenrolled = run({
    repo: r.dir,
    subject,
    'trust-manifest': manifestFile,
    repository: 'example/other',
    policy: policyFile,
    environment: 'sandbox',
    prior: 'pass',
    out,
  });
  assert.deepEqual([unenrolled.status, unenrolled.report.stage, unenrolled.report.outcome], [1, 'trust', 'fail']);
});

test('option-a-reusable-workflow.yml meets H01 §5.7 hygiene and injection rules', () => {
  const wf = readFileSync(join(here, 'option-a-reusable-workflow.yml'), 'utf8');
  assert.match(wf, /^permissions:\s*\r?\n\s+contents:\s*read\b/m);
  assert.match(wf, /\btimeout-minutes:\s*\d+/);
  const uses = [...wf.matchAll(/uses:\s*(\S+)/g)].map(m => m[1]);
  assert.ok(uses.length >= 3);
  for (const ref of uses) assert.match(ref, /^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+@[0-9a-f]{40}$/, ref);
  const runBody = wf.split(/\n\s+run:\s*\|\r?\n/).slice(1).map(part => part.split(/\n\s+- name:/)[0]).join('\n');
  assert.doesNotMatch(runBody, /\$\{\{\s*(inputs\.|github\.event\.|github\.head_ref|github\.actor)/);
  assert.ok(!wf.includes('/' + 'tmp/'));
});
