import test, { after } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { supervise } from './checker.mjs';
import { digest } from './contracts.mjs';
import { fixture, pairs, path, repository, waiverAuthority } from './fixture.mjs';
import { verifyInvocation } from './verifier.mjs';

const here = fileURLToPath(new URL('.', import.meta.url));
const root = mkdtempSync(join(tmpdir(), 'pn-verify-'));
after(() => rmSync(root, { recursive: true, force: true }));

const WF_REPO = 'irvantri-standards/.github';
const WF_PATH = '.github/workflows/neutrality-verify.yml';
const WF_SHA = '1'.repeat(40);
const JOB_NAME = 'neutrality';

function bundle({ mode = 'report-only', sample = pairs[0].control, waive = false } = {}) {
  const x = fixture(sample, mode, 'pass');
  if (waive) {
    x.profile.waiverRefs.push('W1');
    x.policy.waivers.push({
      id: 'W1', approval: 'REC-A04-999', repository, path,
      operation: 'verify', rule: 'mandatory-host', from: '2026-12-22', through: '2026-12-22',
    });
    x.waiverRecords = [waiverAuthority()];
    x.binding.policyDigest = digest(x.policy);
  }
  const report = supervise(x);
  const invocation = {
    schemaVersion: 1,
    subject: x.run.subject,
    expectedWorkflow: { repository: WF_REPO, path: WF_PATH, revision: WF_SHA, jobName: JOB_NAME },
    workflowRun: {
      id: 42,
      repository: 'Example/Fixture',
      headSha: x.run.subject,
      status: 'completed',
      conclusion: 'success',
      referencedWorkflows: [{ repository: 'Irvantri-Standards/.github', path: WF_PATH, sha: WF_SHA }],
    },
    checkJob: { name: JOB_NAME, status: 'completed', conclusion: 'success' },
  };
  return { binding: x.binding, invocation, report };
}

test('valid clean invocations verify in both report-only and enforcing modes', () => {
  for (const mode of ['report-only', 'enforcing']) {
    const res = verifyInvocation(bundle({ mode }));
    assert.deepEqual([res.verdict, res.conclusion, res.mode, res.failedStage, res.openBlockingCount],
      ['verified', 'success', mode, 'none', 0], mode);
  }
});

test('open blocking finding preserves report-only and rejects enforcing; valid waiver passes enforcing', () => {
  const ro = verifyInvocation(bundle({ mode: 'report-only', sample: pairs[0].sample }));
  assert.deepEqual([ro.verdict, ro.conclusion, ro.failedStage, ro.openBlockingCount],
    ['verified', 'success', 'none', 1]);

  const enf = verifyInvocation(bundle({ mode: 'enforcing', sample: pairs[0].sample }));
  assert.deepEqual([enf.verdict, enf.conclusion, enf.failedStage, enf.openBlockingCount],
    ['rejected', 'failure', 'findings', 1]);

  const waived = verifyInvocation(bundle({ mode: 'enforcing', sample: pairs[0].sample, waive: true }));
  assert.deepEqual([waived.verdict, waived.conclusion, waived.failedStage, waived.openBlockingCount],
    ['verified', 'success', 'none', 0]);
});

test('untrusted or invalid binding always fails closed as failure even when report-only expected', () => {
  for (const binding of [null, {}, { ...bundle().binding, mode: 'other' }, { ...bundle().binding, approval: '' }]) {
    const b = bundle({ mode: 'report-only' });
    b.binding = binding;
    const res = verifyInvocation(b);
    assert.deepEqual([res.verdict, res.conclusion, res.mode, res.failedStage],
      ['untrusted', 'failure', 'unknown', 'trust']);
  }
});

