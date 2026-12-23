import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

const read = name => readFileSync(new URL(name, import.meta.url), 'utf8');
const names = ['binding', 'policy', 'profile', 'report', 'waiver-record', 'trust-manifest', 'verifier-input'];
const schemas = new Map(names.map(name => [name, JSON.parse(read(name + '.schema.json'))]));

// Digest the fixture's JSON serialization, including object key order.
export function digest(value) {
  return createHash('sha256').update(JSON.stringify(value)).digest('hex');
}

export const coveredFiles = ['contracts.mjs', 'checker.mjs', 'paths.mjs', 'rules.mjs', 'source.mjs', 'waivers.mjs', 'trust.mjs', 'verifier.mjs', 'cli.mjs', 'run.mjs',
  ...names.map(n => n + '.schema.json')];
export const checkerDigest = digest(coveredFiles.map(name => [name, read(name)]));

export function requireThat(ok, stage) {
  if (!ok) throw new Error(stage);
}

export function unique(rows, field) {
  const map = new Map(rows.map(row => [row[field], row]));
  requireThat(map.size === rows.length, 'duplicate');
  return map;
}

export function validDate(value) {
  return typeof value === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(value)
    && Number.isFinite(Date.parse(value)) && new Date(value).toISOString().slice(0, 10) === value;
}

// Only the closed subset used by the four bundled schemas. Reject new keywords.
const keywords = new Set(['$schema', 'type', 'properties', 'required', 'additionalProperties',
  'minLength', 'pattern', 'minimum', 'items', 'minItems', 'uniqueItems', 'const', 'enum']);
function matches(s, v) {
  if (!Object.keys(s).every(k => keywords.has(k))) return false;
  if ('const' in s) return s.const === v;
  if (s.enum) return s.enum.includes(v);
  switch (s.type) {
    case 'object':
      return v !== null && typeof v === 'object' && !Array.isArray(v)
        && s.required.every(k => Object.hasOwn(v, k))
        && Object.keys(v).every(k => Object.hasOwn(s.properties, k) && matches(s.properties[k], v[k]));
    case 'array':
      return Array.isArray(v) && v.length >= s.minItems
        && new Set(v.map(digest)).size === v.length && v.every(item => matches(s.items, item));
    case 'integer': return Number.isSafeInteger(v) && v >= s.minimum;
    case 'boolean': return typeof v === 'boolean';
    case 'string':
      return typeof v === 'string' && v.length >= (s.minLength ?? 0)
        && (!s.pattern || new RegExp(s.pattern).test(v));
    default: return false;
  }
}

export function validate(name, value) {
  requireThat(matches(schemas.get(name), value), name);
}
