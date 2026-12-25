import test, { after } from 'node:test';
import assert from 'node:assert/strict';
import { createHash, createHmac, createVerify, generateKeyPairSync } from 'node:crypto';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { deflateRawSync } from 'node:zlib';
import worker, { Verifier, appJwt, checkPayload, readJobLog, readReportZip, validSignature, verifySubject } from './worker/a2-worker.mjs';
import { build } from './worker/a2-worker-build.mjs';
import { supervise } from './checker.mjs';
import { fixture, pairs } from './fixture.mjs';

const { privateKey, publicKey } = generateKeyPairSync('rsa', { modulusLength: 2048,
  privateKeyEncoding: { type: 'pkcs1', format: 'pem' }, publicKeyEncoding: { type: 'spki', format: 'pem' } });
const REPO = 'Example/fixture', WF = '.github/workflows/neutrality-verify.yml', PIN = '1'.repeat(40), SUBJECT = 'c'.repeat(40);
const env = { TARGET_REPOSITORIES: `Example/second, ${REPO}`, TRUST_MANIFEST_REPO: 'Example/library', TRUST_MANIFEST_REV: '2'.repeat(40),
  TRUST_MANIFEST_PATH: 'tools/trust-manifest.json', EXPECTED_WORKFLOW_REPO: 'Example/.github', EXPECTED_WORKFLOW_PATH: WF,
  EXPECTED_WORKFLOW_SHAS: PIN, EXPECTED_JOB_NAME: 'neutrality', GITHUB_APP_PRIVATE_KEY: privateKey, GITHUB_WEBHOOK_SECRET: 'synthetic' };
// A Durable Object namespace double: one object per name.
const namespace = vars => {
  const objects = new Map();
  return { objects, idFromName: name => name, get: name => {
    if (!objects.has(name)) objects.set(name, new Verifier({}, vars));
    return { fetch: (url, init) => objects.get(name).fetch(new Request(url, init)) };
  } };
};
env.VERIFIER = namespace(env);
const NAME = `neutrality-report-${SUBJECT}`;
const sha256 = b => createHash('sha256').update(b).digest('hex');

function zip(text, name = 'report.json') {
  const data = deflateRawSync(Buffer.from(text)), n = Buffer.from(name);
  const local = Buffer.alloc(30), dir = Buffer.alloc(46), end = Buffer.alloc(22);
  local.writeUInt32LE(0x04034b50, 0); local.writeUInt16LE(8, 8); local.writeUInt16LE(n.length, 26);
  dir.writeUInt32LE(0x02014b50, 0); dir.writeUInt16LE(8, 10); dir.writeUInt32LE(data.length, 20); dir.writeUInt16LE(n.length, 28);
  end.writeUInt32LE(0x06054b50, 0); end.writeUInt16LE(1, 10); end.writeUInt32LE(30 + n.length + data.length, 16);
  return Buffer.concat([local, n, data, dir, n, end]);
}

const jobLog = ({ uses = `Example/.github/${WF}@${PIN} (${PIN})`, digest, id = 9, head = '' }) => '\uFEFF' + [
  ...(head ? [head] : []), 'Prepare all required actions', ...(uses ? [`Uses: ${uses}`] : []), '##[group] Inputs', '  prior: pass', '##[endgroup]',
  'Complete job name: neutrality-rehearsal / neutrality', `SHA256 digest of uploaded artifact is ${digest}`,
  `Artifact ${NAME} has been successfully uploaded! Final size is 1 bytes. Artifact ID is ${id}`,
].map(l => `2026-12-25T04:36:54.8591921Z ${l}`).join('\n');

