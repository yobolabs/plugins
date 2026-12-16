// brand-deck bootstrap (one venv) and the no-bare-python rule in both skills. No network.
// Run from the repo root: node --test yobolabs/tests/*.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const BD = fileURLToPath(new URL("../skills/brand-deck/", import.meta.url));
const OP = fileURLToPath(new URL("../skills/outreach-pack/", import.meta.url));
const sh = (env) => spawnSync("bash", [BD + "scripts/bootstrap.sh"], { env: { PATH: process.env.PATH, HOME: "/nonexistent-home", ...env }, encoding: "utf8" });

test("bootstrap.sh parses", () => {
  const r = spawnSync("bash", ["-n", BD + "scripts/bootstrap.sh"], { encoding: "utf8" });
  assert.equal(r.status, 0, r.stderr);
});

test("bootstrap.sh: missing base python stops with exit 2 and prints nothing on stdout", () => {
  const r = sh({ BRAND_DECK_PYTHON: "python-does-not-exist-xyz", BRAND_DECK_VENV: "/nonexistent-home/v" });
  assert.equal(r.status, 2);
  assert.equal(r.stdout, "");
  assert.match(r.stderr, /not found on PATH/);
});

test("brand-deck SKILL.md runs every script with the venv python, never bare python or pip", () => {
  const s = readFileSync(BD + "SKILL.md", "utf8");
  assert.match(s, /BD_PY="\$\(bash scripts\/bootstrap\.sh\)"/);
  assert.equal(/(^|[\s`(])python\s+(scripts\/|-m\b)/m.test(s), false, "bare python command left in SKILL.md");
  assert.equal(/\bpip install\b/.test(s), false, "bare pip install left in SKILL.md");
});

test("outreach-pack v4: bootstrap first, env first, newest plugin-cache glob, Read not Skill()", () => {
  const s = readFileSync(OP + "SKILL.md", "utf8");
  assert.match(s, /0\. \*\*Bootstrap/);
  for (const v of ["BRAND_DECK_PROXY_BASE", "BRAND_DECK_JOB_CRED_FILE", "BRAND_DECK_WORK", "CSM_ROOT"]) assert.ok(s.includes("${" + v + ":-"), v + " not env-first");
  assert.ok(s.includes("~/.claude/plugins/cache/*/*/*/skills/brand-deck/SKILL.md"));
  assert.match(s, /Do not call `Skill\(\)`/);
});
