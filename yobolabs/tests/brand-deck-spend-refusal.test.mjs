// A refused spend take runs no paid call: gen.py (image, video) and run_audit.py / apify_collect.py (audit collect) all
// ask the one shared check, spend.gate(). Stub origin only, no network, no real provider.
// Run from the repo root: node --test yobolabs/tests/*.test.mjs
import { test, before, beforeEach, after } from "node:test";
import assert from "node:assert/strict";
import { createServer } from "node:http";
import { execFile } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const SK = fileURLToPath(new URL("../skills/brand-deck/scripts/", import.meta.url));
let server, origin, root, credFile, calls, spendStatus;

const py = (args, env = {}) =>
  new Promise((resolve) =>
    execFile("python3", args, { cwd: root, env: { PATH: process.env.PATH, HOME: root, PYTHONIOENCODING: "utf-8", ...env } }, (err, stdout, stderr) =>
      resolve({ code: err ? err.code : 0, out: String(stdout) + String(stderr) }),
    ),
  );
const jobEnv = () => ({ BRAND_DECK_PROXY_BASE: origin + "/job/proxy", BRAND_DECK_JOB_CRED_FILE: credFile });
const paid = () => calls.filter((c) => /\/higgsfield\/generate|\/apify\//.test(c)).length;
const mkrun = (name) => {
  const run = join(root, "runs", name);
  mkdirSync(run, { recursive: true });
  writeFileSync(join(run, "ledger.json"), JSON.stringify({ cap_usd: 10, usd_per_credit: 0.06, items: [] }));
  writeFileSync(join(run, "run.json"), JSON.stringify({ audit_root: join(run, "audit") }));
  writeFileSync(join(run, "brands.csv"), "brand,slug,ig,tiktok,fb_page_id,country,sell_dest,maps,yelp\nAcme,acme,acme_ig,,,US,,,\n");
  return run;
};

before(async () => {
  root = mkdtempSync(join(tmpdir(), "bd-spendref-"));
  credFile = join(root, "job-credential");
  writeFileSync(credFile, "job-cred-xyz\n");
  writeFileSync(join(root, "prompt.txt"), "a dish");
  calls = [];
  spendStatus = 200;
  server = createServer((req, res) => {
    req.on("data", () => {});
    req.on("end", () => {
      calls.push(req.url);
      const send = (code, o) => (res.writeHead(code, { "content-type": "application/json" }), res.end(JSON.stringify(o)));
      if (req.url === "/job/spend") return send(spendStatus, spendStatus === 200 ? { ok: true } : { error: "payer_unset" });
      if (req.url === "/job/proxy/higgsfield/generate") return send(202, { id: "g1" });
      if (req.url === "/job/proxy/higgsfield/jobs/g1") return send(200, { status: "completed", url: origin + "/file.png" });
      if (req.url === "/file.png") return (res.writeHead(200), res.end("PNGDATA"));
      if (req.url.startsWith("/job/proxy/apify/")) return send(200, []);
      send(404, {});
    });
  });
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  origin = "http://127.0.0.1:" + server.address().port;
});
beforeEach(() => {
  spendStatus = 200;      // a failed test must not leave the next one refused
});
after(() => {
  server.close();
  rmSync(root, { recursive: true, force: true });
});

test("refused spend: gen.py makes no paid call, prints one fact line, exits non-zero", async () => {
  const run = mkrun("g-refused");
  spendStatus = 409;
  calls.length = 0;
  const r = await py([SK + "gen.py", run, "image", "p1", "--prompt-file", join(root, "prompt.txt")], jobEnv());
  assert.notEqual(r.code, 0, r.out);
  assert.equal(paid(), 0, "a refused take must not reach the provider: " + calls.join(","));
  for (const part of ['SPEND REFUSED', 'g-refused-p1', '409', 'payer_unset']) assert.ok(r.out.includes(part), part);
  assert.equal(readFileSync(join(run, "spend-facts.jsonl"), "utf-8").trim().split("\n").length, 1);
});

test("refused spend: a video take makes no paid call either", async () => {
  const run = mkrun("v-refused");
  spendStatus = 409;
  calls.length = 0;
  const r = await py([SK + "gen.py", run, "video", "v1", "--prompt-file", join(root, "prompt.txt"), "--start", "https://x.test/s.jpg"], jobEnv());
  assert.notEqual(r.code, 0, r.out);
  assert.equal(paid(), 0);
  assert.match(r.out, /SPEND REFUSED.*v-refused-v1/);
});

test("refused spend: run_audit.py makes no Apify call, prints the fact, exits 3", async () => {
  const run = mkrun("a-refused");
  spendStatus = 409;
  calls.length = 0;
  const r = await py([SK + "run_audit.py", run], jobEnv());
  assert.equal(r.code, 3, r.out);
  assert.equal(paid(), 0, "a refused audit take must not reach Apify: " + calls.join(","));
  for (const part of ['SPEND REFUSED', 'a-refused-audit', '409', 'payer_unset']) assert.ok(r.out.includes(part), part);
  const fact = JSON.parse(readFileSync(join(run, "spend-facts.jsonl"), "utf-8").trim().split("\n")[0]);
  assert.equal(fact.kind, "audit");
  assert.equal(fact.status, 409);
});

test("no answer from spend (network) is a refusal too: no paid call", async () => {
  const run = mkrun("a-noanswer");
  calls.length = 0;
  const r = await py([SK + "run_audit.py", run], { BRAND_DECK_PROXY_BASE: origin + "/job/proxy", BRAND_DECK_JOB_CRED_FILE: credFile, BRAND_DECK_SPEND_URL: "http://127.0.0.1:1/spend" });
  assert.equal(r.code, 3, r.out);
  assert.equal(paid(), 0);
  assert.match(r.out, /SPEND REFUSED/);
});

test("ok spend: gen.py still generates", async () => {
  const run = mkrun("g-ok");
  calls.length = 0;
  const r = await py([SK + "gen.py", run, "image", "p1", "--prompt-file", join(root, "prompt.txt")], jobEnv());
  assert.equal(r.code, 0, r.out);
  assert.equal(calls[0], "/job/spend");
  assert.equal(paid(), 1);
  assert.equal(readFileSync(join(run, "gen", "raw", "p1.png"), "utf-8"), "PNGDATA");
});

test("ok spend: run_audit.py asks the audit take, then collects through the Apify proxy", async () => {
  const run = mkrun("a-ok");
  calls.length = 0;
  await py([SK + "run_audit.py", run], jobEnv());
  assert.equal(calls[0], "/job/spend");
  assert.ok(paid() >= 1, "an ok take must still collect: " + calls.join(","));
});

test("outside job mode: gate() asks nothing and says ok", async () => {
  const run = mkrun("none");
  calls.length = 0;
  const r = await py(["-c", `import sys; sys.path.insert(0, '${SK}'); import spend; print(spend.gate('${run}', 'audit', 1.7, 'social audit'))`]);
  assert.equal(r.code, 0, r.out);
  assert.equal(r.out.trim(), "(True, '', '')");
  assert.equal(calls.length, 0);
});
