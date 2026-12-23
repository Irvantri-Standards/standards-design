import test, { after } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { pins } from './run.mjs';
import { fixture } from './fixture.mjs';

const here = fileURLToPath(new URL('.', import.meta.url));
const workflow = readFileSync(join(here, '../../.github/workflows/library-checks.yml'), 'utf8');
const step = workflow.split('- name: Neutrality pilot (report-only)')[1]?.split('\n      - name:')[0] ?? '';
const script = (step.split('run: |\n')[1] ?? '').replace(/^ {10}/gm, '');

const root = mkdtempSync(join(tmpdir(), 'pn-step-'));
after(() => rmSync(root, { recursive: true, force: true }));
const git = (dir, ...args) => execFileSync('git', ['-C', dir, '-c', 'user.name=t', '-c', 'user.email=t@example.invalid',
  '-c', 'commit.gpgsign=false', ...args], { encoding: 'utf8' }).trim();
const commit = dir => { git(dir, 'add', '-A'); git(dir, 'commit', '-qm', 'c', '--allow-empty'); return git(dir, 'rev-parse', 'HEAD'); };
const json = (file, value) => writeFileSync(file, JSON.stringify(value));

// A repository whose first commit holds the checker and policy, like a pinned standards-design revision.
function repository(name) {
  const dir = join(root, name);
  mkdirSync(join(dir, '.neutrality'), { recursive: true });
  execFileSync('git', ['init', '-q', dir]);
  git(dir, 'config', 'core.autocrlf', 'false');
  git(dir, 'config', 'uploadpack.allowAnySHA1InWant', 'true');
  git(dir, 'remote', 'add', 'origin', dir);
  cpSync(here, join(dir, '08_Tools/platform-neutrality'), { recursive: true });
  const x = fixture();
  x.policy.scopes = [];
  mkdirSync(join(dir, '08_Tools/platform-neutrality/policy'), { recursive: true });
  json(join(dir, '08_Tools/platform-neutrality/policy/pilot-v1.json'), x.policy);
  return { dir, x, pinned: commit(dir) };
}

function findBash() {
  const probe = spawnSync('bash', ['--version'], { stdio: 'ignore' });
  if (!probe.error && probe.status === 0) return 'bash';
  if (process.platform === 'win32') {
    const gitBin = spawnSync('where.exe', ['git'], { encoding: 'utf8' });
    const gitExe = gitBin.status === 0 ? gitBin.stdout.split(/\r?\n/)[0]?.trim() : '';
    const candidates = [
      gitExe ? join(dirname(dirname(gitExe)), 'bin', 'bash.exe') : '',
      gitExe ? join(dirname(dirname(gitExe)), 'usr', 'bin', 'bash.exe') : '',
      join(process.env.LOCALAPPDATA ?? '', 'Programs', 'Git', 'bin', 'bash.exe'),
      join(process.env.ProgramFiles ?? '', 'Git', 'bin', 'bash.exe'),
    ].filter(Boolean);
    for (const c of candidates) if (existsSync(c)) return c;
  }
  return 'bash';
}
const BASH = findBash();

function execute(dir, base, subject) {
  const temp = mkdtempSync(join(root, 'runner-'));
  const env = { ...process.env, BASE_SHA: base, GITHUB_SHA: subject, PRIOR: 'pass', RUNNER_TEMP: temp, GITHUB_WORKSPACE: dir };
  const done = spawnSync(BASH, ['-eo', 'pipefail', '-c', script], { cwd: dir, env, encoding: 'utf8' });
  return { done, report: JSON.parse(readFileSync(join(temp, 'neutrality/report.json'), 'utf8')) };
}

test('the step never changes the job result and always has a time limit', () => {
  for (const line of ['if: always()', 'continue-on-error: true', 'timeout-minutes: 10']) assert.ok(step.includes(line), line);
  assert.ok(!script.includes('${{'), 'event values enter through env only');
});