// A GitHub double. Each case changes one fact of a valid run.
function github(change = {}, sample = pairs[0].control) {
  const x = fixture(sample, change.mode ?? 'report-only', 'pass');
  const report = { ...supervise(x), ...change.report };
  const file = zip(JSON.stringify(report)), digest = sha256(file);
  const manifest = change.manifest ?? { schemaVersion: 1, manifestVersion: 'option-a-v1', governanceRevision: '3'.repeat(40),
    repositories: [{ repository: x.binding.repository, binding: x.binding, policySource: { kind: 'standards-design', path: 'p.json' } }] };
  const run = { id: 42, run_attempt: 2, head_sha: SUBJECT, event: 'pull_request', status: 'completed', conclusion: 'success', html_url: 'https://github.com/run',
    repository: { full_name: REPO }, referenced_workflows: [{ path: `Example/.github/${WF}@${PIN}`, sha: PIN }], ...change.run };
  const other = { ...run, id: 43, referenced_workflows: [], ...change.other };
  const job = { id: 7, name: 'neutrality-rehearsal / neutrality', run_attempt: 2, status: 'completed', conclusion: 'success', ...change.job };
  const jobs = change.jobs ?? [{ ...job, id: 6, name: 'verify' }, job];
  const artifact = { id: 9, name: NAME, expired: false, digest: `sha256:${digest}`, workflow_run: { id: 42, head_sha: SUBJECT }, ...change.artifact };
  const calls = [];
  const json = v => new Response(JSON.stringify(v));
  const fetcher = async (url, init = {}) => {
    calls.push({ url, init });
    if (![undefined, 'follow', 'manual'].includes(init.redirect)) throw new TypeError('redirect mode unsupported in Workers');
    const p = url.replace('https://api.github.com', '');
    if (change.fail && p.includes(change.fail)) return new Response('no', { status: 502 });
    if (p.startsWith('https://storage') && change.redirected) return new Response(null, { status: 302, headers: { location: 'https://elsewhere.example/' } });
    if (p.startsWith('https://storage')) return new Response(p.endsWith('log') ? jobLog({ digest, ...change.log }) : change.zip ?? file);
    if (p.endsWith('/access_tokens')) return json({ token: 'synthetic-token' });
    if (p.includes('/contents/')) return new Response(change.manifestText ?? JSON.stringify(manifest));
    if (p.includes('/actions/runs?')) return json({ workflow_runs: change.runs ?? [run, other] });
    if (p.includes('/attempts/2/jobs')) return json({ total_count: jobs.length, jobs });
    if (p.endsWith('/logs')) return new Response(null, { status: 302, headers: { location: 'https://storage.example/log' } });
    if (p.endsWith('/zip')) return new Response(null, { status: 302, headers: { location: 'https://storage.example/zip' } });
    if (p.includes('/actions/artifacts/9')) return json(artifact);
    if (p.includes('/check-runs?')) return json({ check_runs: change.checks ?? [] });
    if (p.includes('/check-runs')) return json({ id: 1, ...JSON.parse(init.body) });
    return new Response('unexpected', { status: 404 });
  };
  return { fetcher, calls };
}

const ask = { appId: '5', installationId: 8, repository: REPO, subject: SUBJECT };
const outcome = async (change, sample, vars = env) => {
  const { fetcher, calls } = github(change, sample);
  return { check: await verifySubject(vars, ask, fetcher), calls };
};

test('valid evidence publishes success on the exact head and names the run, attempt and report subject', async () => {
  const { check, calls } = await outcome();
  assert.deepEqual([check.name, check.head_sha, check.status, check.conclusion, check.external_id],
    ['standards-neutrality', SUBJECT, 'completed', 'success', '42.2.7']);
  for (const text of ['Run attempt: `2`', `Report subject: \`${SUBJECT}\``, 'Paths scanned: `1 of 1`']) assert.ok(check.output.summary.includes(text), text);
  const scope = JSON.parse(calls[0].init.body);
  assert.deepEqual(scope, { repositories: ['fixture'], permissions: { actions: 'read', checks: 'write', contents: 'read' } });
  for (const c of calls.filter(c => c.url.startsWith('https://storage'))) assert.equal(c.init.headers, undefined, 'no token to storage');
});

test('an open blocking finding is counted without changing the report-only conclusion', async () => {
  const { check } = await outcome({}, pairs[0].sample);
  assert.equal(check.conclusion, 'success');
  assert.ok(check.output.summary.includes('Open blocking findings: `1`'));
  assert.match(check.output.title, /^1 blocking finding\(s\) open, \d+ finding\(s\) in all \(report-only\)$/);
  assert.match(check.output.summary, /- Blocking: `mandatory-host in demo\/tool\.txt, line \d+`/);
  assert.ok(check.output.summary.includes('They would in enforcing mode'));
  assert.equal((await outcome()).check.output.title, 'Scan verified, none blocking, 0 finding(s) (report-only)');
});

test('a rotation accepts the current and the previous workflow revision, each only for its own job', async () => {
  const OLD = '5'.repeat(40), both = { ...env, EXPECTED_WORKFLOW_SHAS: `${PIN},${OLD}` };
  const old = { run: { referenced_workflows: [{ path: `Example/.github/${WF}@${OLD}`, sha: OLD }] }, log: { uses: `Example/.github/${WF}@${OLD}` } };
  assert.equal((await outcome({}, undefined, both)).check.conclusion, 'success');
  assert.equal((await outcome(old, undefined, both)).check.conclusion, 'success');
  assert.equal((await outcome(old)).check.output.title, 'incomplete at stage provenance');
  const crossed = await outcome({ log: old.log }, undefined, both);
  assert.equal(crossed.check.output.title, 'incomplete at stage provenance');
});

