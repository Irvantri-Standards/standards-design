// Independent supervisor (H01 §5.10.2): a separate process, so a crash or hang cannot erase the receipt.
import { spawnSync } from 'node:child_process';
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { parseArgs } from 'node:util';
import { fileURLToPath } from 'node:url';
import { checkerDigest, digest, validate } from './contracts.mjs';
import { parseStrict } from './source.mjs';
import { resolveTrust } from './trust.mjs';
import { verifyInvocation } from './verifier.mjs';

const cli = fileURLToPath(new URL('cli.mjs', import.meta.url));
const load = file => parseStrict(readFileSync(file, 'utf8'));

export function pins(policyFile) {
  return { checkerDigest, policyDigest: digest(load(policyFile)) };
}

export function run(options, { child = [process.execPath, cli], limitMs = 300_000 } = {}) {
  const out = resolve(options.out);
  const file = join(out, 'report.json');
  mkdirSync(out, { recursive: true });
  rmSync(file, { force: true });
  const receipt = (mode, stage, outcome) => ({ prototype: true, subject: options.subject, mode,
    prior: options.prior, completion: 'incomplete', stage, outcome });
  let binding, report;
  try {
    if (options['trust-manifest']) {
      binding = resolveTrust(load(options['trust-manifest']), options.repository).binding;
    } else {
      binding = load(options.binding);
      validate('binding', binding);
    }
  } catch {
    report = receipt('unknown', 'trust', 'fail');
  }
  if (!report) {
    const args = Object.entries(options).filter(([, v]) => v !== undefined).flatMap(([k, v]) => ['--' + k, v]);
    const done = spawnSync(child[0], [...child.slice(1), ...args], { timeout: limitMs, killSignal: 'SIGKILL', stdio: 'ignore' });
    try {
      if (done.status !== 0) throw new Error('execution');
      report = load(file);
      if (report.mode !== binding.mode || (report.subject ?? options.subject) !== options.subject) throw new Error('report');
    } catch {
      report = receipt(binding.mode, 'execution', binding.mode === 'enforcing' ? 'fail' : options.prior);
    }
  }
  writeFileSync(file, JSON.stringify(report, null, 2) + '\n');
  const blocked = report.mode !== 'report-only' && report.outcome === 'fail';
  return { status: blocked ? 1 : 0, report };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const names = ['repo', 'subject', 'binding', 'trust-manifest', 'repository', 'governance-repo',
    'governance-rev', 'policy', 'environment', 'prior', 'evidence', 'out', 'pins', 'resolve-trust', 'verify-invocation'];
  const { values } = parseArgs({ options: Object.fromEntries(names.map(n => [n, { type: 'string' }])) });
  if (values.pins) console.log(JSON.stringify(pins(values.pins)));
  else if (values['resolve-trust']) console.log(JSON.stringify(resolveTrust(load(values['resolve-trust']), values.repository)));
  else if (values['verify-invocation']) {
    const result = verifyInvocation(load(values['verify-invocation']));
    console.log(JSON.stringify(result));
    process.exitCode = result.conclusion === 'failure' ? 1 : 0;
  } else {
    const { status, report } = run(values);
    console.log(`neutrality: ${report.completion}, stage ${report.stage}, ${report.findings?.length ?? 0} findings, mode ${report.mode}`);
    process.exitCode = status;
  }
}
