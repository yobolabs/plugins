// brand-deck HTTP calls must send a User-Agent: Cloudflare error 1010 refuses the default Python-urllib one
// (seen on the yobo lf tunnel, 2026-12-16). Static scan of scripts/**/*.py; one shared constant, seams.UA.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join, dirname, relative } from 'node:path';
import { fileURLToPath } from 'node:url';

const dir = join(dirname(fileURLToPath(import.meta.url)), '..', 'skills', 'brand-deck', 'scripts');

function pyFiles(d) {
  return readdirSync(d).flatMap((f) => {
    const p = join(d, f);
    return statSync(p).isDirectory() ? pyFiles(p) : f.endsWith('.py') ? [p] : [];
  });
}

// text of the balanced (...) call that opens at src[open] === '('
function callArgs(src, open) {
  let depth = 0, q = null;
  for (let i = open; i < src.length; i++) {
    const c = src[i];
    if (q) { if (c === '\\') i++; else if (c === q) q = null; continue; }
    if (c === '"' || c === "'") q = c;
    else if (c === '(') depth++;
    else if (c === ')' && --depth === 0) return src.slice(open + 1, i);
  }
  return src.slice(open + 1);
}

const files = pyFiles(dir);

test('brand-deck scripts are found', () => {
  assert.ok(files.some((f) => f.endsWith('publish.py')));
  assert.ok(files.some((f) => f.endsWith('seams.py')));
});

test('every urllib Request in scripts/**/*.py sends a User-Agent', () => {
  const bad = [];
  let seen = 0;
  for (const f of files) {
    const src = readFileSync(f, 'utf8');
    for (const m of src.matchAll(/urllib\.request\.Request\(/g)) {
      seen++;
      const args = callArgs(src, m.index + m[0].length - 1);
      if (!/["']User-Agent["']/.test(args)) bad.push(relative(dir, f) + ':' + src.slice(0, m.index).split('\n').length);
    }
  }
  assert.ok(seen >= 8, 'found the Request calls (' + seen + ')');
  assert.deepEqual(bad, []);
});

test('no urlopen on a bare URL string (it would send the default Python-urllib UA)', () => {
  const bad = [];
  for (const f of files) {
    const src = readFileSync(f, 'utf8');
    for (const m of src.matchAll(/urlopen\(\s*f?["']/g)) bad.push(relative(dir, f) + ':' + src.slice(0, m.index).split('\n').length);
  }
  assert.deepEqual(bad, []);
});

test('brand-deck User-Agent is defined once, in seams.py', () => {
  const hits = files.filter((f) => /["']brand-deck\/[0-9.]+["']/.test(readFileSync(f, 'utf8'))).map((f) => relative(dir, f));
  assert.deepEqual(hits, ['seams.py']);
});
