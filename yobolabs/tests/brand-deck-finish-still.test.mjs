import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const src = readFileSync(new URL('../skills/brand-deck/scripts/finish.py', import.meta.url), 'utf8');

test('finish.py image keeps a 9:16 start still at 1080x1920, everything else at 4:5', () => {
  assert.match(src, /H = 1920 if src\.width \/ src\.height < 0\.6 else 1350/);
  assert.match(src, /cover\(src, 1080, H\)/);
  assert.match(src, /place\(1080, H, /);
});
