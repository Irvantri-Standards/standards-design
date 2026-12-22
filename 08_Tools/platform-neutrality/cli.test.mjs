import test, { after } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { run, pins } from './run.mjs';
import { fixture } from './fixture.mjs';

const SECRET = "ROOT = '/home/private-person/x'";
const root = mkdtempSync(join(tmpdir(), 'pn-cli-'));
after(() => rmSync(root, { recursive: true, force: true }));
const repo = join(root, 'repo');
mkdirSync(join(repo, '.neutrality'), { recursive: true });
const git = (...args) => execFileSync('git', ['-C', repo, '-c', 'user.name=t', '-c', 'user.email=t@example.invalid',
  '-c', 'commit.gpgsign=false', ...args], { encoding: 'utf8' }).trim();
const save = (name, value) => { const f = join(root, name); writeFileSync(f, JSON.stringify(value)); return f; };

function setup(mode) {
  const x = fixture(undefined, mode);
  x.policy.scopes = [];
  x.profile.paths = [];
  writeFileSync(join(repo, '.neutrality/profile.json'), JSON.stringify(x.profile));
  writeFileSync(join(repo, 'tool.py'), SECRET + '\n');
  git('add', '-A');
  git('commit', '-qm', mode, '--allow-empty');
  const policy = save('policy.json', x.policy);
  Object.assign(x.binding, pins(policy));
  return { repo, subject: git('rev-parse', 'HEAD'), policy, binding: save('binding.json', x.binding),
    environment: 'sandbox', prior: 'pass', out: join(root, 'out') };
}
git('init', '-q');
const node = script => [process.execPath, '-e', script];

test('a real tree yields a complete report without file content', () => {
  const r = run(setup('report-only'));
  assert.equal(r.status, 0);
  assert.equal(r.report.completion, 'complete');
  assert.equal(r.report.tracked, 2);
  assert.deepEqual(r.report.findings.map(f => [f.path, f.rule]), [['tool.py', 'fixed-path']]);
  assert.ok(!readFileSync(join(root, 'out', 'report.json'), 'utf8').includes('private-person'));
});

test('enforcing mode exits non-zero on an open finding', () => {
  assert.equal(run(setup('enforcing')).status, 1);
});

test('a crash, hang or silent child is recorded without changing a report-only result', () => {
  const faults = { crash: { child: node('process.exit(3)') }, hang: { child: node('setInterval(()=>{},1000)'), limitMs: 300 },
    silent: { child: node('') } };
  for (const [name, fault] of Object.entries(faults)) {
    for (const prior of ['pass', 'fail']) {
      const r = run({ ...setup('report-only'), prior }, fault);
      assert.deepEqual([r.status, r.report.completion, r.report.stage, r.report.outcome],
        [0, 'incomplete', 'execution', prior], name);
    }
    assert.equal(run(setup('enforcing'), fault).status, 1, name);
  }
});

test('a report left by an earlier run is never reused', () => {
  const options = setup('report-only');
  run(options);
  assert.equal(run(options, { child: node('') }).report.completion, 'incomplete');
});

test('without a trusted binding the receipt fails closed', () => {
  for (const binding of [join(root, 'absent.json'), save('bad.json', { mode: 'report-only' })]) {
    const r = run({ ...setup('report-only'), binding });
    assert.deepEqual([r.status, r.report.stage, r.report.outcome], [1, 'trust', 'fail']);
  }
});

test('a missing, broken or duplicate-key profile is incomplete in the trusted mode', () => {
  for (const content of [null, '{', '{"schemaVersion":1,"schemaVersion":1}']) {
    const options = setup('report-only');
    if (content === null) rmSync(join(repo, '.neutrality/profile.json'));
    else writeFileSync(join(repo, '.neutrality/profile.json'), content);
    git('add', '-A');
    git('commit', '-qm', 'break', '--allow-empty');
    const r = run({ ...options, subject: git('rev-parse', 'HEAD') });
    assert.deepEqual([r.status, r.report.completion, r.report.stage], [0, 'incomplete', 'profile']);
  }
});

test('the command line runs end to end', () => {
  const o = setup('report-only');
  execFileSync(process.execPath, [fileURLToPath(new URL('run.mjs', import.meta.url)),
    ...Object.entries(o).flatMap(([k, v]) => ['--' + k, v])]);
  assert.ok(existsSync(join(o.out, 'report.json')));
});

test('an approved exclusion of a readable file completes and is listed', () => {
  const x = fixture();
  x.policy.scopes = [{ pattern: 'vendor/', kind: 'vendor' }];
  x.policy.exclusions = [{ pattern: 'vendor/', reason: 'third-party' }];
  x.profile.paths = [{ pattern: 'vendor/', kind: 'vendor', operation: 'verify', decision: 'D1' }];
  mkdirSync(join(repo, 'vendor'), { recursive: true });
  writeFileSync(join(repo, 'vendor/lib.py'), SECRET + '\n');
  writeFileSync(join(repo, '.neutrality/profile.json'), JSON.stringify(x.profile));
  git('add', '-A');
  git('commit', '-qm', 'vendor', '--allow-empty');
  const policy = save('policy.json', x.policy);
  Object.assign(x.binding, pins(policy));
  const r = run({ repo, subject: git('rev-parse', 'HEAD'), policy, binding: save('binding.json', x.binding),
    environment: 'sandbox', prior: 'pass', out: join(root, 'out') });
  assert.equal(r.report.completion, 'complete', r.report.stage);
  assert.deepEqual(r.report.excluded, [{ path: 'vendor/lib.py', reason: 'third-party' }]);
  assert.ok(r.report.findings.every(f => f.path !== 'vendor/lib.py'));
});

test('the checker digest covers every module that shapes a report', async () => {
  const { coveredFiles } = await import('./contracts.mjs');
  const modules = readdirSync(new URL('.', import.meta.url))
    .filter(n => n.endsWith('.mjs') && !n.endsWith('.test.mjs') && !['fixture.mjs', 'demo.mjs'].includes(n));
  assert.deepEqual(modules.filter(n => !coveredFiles.includes(n)), []);
});