const bad = {
  'invocation removed': [{ run: { referenced_workflows: [] } }, 'provenance'],
  'another workflow revision': [{ run: { referenced_workflows: [{ path: `Example/.github/${WF}@x`, sha: '4'.repeat(40) }] } }, 'provenance'],
  'same path in another repository': [{ run: { referenced_workflows: [{ path: `Evil/.github/${WF}@${PIN}`, sha: PIN }] } }, 'provenance'],
  'trusted job skipped': [{ jobs: [{ id: 6, name: 'neutrality-rehearsal', status: 'completed', conclusion: 'skipped' }] }, 'execution'],
  'two jobs with the trusted name': [{ jobs: [7, 8].map(id => ({ id, name: 'x / neutrality', status: 'completed', conclusion: 'success' })) }, 'execution'],
  'look-alike job without the pinned workflow': [{ log: { uses: null } }, 'execution'],
  'look-alike job from another workflow': [{ log: { uses: `Example/fixture/.github/workflows/fake.yml@refs/heads/x (${PIN})` } }, 'execution'],
  'artifact replaced after upload': [{ artifact: { digest: `sha256:${'0'.repeat(64)}` } }, 'report'],
  'artifact from another run': [{ artifact: { workflow_run: { id: 41, head_sha: SUBJECT } } }, 'report'],
  'storage redirects elsewhere': [{ redirected: true }, 'execution'],
  'expired artifact': [{ artifact: { expired: true } }, 'report'],
  'downloaded bytes differ': [{ zip: zip('{}') }, 'report'],
  'report for another commit': [{ report: { subject: 'e'.repeat(40) } }, 'report'],
  'report in another mode': [{ report: { mode: 'enforcing' } }, 'report'],
  'incomplete coverage': [{ report: { missingCount: 1 } }, 'coverage'],
  'job API unavailable': [{ fail: '/jobs' }, 'execution'],
  'artifact API unavailable': [{ fail: '/artifacts' }, 'report'],
};
for (const [name, [change, stage]] of Object.entries(bad)) {
  test(`report-only is neutral: ${name}`, async () => {
    const { check } = await outcome(change);
    assert.equal(check.conclusion, 'neutral');
    assert.equal(check.output.title, `incomplete at stage ${stage}`);
  });
}

test('in enforcing mode an open blocking finding is a clear failure', () => {
  const finding = { rule: 'fixed-path', path: 'a.sh', line: 2, severity: 'blocking', disposition: 'open' };
  const p = checkPayload(SUBJECT, { notes: [], report: { findings: Array(12).fill(finding), scannedCount: 1, tracked: 1 },
    result: { verdict: 'rejected', conclusion: 'failure', mode: 'enforcing', failedStage: 'findings', openBlockingCount: 12 } });
  assert.deepEqual([p.conclusion, p.output.title], ['failure', '12 blocking finding(s) open, 12 finding(s) in all (enforcing)']);
  assert.ok(p.output.summary.startsWith('The scan is complete, and its open blocking findings stop this commit.'));
  assert.equal(p.output.summary.split('- Blocking: `fixed-path in a.sh, line 2`').length - 1, 10);
  assert.ok(p.output.summary.includes('More blocking findings: `2`') && !p.output.summary.includes('report-only mode'));
});

test('enforcing mode passes only a clean, successful run, and explains why a failed job was blocked', async () => {
  const failed = { mode: 'enforcing', run: { conclusion: 'failure' }, job: { conclusion: 'failure' } };
  const show = async (change, sample) => { const { check } = await outcome(change, sample); return [check.conclusion, check.output.title]; };
  assert.deepEqual(await show({ mode: 'enforcing' }), ['success', 'Scan verified, none blocking, 0 finding(s) (enforcing)']);
  assert.deepEqual(await show(failed, pairs[0].sample), ['failure', '1 blocking finding(s) open, 1 finding(s) in all (enforcing)']);
  assert.deepEqual(await show({ ...failed, report: { completion: 'incomplete', stage: 'waiver' } }), ['failure', 'Scan incomplete: stopped at waiver']);
  // A clean report never rescues a failed job or a cancelled run.
  assert.deepEqual(await show(failed), ['failure', 'rejected at stage execution']);
  assert.deepEqual(await show({ mode: 'enforcing', run: { conclusion: 'cancelled' } }), ['failure', 'rejected at stage execution']);
  assert.deepEqual(await show({ mode: 'enforcing', run: { referenced_workflows: [] } }), ['failure', 'rejected at stage provenance']);
  assert.deepEqual(await show({ mode: 'enforcing', artifact: { expired: true } }), ['failure', 'rejected at stage report']);
});

