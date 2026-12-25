// Tier A2 invocation verifier: GitHub App webhook on a Cloudflare Worker (tier-a2-invocation-verifier.md §4).
// Reads GitHub metadata and one report as data, then publishes one check run. Never runs candidate code.
import { createHash, createHmac, createSign, timingSafeEqual } from 'node:crypto';
import { parseStrict } from '../source.mjs';
import { resolveTrust } from '../trust.mjs';
import { verifyInvocation } from '../verifier.mjs';

export const CHECK_NAME = 'standards-neutrality';
const API = 'https://api.github.com';
const SHA = /^[0-9a-f]{40}$/;
const MiB = 1024 ** 2;
const LIMITS = { webhook: 5 * MiB, json: 5 * MiB, zip: 2 * MiB, report: 2 * MiB, log: 5 * MiB };
const PINS = ['TARGET_REPOSITORIES', 'TRUST_MANIFEST_REPO', 'TRUST_MANIFEST_REV', 'TRUST_MANIFEST_PATH',
  'EXPECTED_WORKFLOW_REPO', 'EXPECTED_WORKFLOW_PATH', 'EXPECTED_WORKFLOW_SHAS', 'EXPECTED_JOB_NAME'];
const ACTIONS = {
  workflow_run: ['completed'],
  pull_request: ['opened', 'synchronize', 'reopened'],
  check_suite: ['rerequested'],
  check_run: ['rerequested'],
};

const need = (ok, reason) => { if (!ok) throw new Error(reason); };
const list = value => String(value ?? '').split(',').map(v => v.trim()).filter(Boolean);

export function configured(env) {
  const shas = list(env.EXPECTED_WORKFLOW_SHAS); // The current revision and, during a rotation, the previous one.
  return PINS.every(k => env[k]) && SHA.test(env.TRUST_MANIFEST_REV)
    && shas.length >= 1 && shas.length <= 2 && shas.every(s => SHA.test(s)) && list(env.TARGET_REPOSITORIES).length > 0
    && Boolean(env.GITHUB_APP_PRIVATE_KEY && env.GITHUB_WEBHOOK_SECRET && env.VERIFIER);
}

export function validSignature(secret, body, header) {
  const expected = Buffer.from('sha256=' + createHmac('sha256', secret).update(body).digest('hex'));
  const actual = Buffer.from(String(header ?? ''));
  return actual.length === expected.length && timingSafeEqual(actual, expected);
}

async function bounded(stream, limit) {
  need(stream, 'empty');
  const chunks = [];
  let size = 0;
  for await (const chunk of stream) {
    size += chunk.byteLength;
    need(size <= limit, 'oversize');
    chunks.push(chunk);
  }
  return Buffer.concat(chunks);
}

// Accepts exactly one stored or deflated entry named report.json.
export async function readReportZip(zip) {
  const end = zip.lastIndexOf(Buffer.from([0x50, 0x4b, 5, 6]));
  need(end >= 0 && end + 22 <= zip.length && zip.readUInt16LE(end + 10) === 1, 'zip');
  const dir = zip.readUInt32LE(end + 16);
  need(dir + 46 <= zip.length && zip.readUInt32LE(dir) === 0x02014b50, 'zip');
  const method = zip.readUInt16LE(dir + 10);
  const packed = zip.readUInt32LE(dir + 20);
  const nameLength = zip.readUInt16LE(dir + 28);
  need(zip.toString('utf8', dir + 46, dir + 46 + nameLength) === 'report.json', 'zip');
  const local = zip.readUInt32LE(dir + 42);
  need(local + 30 <= zip.length && zip.readUInt32LE(local) === 0x04034b50, 'zip');
  const start = local + 30 + zip.readUInt16LE(local + 26) + zip.readUInt16LE(local + 28);
  need(start + packed <= zip.length && (method === 0 || method === 8), 'zip');
  const source = new Blob([zip.subarray(start, start + packed)]).stream();
  const bytes = await bounded(method === 8 ? source.pipeThrough(new DecompressionStream('deflate-raw')) : source, LIMITS.report);
  return parseStrict(new TextDecoder('utf-8', { fatal: true }).decode(bytes));
}