test('attacks 1-4: provenance, subject, and execution failures match trusted mode', () => {
  for (const mode of ['report-only', 'enforcing']) {
    const expected = mode === 'enforcing' ? ['rejected', 'failure'] : ['incomplete', 'neutral'];
    const cases = [
      ['invalid-invocation', b => { b.invocation.extra = true; }, 'invocation'],
      ['deleted-workflow', b => { b.invocation.workflowRun.referencedWorkflows = []; }, 'provenance'],
      ['wrong-workflow-repo', b => { b.invocation.workflowRun.referencedWorkflows[0].repository = 'attacker/.github'; }, 'provenance'],
      ['wrong-workflow-path', b => { b.invocation.workflowRun.referencedWorkflows[0].path = '.github/workflows/fake.yml'; }, 'provenance'],
      ['substituted-workflow-sha', b => { b.invocation.workflowRun.referencedWorkflows[0].sha = '9'.repeat(40); }, 'provenance'],
      ['wrong-run-repo', b => { b.invocation.workflowRun.repository = 'example/other'; }, 'subject'],
      ['wrong-head-sha', b => { b.invocation.workflowRun.headSha = '8'.repeat(40); }, 'subject'],
      ['run-in-progress', b => { b.invocation.workflowRun.status = 'in_progress'; }, 'execution'],
      ['job-in-progress', b => { b.invocation.checkJob.status = 'queued'; }, 'execution'],
      ['wrong-job-name', b => { b.invocation.checkJob.name = 'spoofed'; }, 'execution'],
    ];
    for (const [name, mutate, stage] of cases) {
      const b = bundle({ mode });
      mutate(b);
      const res = verifyInvocation(b);
      assert.deepEqual([res.verdict, res.conclusion, res.failedStage], [...expected, stage], `${mode}:${name}`);
    }
  }
  const skipped = bundle({ mode: 'enforcing' });
  skipped.invocation.checkJob.conclusion = 'skipped';
  assert.deepEqual([verifyInvocation(skipped).verdict, verifyInvocation(skipped).failedStage],
    ['rejected', 'execution']);
});

test('attack 5: missing, tampered, mode-downgraded, and incomplete reports fail closed', () => {
  for (const mode of ['report-only', 'enforcing']) {
    const expected = mode === 'enforcing' ? ['rejected', 'failure'] : ['incomplete', 'neutral'];
    const otherMode = mode === 'enforcing' ? 'report-only' : 'enforcing';
    const cases = [
      ['missing-report', b => { b.report = null; }, 'report'],
      ['malformed-report', b => { b.report = {}; }, 'report'],
      ['mode-mismatch', b => { b.report.mode = otherMode; }, 'report'],
      ['wrong-subject', b => { b.report.subject = '7'.repeat(40); }, 'report'],
      ['wrong-checker-rev', b => { b.report.checkerRevision = '7'.repeat(40); }, 'report'],
      ['wrong-policy-rev', b => { b.report.policyRevision = '7'.repeat(40); }, 'report'],
      ['wrong-checker-digest', b => { b.report.checkerDigest = '7'.repeat(64); }, 'report'],
      ['wrong-policy-digest', b => { b.report.policyDigest = '7'.repeat(64); }, 'report'],
      ['incomplete-scan', b => { b.report.completion = 'incomplete'; }, 'coverage'],
      ['missing-files', b => { b.report.missingCount = 1; }, 'coverage'],
      ['tampered-count', b => { b.report.scannedCount = 0; }, 'coverage'],
      ['wrong-decision', b => { b.report.decision = mode === 'enforcing' ? 'preserve' : 'would-allow'; },
        mode === 'enforcing' ? 'findings' : 'report'],
    ];
    for (const [name, mutate, stage] of cases) {
      const b = bundle({ mode });
      mutate(b);
      const res = verifyInvocation(b);
      assert.deepEqual([res.verdict, res.conclusion, res.failedStage], [...expected, stage], `${mode}:${name}`);
    }
  }
});

test('run.mjs --verify-invocation exits 0 on verified/neutral and 1 on failure', () => {
  const cli = join(here, 'run.mjs');
  const invoke = (name, data) => {
    const file = join(root, name);
    writeFileSync(file, JSON.stringify(data));
    const r = spawnSync(process.execPath, [cli, '--verify-invocation', file], { encoding: 'utf8' });
    return { status: r.status, json: JSON.parse(r.stdout) };
  };

  const ok = invoke('ok.json', bundle({ mode: 'enforcing' }));
  assert.deepEqual([ok.status, ok.json.verdict], [0, 'verified']);

  const neutral = bundle({ mode: 'report-only' });
  neutral.invocation.workflowRun.referencedWorkflows = [];
  const neu = invoke('neutral.json', neutral);
  assert.deepEqual([neu.status, neu.json.conclusion, neu.json.failedStage], [0, 'neutral', 'provenance']);

  const fail = invoke('fail.json', bundle({ mode: 'enforcing', sample: pairs[0].sample }));
  assert.deepEqual([fail.status, fail.json.conclusion, fail.json.failedStage], [1, 'failure', 'findings']);

  const badTrust = bundle({ mode: 'report-only' });
  badTrust.binding = null;
  const unt = invoke('untrusted.json', badTrust);
  assert.deepEqual([unt.status, unt.json.verdict, unt.json.failedStage], [1, 'untrusted', 'trust']);
});