test('an incomplete scan names the stage it stopped at, and only known stages get an explanation', async () => {
  const stop = stage => outcome({ report: { completion: 'incomplete', stage } });
  const waiver = (await stop('waiver')).check;
  assert.deepEqual([waiver.conclusion, waiver.output.title], ['neutral', 'Scan incomplete: stopped at waiver']);
  assert.ok(waiver.output.summary.includes('a waiver is missing, invalid or expired'));
  assert.ok(waiver.output.summary.includes('Scan stopped at: `waiver`'));
  const other = (await stop('constructor')).check;
  assert.equal(other.output.title, 'Scan incomplete: stopped at constructor');
  assert.ok(other.output.summary.startsWith('The pinned workflow ran on this commit, but its scan did not finish.'));
});

test('an unavailable, duplicated or unenrolled manifest is a trust failure', async () => {
  for (const change of [{ fail: '/contents/' }, { manifestText: '{"schemaVersion":1,"schemaVersion":1}' }, { manifest: {} }]) {
    const { check } = await outcome(change);
    assert.deepEqual([check.conclusion, check.output.title], ['failure', 'untrusted at stage trust']);
  }
});

test('unfinished runs stay pending, and a later result completes the same check', async () => {
  for (const change of [{ run: { status: 'in_progress' } }, { runs: [] }, { run: { referenced_workflows: [] }, other: { status: 'queued' } }]) {
    assert.equal((await outcome(change)).check.status, 'in_progress');
  }
  const { calls } = await outcome({ checks: [{ id: 3, status: 'in_progress', app: { id: 5 } }] });
  assert.deepEqual([calls.at(-1).init.method, calls.at(-1).url.endsWith('/check-runs/3')], ['PATCH', true]);
});

test('no check is published when the App token is refused', async () => {
  const { fetcher, calls } = github({ fail: 'access_tokens' });
  await assert.rejects(verifySubject(env, ask, fetcher));
  assert.equal(calls.length, 1);
});

test('only the first Uses line before the job name is trusted', () => {
  const read = o => readJobLog(jobLog({ digest: 'a'.repeat(64), ...o }), NAME);
  assert.equal(read({}).workflow.revision, PIN);
  assert.equal(read({ uses: `Example/.github/${WF}@${PIN}` }).workflow.revision, PIN);
  assert.equal(read({ uses: null, head: 'Download action' }).workflow, null);
  assert.equal(readJobLog(`Complete job name: x\nUses: Example/.github/${WF}@${PIN}`, NAME).workflow, null);
  assert.equal(readJobLog(`Uses: Evil/x/${WF}@${PIN}\nUses: Example/.github/${WF}@${PIN}\nComplete job name: x`, NAME).workflow.repository, 'evil/x');
  const line = `Artifact ${NAME} has been successfully uploaded! Artifact ID is 9`;
  assert.equal(readJobLog(`${line}\n${line}`, NAME).artifactId, null);
});

test('report archives are bounded and hold one report.json with unique keys', async () => {
  assert.deepEqual(await readReportZip(zip('{"a":1}')), { a: 1 });
  for (const file of [zip('{}', 'other.json'), zip('{"a":1,"a":2}'), zip(' '.repeat(3 * 1024 ** 2)), Buffer.from('nope'), zip('{}').subarray(0, 40)]) {
    await assert.rejects(readReportZip(file));
  }
});

test('the App token request is signed, even if pasting removed the line breaks of the key', () => {
  for (const key of [privateKey, privateKey.replace(/\n/g, ' '), privateKey.replace(/\n/g, '\\n')]) {
    const [h, p, s] = appJwt('5', key, 1000).split('.');
    assert.ok(createVerify('RSA-SHA256').update(`${h}.${p}`).verify(publicKey, s, 'base64url'));
    assert.deepEqual(JSON.parse(Buffer.from(p, 'base64url')), { iat: 940, exp: 1540, iss: '5' });
  }
});