// The runner prints "Uses:" for a reusable-workflow job before the job name, the inputs and any step.
// Only the first such line counts, so later output controlled by a pull request cannot stand in for it.
export function readJobLog(text, artifactName) {
  const lines = text.replace(/^\uFEFF/, '').split(/\r?\n/).map(l => l.replace(/^\d{4}-\d\d-\d\dT[\d:.]+Z /, ''));
  const stop = lines.findIndex(l => l.startsWith('Complete job name: ') || l.startsWith('##[group] Inputs'));
  const uses = lines.slice(0, Math.max(stop, 0)).find(l => l.startsWith('Uses: '));
  const m = /^Uses: ([^/\s]+\/[^/\s]+)\/([^@\s]+)@(?:\S+ \(([0-9a-f]{40})\)|([0-9a-f]{40}))$/.exec(uses ?? '');
  const prefix = `Artifact ${artifactName} has been successfully uploaded!`;
  const uploads = lines.filter(l => l.startsWith(prefix)).map(l => /Artifact ID is (\d+)$/.exec(l)?.[1]);
  const digests = lines.map(l => /^SHA256 digest of uploaded artifact(?: zip)? is ([0-9a-f]{64})$/.exec(l)?.[1]).filter(Boolean);
  return {
    workflow: m && { repository: m[1].toLowerCase(), path: m[2], revision: m[3] ?? m[4] },
    artifactId: uploads.length === 1 && uploads[0] ? Number(uploads[0]) : null,
    digest: digests.length === 1 ? digests[0] : null,
  };
}

function pem(value) { // Pasting can lose the line breaks of a PEM file.
  const m = /-----BEGIN ((?:RSA )?PRIVATE KEY)-----([\s\S]+?)-----END \1-----/.exec(value.replace(/\\n/g, '\n'));
  need(m, 'key');
  return `-----BEGIN ${m[1]}-----\n${m[2].replace(/\s+/g, '').match(/.{1,64}/g).join('\n')}\n-----END ${m[1]}-----\n`;
}

export function appJwt(appId, key, now = Math.floor(Date.now() / 1000)) {
  const part = v => Buffer.from(JSON.stringify(v)).toString('base64url');
  const body = `${part({ alg: 'RS256', typ: 'JWT' })}.${part({ iat: now - 60, exp: now + 540, iss: String(appId) })}`;
  return `${body}.${createSign('RSA-SHA256').update(body).sign(pem(key), 'base64url')}`;
}

function client(token, fetcher) {
  const headers = { accept: 'application/vnd.github+json', authorization: `Bearer ${token}`,
    'user-agent': CHECK_NAME, 'x-github-api-version': '2022-11-28' };
  const send = async (path, init = {}) => {
    const res = await fetcher(API + path, { redirect: 'manual', ...init, headers: { ...headers, ...init.headers } });
    need(res.status < 400, `github ${res.status}`);
    return res;
  };
  return {
    json: async (path, init) => JSON.parse((await bounded((await send(path, init)).body, LIMITS.json)).toString()),
    raw: async path => (await bounded((await send(path, { headers: { accept: 'application/vnd.github.raw+json' } })).body, LIMITS.json)).toString(),
    download: async (path, limit) => { // The signed storage URL must not receive the token.
      const res = await send(path);
      if (res.status < 300) return bounded(res.body, limit);
      const url = new URL(res.headers.get('location'));
      need(url.protocol === 'https:', 'redirect');
      const file = await fetcher(url.href, { redirect: 'manual' }); // Workers reject 'error'. A redirect fails the next line.
      need(file.status === 200, `download ${file.status}`);
      return bounded(file.body, limit);
    },
  };
}

const RUN_STATES = ['queued', 'in_progress', 'completed'];
const ENDS = ['success', 'failure', 'cancelled', 'timed_out', 'neutral', 'skipped', 'action_required'];
const state = v => (RUN_STATES.includes(v) ? v : 'queued');
const ending = v => (ENDS.includes(v) ? v : v ? 'failure' : 'none');

function referenced(run) {
  return (run.referenced_workflows ?? []).flatMap(w => {
    const m = /^([^/]+\/[^/]+)\/([^@]+)@/.exec(w.path ?? '');
    return m && SHA.test(w.sha ?? '') ? [{ repository: m[1], path: m[2], sha: w.sha }] : [];
  });
}

