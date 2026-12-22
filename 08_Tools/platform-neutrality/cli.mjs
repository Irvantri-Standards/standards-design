// Child process: assemble inputs from files and a committed tree, then write one report.
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { parseArgs } from 'node:util';
import { supervise } from './checker.mjs';
import { parseStrict, readTree } from './source.mjs';

const names = ['repo', 'subject', 'binding', 'policy', 'environment', 'prior', 'evidence', 'out'];
const { values: o } = parseArgs({ options: Object.fromEntries(names.map(n => [n, { type: 'string' }])) });
const load = file => parseStrict(readFileSync(file, 'utf8'));

const binding = load(o.binding), policy = load(o.policy);
const { tree, inventory, files, unreadable } = readTree(o.repo, o.subject);
let profile, operations = [];
try {
  profile = parseStrict(files.find(f => f.path === '.neutrality/profile.json').text);
  operations = profile.operations.filter(op => op.environment === o.environment).map(op => op.id);
} catch { profile = undefined; } // Reported as a failed profile stage.

const report = supervise({ binding, policy, profile, files, unreadable, run: {
  repository: binding.repository, subject: o.subject, tree, environment: o.environment, operations,
  prior: o.prior, date: new Date().toISOString().slice(0, 10), inventory,
  evidence: o.evidence ? load(o.evidence) : [],
} });
writeFileSync(join(o.out, 'report.json'), JSON.stringify(report, null, 2) + '\n');
