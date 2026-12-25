// Assemble the Worker's modules. Schemas and the checker digest are embedded because a Worker has no files.
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { checkerDigest } from '../contracts.mjs';

const read = name => readFileSync(new URL('../' + name, import.meta.url), 'utf8');

function swap(text, from, to) {
  if (text.split(from).length !== 2) throw new Error(`expected once: ${from}`);
  return text.replace(from, () => to);
}

export function build() {
  let contracts = read('contracts.mjs');
  const names = ['binding', 'report', 'trust-manifest', 'verifier-input'];
  const schemas = Object.fromEntries(names.map(n => [n + '.schema.json', JSON.stringify(JSON.parse(read(n + '.schema.json')))]));
  contracts = swap(contracts, "import { readFileSync } from 'node:fs';\n", '');
  contracts = swap(contracts, "const read = name => readFileSync(new URL(name, import.meta.url), 'utf8');",
    `const files = ${JSON.stringify(schemas)};\nconst read = name => files[name];`);
  contracts = swap(contracts, "['binding', 'policy', 'profile', 'report', 'waiver-record', 'trust-manifest', 'verifier-input']", JSON.stringify(names));
  contracts = swap(contracts, 'digest(coveredFiles.map(name => [name, read(name)]))', JSON.stringify(checkerDigest));
  const source = swap(read('source.mjs'), "import { spawnSync } from 'node:child_process';\n",
    "const spawnSync = () => { throw new Error('no processes in a Worker'); };\n");
  let worker = read('worker/a2-worker.mjs');
  for (const name of ['source', 'trust', 'verifier']) worker = swap(worker, `'../${name}.mjs'`, `'./${name}.mjs'`);
  // Workers accept only handlers as exports of the entry module, so the helpers stay behind this one.
  const index = "export { default, Verifier } from './a2-worker.mjs';\n";
  return { 'index.mjs': index, 'a2-worker.mjs': worker, 'contracts.mjs': contracts, 'source.mjs': source,
    'trust.mjs': read('trust.mjs'), 'verifier.mjs': read('verifier.mjs') };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const out = resolve(process.argv[2]);
  mkdirSync(out, { recursive: true });
  for (const [name, text] of Object.entries(build())) {
    writeFileSync(join(out, name), text);
    console.log(createHash('sha256').update(text).digest('hex'), name);
  }
}