// In enforcing mode a blocked scan fails its own job, so the verifier rejects it at "execution" and looks no
// further. Ask again as if the job had passed, only to explain the result. The conclusion never comes from here.
function explain(input, result) {
  if (result.mode !== 'enforcing' || result.failedStage !== 'execution' || !input.report) return result;
  const { invocation: i } = input, conclusion = 'success';
  const detail = verifyInvocation({ ...input, invocation: { ...i, workflowRun: { ...i.workflowRun, conclusion }, checkJob: { ...i.checkJob, conclusion } } });
  return ['findings', 'coverage'].includes(detail.failedStage) ? detail : result;
}

export async function evaluate(env, gh, repository, subject) {
  const accepted = list(env.EXPECTED_WORKFLOW_SHAS);
  const expected = { repository: env.EXPECTED_WORKFLOW_REPO.toLowerCase(), path: env.EXPECTED_WORKFLOW_PATH,
    revision: accepted[0], jobName: env.EXPECTED_JOB_NAME };
  let binding = null;
  const notes = [];
  try {
    const path = env.TRUST_MANIFEST_PATH.split('/').map(encodeURIComponent).join('/');
    const text = await gh.raw(`/repos/${env.TRUST_MANIFEST_REPO}/contents/${path}?ref=${env.TRUST_MANIFEST_REV}`);
    binding = resolveTrust(parseStrict(text), repository).binding;
  } catch (e) { notes.push(`manifest: ${e.message}`); }
  if (!binding) return { result: verifyInvocation({ binding, invocation: { subject } }), notes };

  let invocation = { subject }, report = null, evidence = {};
  try {
    const found = await gh.json(`/repos/${repository}/actions/runs?head_sha=${subject}&event=pull_request&per_page=100`);
    const runs = found.workflow_runs.filter(r => r.head_sha === subject && r.event === 'pull_request');
    const trusts = r => referenced(r).some(w => w.repository.toLowerCase() === expected.repository
      && w.path === expected.path && accepted.includes(w.sha));
    const newest = rows => rows.toSorted((a, b) => b.id - a.id)[0];
    const run = newest(runs.filter(trusts));
    if (run ? run.status !== 'completed' : !runs.length || runs.some(r => r.status !== 'completed')) return { pending: true };

    // Without a trusted run, describe one that names some reusable workflow, else the newest.
    const seen = run ?? newest(runs.filter(r => referenced(r).length)) ?? newest(runs);
    evidence = { runId: seen.id, attempt: seen.run_attempt, url: seen.html_url };
    invocation = {
      schemaVersion: 1, subject, expectedWorkflow: expected,
      workflowRun: { id: seen.id, repository: seen.repository.full_name, headSha: seen.head_sha,
        status: state(seen.status), conclusion: ending(seen.conclusion), referencedWorkflows: referenced(seen) },
      checkJob: { name: 'missing', status: 'completed', conclusion: 'none' },
    };
    if (run) {
      const { jobs, total_count: total } = await gh.json(`/repos/${repository}/actions/runs/${run.id}/attempts/${run.run_attempt}/jobs?per_page=100`);
      need(total === jobs.length, 'too many jobs');
      const matching = jobs.filter(j => j.name.split(' / ').at(-1) === expected.jobName && j.name.includes(' / '));
      if (matching.length !== 1) notes.push(`job: ${matching.length} jobs named "${expected.jobName}"`);
      else {
        const [job] = matching;
        evidence = { ...evidence, jobId: job.id, jobAttempt: job.run_attempt };
        const name = `neutrality-report-${subject}`;
        const log = readJobLog((await gh.download(`/repos/${repository}/actions/jobs/${job.id}/logs`, LIMITS.log)).toString(), name);
        const called = log.workflow;
        if (!called || called.repository !== expected.repository || called.path !== expected.path || !accepted.includes(called.revision)) {
          notes.push('job: not started from the pinned workflow');
        } else {
          // The verifier still needs this exact revision among the run's referenced workflows.
          expected.revision = called.revision;
          invocation.checkJob = { name: expected.jobName, status: state(job.status), conclusion: ending(job.conclusion) };
          need(log.artifactId && log.digest, 'report: no single upload in the job log');
          const artifact = await gh.json(`/repos/${repository}/actions/artifacts/${log.artifactId}`);
          need(artifact.name === name && !artifact.expired && artifact.workflow_run?.id === run.id
            && artifact.workflow_run.head_sha === subject && artifact.digest === `sha256:${log.digest}`, 'report: artifact mismatch');
          const zip = await gh.download(`/repos/${repository}/actions/artifacts/${artifact.id}/zip`, LIMITS.zip);
          need(createHash('sha256').update(zip).digest('hex') === log.digest, 'report: digest mismatch');
          report = await readReportZip(zip);
          evidence = { ...evidence, artifactId: artifact.id, reportSubject: report?.subject };
        }
      }
    }
  } catch (e) { report = null; notes.push(e.message); }
  const result = verifyInvocation({ binding, invocation, report });
  return { result, detail: explain({ binding, invocation, report }, result), report, evidence, notes };
}

