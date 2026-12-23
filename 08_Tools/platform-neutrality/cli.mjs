// Child process: assemble inputs from files and a committed tree, then write one report.
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { parseArgs } from 'node:util';
import { supervise } from './checker.mjs';
import { parseStrict, readTree } from './source.mjs';
import { resolveTrust } from './trust.mjs';
import { loadWaiverAuthority } from './waivers.mjs';

const names = ['repo', 'subject', 'binding', 'trust-manifest', 'repository',
  'governance-repo', 'governance-rev', 'policy', 'environment', 'prior', 'evidence', 'out'];
const { values: o } = parseArgs({ options: Object.fromEntries(names.map(n => [n, { type: 'string' }])) });
const load = file => parseStrict(readFileSync(file, 'utf8'));

let binding, manifestGovRev;
if (o['trust-manifest']) {
  const resolved = resolveTrust(load(o['trust-manifest']), o.repository);
  binding = resolved.binding;
  manifestGovRev = resolved.governanceRevision;
} else {
  binding = load(o.binding);
}
const policy = load(o.policy);
const { tree, inventory, files, unreadable } = readTree(o.repo, o.subject);
let profile, operations = [];
try {
  profile = parseStrict(files.find(f => f.path === '.neutrality/profile.json').text);
  operations = profile.operations.filter(op => op.environment === o.environment).map(op => op.id);
} catch { profile = undefined; } // Reported as a failed profile stage.

let waiverRecords = [];
try {
  const needed = Array.isArray(profile?.waiverRefs) ? profile.waiverRefs : [];
  const govRev = o['governance-rev'] ?? manifestGovRev;
  if (needed.length > 0 && o['governance-repo'] && govRev && Array.isArray(policy?.waivers)) {
    const waivers = new Map(policy.waivers.map(w => [w.id, w]));
    const approvals = [...new Set(needed.map(id => waivers.get(id)?.approval).filter(Boolean))];
    if (approvals.length > 0) waiverRecords = loadWaiverAuthority(o['governance-repo'], govRev, approvals);
  }
} catch { waiverRecords = []; } // Fails closed at stage 'waiver' inside supervise.

const report = supervise({ binding, policy, profile, files, unreadable, waiverRecords, run: {
  repository: binding.repository, subject: o.subject, tree, environment: o.environment, operations,
  prior: o.prior, date: new Date().toISOString().slice(0, 10), inventory,
  evidence: o.evidence ? load(o.evidence) : [],
} });
writeFileSync(join(o.out, 'report.json'), JSON.stringify(report, null, 2) + '\n');
