// brand-deck ledger: parallel "add" calls (one per running generation) all record, none fails or is lost.
import { test } from "node:test";
import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const scripts = path.join(here, "..", "skills", "brand-deck", "scripts");

test("40 parallel ledger adds all record", async () => {
  const run = fs.mkdtempSync(path.join(os.tmpdir(), "bd-ledger-"));
  fs.writeFileSync(path.join(run, "ledger.json"), JSON.stringify({ cap_usd: 10, usd_per_credit: 0.06, items: [] }));
  const codes = await Promise.all(Array.from({ length: 40 }, (_, i) => new Promise((res) => {
    const p = spawn("python3", [path.join(scripts, "ledger.py"), run, "add", "1.25", `img${i} image`, `hf_${i}`]);
    p.on("close", res);
  })));
  assert.deepEqual(codes, Array(40).fill(0));
  const L = JSON.parse(fs.readFileSync(path.join(run, "ledger.json"), "utf8"));
  assert.equal(L.items.length, 40);
});

test("typeset tint takes a hex colour or R,G,B", () => {
  const py = "import sys, types; sys.path.insert(0, sys.argv[1]); m = types.ModuleType('PIL'); [setattr(m, n, types.ModuleType(n)) for n in ('Image', 'ImageDraw', 'ImageFont')]; sys.modules['PIL'] = m; import typeset; print(typeset.rgb('#e79e42'), typeset.rgb('231,158,66'))";
  const r = spawnSync("python3", ["-c", py, scripts], { encoding: "utf8" });
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /\(231, 158, 66\) \(231, 158, 66\)/);
});