const CAUSES = { __proto__: null,
  waiver: 'a waiver is missing, invalid or expired',
  coverage: 'a tracked file could not be read or was not covered',
  profile: 'the neutrality profile is missing, invalid or does not match the pinned revisions',
};

export function checkPayload(subject, outcome) {
  const base = { name: CHECK_NAME, head_sha: subject };
  if (outcome.pending) return { ...base, status: 'in_progress', output: { title: 'Waiting for the pull request runs', summary: `Subject \`${subject}\`.` } };
  const { result, detail = result, report, evidence = {}, notes } = outcome;
  const line = (label, v) => (v === undefined || v === null ? [] : [`- ${label}: \`${String(v).replace(/[`\r\n]/g, ' ').slice(0, 200)}\``]);
  const good = result.verdict === 'verified';
  const blocking = detail.openBlockingCount;
  // The verifier reaches stage "coverage" only after the report passed its schema and matched the binding.
  const stopped = detail.failedStage === 'coverage' && report.completion === 'incomplete' ? report.stage : null;
  const rejected = detail.failedStage === 'findings' && blocking > 0; // Enforcing mode only.
  const open = good || rejected ? report.findings.filter(f => f.severity === 'blocking' && f.disposition === 'open') : [];
  const total = good || rejected ? `${report.findings.length} finding(s)` : '';
  return { ...base, status: 'completed', conclusion: result.conclusion,
    external_id: [evidence.runId, evidence.attempt, evidence.jobId].filter(Boolean).join('.') || subject,
    ...(evidence.url ? { details_url: evidence.url } : {}),
    output: {
      title: good || rejected ? (blocking ? `${blocking} blocking finding(s) open, ${total} in all (${result.mode})` : `Scan verified, none blocking, ${total} (${result.mode})`)
        : stopped ? `Scan incomplete: stopped at ${stopped}` : `${result.verdict} at stage ${result.failedStage}`,
      summary: [good ? 'The pinned workflow ran on this commit and its report is complete. Open findings can remain.'
        : rejected ? 'The scan is complete, and its open blocking findings stop this commit.'
          : stopped ? `The pinned workflow ran on this commit, but its scan did not finish${CAUSES[stopped] ? `: ${CAUSES[stopped]}` : ''}.`
            : result.failedStage === 'execution' ? 'The scan job or its workflow run did not finish successfully on this commit.'
              : 'The evidence for this commit is missing or invalid.',
        ...(blocking && result.mode === 'report-only' ? ['', '**Blocking findings do not stop a merge in report-only mode. They would in enforcing mode.**'] : []),
        '', ...line('Subject', subject), ...line('Mode', result.mode), ...line('Verdict', result.verdict), ...line('Failed stage', result.failedStage),
        ...line('Scan stopped at', stopped),
        ...line('Workflow run', evidence.runId), ...line('Run attempt', evidence.attempt), ...line('Job', evidence.jobId),
        ...line('Job attempt', evidence.jobAttempt), ...line('Artifact', evidence.artifactId), ...line('Report subject', evidence.reportSubject),
        ...line('Paths scanned', report && `${report.scannedCount} of ${report.tracked}`), ...line('Open blocking findings', blocking),
        ...open.slice(0, 10).flatMap(f => line('Blocking', `${f.rule} in ${f.path}, line ${f.line}`)), ...line('More blocking findings', open.length > 10 ? open.length - 10 : null),
        ...notes.flatMap(n => line('Note', n))].join('\n'),
    } };
}

