// brand-deck lives in a public repo: no environment ids (site, org, prototype uuids) in its code.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const dir = join(dirname(fileURLToPath(import.meta.url)), '..', 'skills', 'brand-deck', 'scripts');
const UUID = /[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/i;

test('brand-deck scripts hold no uuid literal', () => {
  const files = readdirSync(dir).filter((f) => /\.(py|sh|mjs|js)$/.test(f));
  assert.ok(files.includes('publish.py'), 'publish.py found');
  const hits = files.filter((f) => UUID.test(readFileSync(join(dir, f), 'utf8')));
  assert.deepEqual(hits, []);
});
