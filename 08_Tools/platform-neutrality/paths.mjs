// Path rules are an exact path or a "dir/" prefix. The longest match wins.
export function classifyPath(path, rules) {
  let best = null;
  for (const rule of rules) {
    const hit = rule.pattern.endsWith('/') ? path.startsWith(rule.pattern) : path === rule.pattern;
    if (hit && rule.pattern.length > (best?.pattern.length ?? -1)) best = rule;
  }
  return best;
}