test('without a binding at the base commit the step records an incomplete trust receipt', () => {
  const { dir, pinned } = repository('unbound');
  for (const base of [pinned, '', '0'.repeat(40), '$(touch hacked)']) {
    const { report } = execute(dir, base, pinned);
    assert.deepEqual([report.completion, report.stage], ['incomplete', 'trust'], base);
  }
});

test('the binding and checker come from the base commit, not the change under test', () => {
  const { dir, x, pinned } = repository('bound');
  Object.assign(x.binding, pins(join(dir, '08_Tools/platform-neutrality/policy/pilot-v1.json')),
    { checkerRevision: pinned, policyRevision: pinned });
  Object.assign(x.profile, { checkerRevision: pinned, policyRevision: pinned, paths: [] });
  x.profile.environments[0].id = x.profile.operations[0].environment = 'ubuntu-node22';
  json(join(dir, '.neutrality/binding.json'), x.binding);
  json(join(dir, '.neutrality/profile.json'), x.profile);
  const base = commit(dir);
  // The change under test tries to switch mode and break the checker.
  json(join(dir, '.neutrality/binding.json'), { ...x.binding, mode: 'enforcing' });
  writeFileSync(join(dir, '08_Tools/platform-neutrality/run.mjs'), 'process.exit(9)\n');
  const { done, report } = execute(dir, base, commit(dir));
  assert.equal(done.status, 0, done.stderr);
  assert.deepEqual([report.completion, report.mode], ['complete', 'report-only']);
});

test('the policy comes from its own pinned revision, apart from the checker', () => {
  const { dir, x, pinned } = repository('two-pins');
  const file = join(dir, '08_Tools/platform-neutrality/policy/pilot-v1.json');
  x.policy.scopes = [{ pattern: 'unused/', kind: 'test' }];
  json(file, x.policy);
  const policyRevision = commit(dir);
  Object.assign(x.binding, pins(file), { checkerRevision: pinned, policyRevision });
  Object.assign(x.profile, { checkerRevision: pinned, policyRevision, paths: [] });
  x.profile.environments[0].id = x.profile.operations[0].environment = 'ubuntu-node22';
  json(join(dir, '.neutrality/binding.json'), x.binding);
  json(join(dir, '.neutrality/profile.json'), x.profile);
  const base = commit(dir);
  const { done, report } = execute(dir, base, base);
  assert.equal(report.completion, 'complete', done.stdout + report.stage);
});

test('workflow_dispatch falls back to github.sha only on main', () => {
  const baseLine = step.split('\n').find(line => line.includes('BASE_SHA:'));
  assert.ok(baseLine, 'BASE_SHA env mapping missing');
  assert.ok(baseLine.includes("github.event_name == 'workflow_dispatch'"), baseLine);
  assert.ok(baseLine.includes("github.ref == 'refs/heads/main'"), baseLine);
  assert.ok(baseLine.includes('github.sha'), baseLine);
  const { dir, x, pinned } = repository('dispatch-main');
  Object.assign(x.binding, pins(join(dir, '08_Tools/platform-neutrality/policy/pilot-v1.json')),
    { checkerRevision: pinned, policyRevision: pinned });
  Object.assign(x.profile, { checkerRevision: pinned, policyRevision: pinned, paths: [] });
  x.profile.environments[0].id = x.profile.operations[0].environment = 'ubuntu-node22';
  json(join(dir, '.neutrality/binding.json'), x.binding);
  json(join(dir, '.neutrality/profile.json'), x.profile);
  const mainSha = commit(dir);
  const { done, report } = execute(dir, mainSha, mainSha);
  assert.equal(done.status, 0, done.stderr);
  assert.deepEqual([report.completion, report.mode], ['complete', 'report-only']);
  const nonMain = execute(dir, '', mainSha);
  assert.deepEqual([nonMain.report.completion, nonMain.report.stage], ['incomplete', 'trust']);
});