test('the webhook refuses unsigned, unconfigured and irrelevant deliveries', async () => {
  const send = async (body, { vars = env, secret = 'synthetic', event = 'pull_request', path = '/webhook' } = {}) => {
    const text = JSON.stringify(body), waits = [];
    const signature = 'sha256=' + createHmac('sha256', secret).update(text).digest('hex');
    const res = await worker.fetch(new Request('https://w.example' + path, { method: 'POST', body: text,
      headers: { 'x-hub-signature-256': signature, 'x-github-event': event, 'x-github-hook-installation-target-id': '5' } }),
    vars, { waitUntil: p => waits.push(p) });
    return [res.status, waits.length];
  };
  const body = { action: 'opened', repository: { full_name: REPO }, installation: { id: 8 }, pull_request: { head: { sha: SUBJECT } } };
  const real = globalThis.fetch;
  globalThis.fetch = async () => new Response('offline', { status: 500 });
  try {
    assert.deepEqual(await send(body), [202, 1]);
    assert.deepEqual(await send(body, { secret: 'wrong' }), [401, 0]);
    assert.deepEqual(await send(body, { path: '/' }), [404, 0]);
    assert.deepEqual(await send(body, { vars: { ...env, EXPECTED_WORKFLOW_SHAS: '' } }), [503, 0]);
    for (const shas of ['main', `${PIN},main`, [PIN, '5'.repeat(40), '6'.repeat(40)].join()]) {
      assert.deepEqual(await send(body, { vars: { ...env, EXPECTED_WORKFLOW_SHAS: shas } }), [503, 0], shas);
    }
    assert.deepEqual(await send({ ...body, repository: { full_name: 'Example/second' } }), [202, 1]);
    assert.deepEqual(await send(body, { vars: { ...env, VERIFIER: undefined } }), [503, 0]);
    assert.deepEqual([...env.VERIFIER.objects.keys()], [`example/fixture@${SUBJECT}`, `example/second@${SUBJECT}`]);
    assert.deepEqual(await send({ ...body, action: 'closed' }), [202, 0]);
    assert.deepEqual(await send({ ...body, repository: { full_name: 'Example/other' } }), [202, 0]);
    assert.deepEqual(await send({ action: 'completed', repository: body.repository, installation: { id: 8 },
      workflow_run: { event: 'push', head_sha: SUBJECT } }, { event: 'workflow_run' }), [202, 0]);
  } finally { globalThis.fetch = real; }
  assert.equal(validSignature('s', Buffer.from('x'), null), false);
});

test('jobs for one commit run in order, and a failed job does not stop the next', async () => {
  const real = globalThis.fetch, log = [];
  const { fetcher } = github();
  let first = true;
  globalThis.fetch = async (url, init) => {
    if (url.endsWith('/access_tokens')) {
      log.push('start');
      if (first) { first = false; await new Promise(r => setTimeout(r, 20)); log.push('failed'); return new Response('no', { status: 502 }); }
    }
    const res = await fetcher(url, init);
    if (init?.method === 'POST' && url.endsWith('/check-runs')) log.push('published');
    return res;
  };
  try {
    const verifier = new Verifier({}, env);
    const post = () => verifier.fetch(new Request('https://verifier/', { method: 'POST', body: JSON.stringify(ask) }));
    const results = await Promise.all([post(), post(), post()]);
    assert.deepEqual(results.map(r => r.status), [502, 200, 200]);
    assert.deepEqual(log, ['start', 'failed', 'start', 'published', 'start', 'published']);
  } finally { globalThis.fetch = real; }
});

test('note text cannot break out of the check summary', () => {
  const p = checkPayload(SUBJECT, { result: { verdict: 'incomplete', conclusion: 'neutral', mode: 'report-only', failedStage: 'report' }, notes: ['a`\n# b'] });
  assert.ok(p.output.summary.endsWith('- Note: `a  # b`'));
});

test('the built modules use no files or processes and give the same result', async () => {
  const out = mkdtempSync(join(tmpdir(), 'pn-a2-'));
  after(() => rmSync(out, { recursive: true, force: true }));
  for (const [name, text] of Object.entries(build())) {
    assert.ok(!/node:(fs|child_process)/.test(text), name);
    writeFileSync(join(out, name), text);
  }
  const entry = await import(pathToFileURL(join(out, 'index.mjs')));
  assert.deepEqual(Object.keys(entry).sort(), ['Verifier', 'default']);
  assert.equal(typeof entry.default.fetch, 'function');
  const built = await import(pathToFileURL(join(out, 'a2-worker.mjs')));
  assert.equal((await built.verifySubject(env, ask, github().fetcher)).conclusion, 'success');
  assert.equal((await built.verifySubject(env, ask, github({ report: { missingCount: 1 } }).fetcher)).conclusion, 'neutral');
});