export async function verifySubject(env, { appId, installationId, repository, subject }, fetcher = (...a) => fetch(...a)) {
  const app = client(appJwt(appId, env.GITHUB_APP_PRIVATE_KEY), fetcher);
  const { token } = await app.json(`/app/installations/${installationId}/access_tokens`, { method: 'POST',
    body: JSON.stringify({ repositories: [repository.split('/')[1]], permissions: { actions: 'read', checks: 'write', contents: 'read' } }) });
  const gh = client(token, fetcher);
  const payload = checkPayload(subject, await evaluate(env, gh, repository, subject));
  const found = await gh.json(`/repos/${repository}/commits/${subject}/check-runs?check_name=${CHECK_NAME}&app_id=${appId}&filter=latest`);
  const open = found.check_runs.find(c => c.status !== 'completed' && String(c.app?.id) === String(appId));
  if (open) {
    const { head_sha: _, ...patch } = payload;
    return gh.json(`/repos/${repository}/check-runs/${open.id}`, { method: 'PATCH', body: JSON.stringify(patch) });
  }
  return gh.json(`/repos/${repository}/check-runs`, { method: 'POST', body: JSON.stringify(payload) });
}

export function route(env, event, body) {
  if (!Object.hasOwn(ACTIONS, event) || !ACTIONS[event].includes(body.action)) return null;
  const repository = body.repository?.full_name;
  if (!list(env.TARGET_REPOSITORIES).some(r => r.toLowerCase() === String(repository).toLowerCase())) return null;
  if (event === 'workflow_run' && body.workflow_run.event !== 'pull_request') return null;
  if (event === 'check_run' && body.check_run.name !== CHECK_NAME) return null;
  const subject = event === 'pull_request' ? body.pull_request.head.sha : body[event].head_sha;
  return SHA.test(subject ?? '') && Number.isSafeInteger(body.installation?.id)
    ? { repository, subject, installationId: body.installation.id } : null;
}

// Verifying a report needs more CPU time than Workers Free allows a Worker, but not a Durable Object (#388).
// One object handles one commit and runs its jobs in order, so an older result cannot replace a newer one.
export class Verifier {
  constructor(ctx, env) {
    this.env = env;
    this.last = Promise.resolve();
  }

  async fetch(request) {
    const job = await request.json();
    const run = this.last.then(() => verifySubject(this.env, job));
    this.last = run.catch(() => {});
    try {
      const c = await run;
      console.log(`check ${c.id} ${c.status} ${c.conclusion} ${job.subject}`);
      return reply(200, 'published');
    } catch (e) {
      console.error(`no check published for ${job.subject}: ${e.message}`);
      return reply(502, 'not published');
    }
  }
}

const reply = (status, text) => new Response(text + '\n', { status, headers: { 'content-type': 'text/plain; charset=utf-8' } });

export default {
  async fetch(request, env, ctx) {
    if (request.method !== 'POST' || new URL(request.url).pathname !== '/webhook') return reply(404, 'not found');
    if (!configured(env)) return reply(503, 'not configured');
    let body;
    try { body = await bounded(request.body, LIMITS.webhook); } catch { return reply(413, 'rejected'); }
    if (!validSignature(env.GITHUB_WEBHOOK_SECRET, body, request.headers.get('x-hub-signature-256'))) return reply(401, 'bad signature');
    let job;
    try { job = route(env, request.headers.get('x-github-event'), JSON.parse(body.toString())); } catch { return reply(400, 'bad payload'); }
    // GitHub sets this header to the App ID. A wrong value only makes the App token request fail.
    const appId = request.headers.get('x-github-hook-installation-target-id');
    if (!job || !/^\d+$/.test(appId ?? '')) return reply(202, 'ignored');
    const verifier = env.VERIFIER.get(env.VERIFIER.idFromName(`${job.repository.toLowerCase()}@${job.subject}`));
    ctx.waitUntil(verifier.fetch('https://verifier/', { method: 'POST', body: JSON.stringify({ ...job, appId }) })
      .catch(e => console.error(`verifier unavailable for ${job.subject}: ${e.message}`)));
    return reply(202, 'accepted');
  },
};
