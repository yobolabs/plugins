// brand-deck env seams and job-mode proxy calls against a stub origin (no network).
// Run from the repo root: node --test yobolabs/tests/*.test.mjs
import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { createServer } from "node:http";
import { execFile } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, rmSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const SK = fileURLToPath(new URL("../skills/brand-deck/scripts/", import.meta.url));
const CRED = "job-cred-token-123";
let server, origin, root, credFile, calls, spendStatus;

const py = (args, env = {}, cwd = root) =>
  new Promise((resolve) =>
    execFile("python3", args, { cwd, env: { PATH: process.env.PATH, HOME: root, PYTHONIOENCODING: "utf-8", ...env } }, (err, stdout, stderr) =>
      resolve({ code: err ? err.code : 0, out: String(stdout) + String(stderr) }),
    ),
  );
const jobEnv = () => ({ BRAND_DECK_PROXY_BASE: origin + "/job/proxy", BRAND_DECK_JOB_CRED_FILE: credFile });

before(async () => {
  root = mkdtempSync(join(tmpdir(), "bd-seams-"));
  credFile = join(root, "job-credential");
  writeFileSync(credFile, CRED + "\n");
  calls = [];
  spendStatus = 200;
  server = createServer((req, res) => {
    let b = "";
    req.on("data", (c) => (b += c));
    req.on("end", () => {
      calls.push({ method: req.method, url: req.url, auth: req.headers.authorization, body: b });
      const send = (code, o) => (res.writeHead(code, { "content-type": "application/json" }), res.end(JSON.stringify(o)));
      if (req.url === "/job/spend") return send(spendStatus, spendStatus === 200 ? { ok: true } : { error: "payer_unset" });
      if (req.url === "/job/proxy/higgsfield/generate") return send(202, { id: "g1" });
      if (req.url === "/job/proxy/higgsfield/jobs/g1") return send(200, { status: "completed", url: origin + "/file.png" });
      if (req.url === "/file.png") return (res.writeHead(200), res.end("PNGDATA"));
      if (req.url.startsWith("/job/proxy/apify/v2/acts/")) return send(200, [{ ok: 1 }]);
      if (req.url === "/job/proxy/slides/api/v1/prototypes") return send(201, { data: { id: "p1" } });
      return send(404, {});
    });
  });
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  origin = "http://127.0.0.1:" + server.address().port;
});
after(() => {
  server.close();
  rmSync(root, { recursive: true, force: true });
});

test("defaults: today's hosts, no job mode", async () => {
  const r = await py(["-c", "import sys; sys.path.insert(0, '" + SK + "'); import seams as s; print(s.slides_api(), s.slides_public(), s.live_base(), s.apify_api(), s.proxy_on())"]);
  assert.equal(r.out.trim(), "https://slides.yobolabs.ai https://slides.yobolabs.ai https://deck.pages.yobolabs.ai https://api.apify.com False");
});

test("host env overrides, hosts only", async () => {
  const r = await py(["-c", "import sys; sys.path.insert(0, '" + SK + "'); import seams as s; print(s.slides_api(), s.live_base(), s.apify_api())"],
    { BRAND_DECK_SLIDES_BASE: "http://s.test/", BRAND_DECK_LIVE_BASE: "http://l.test", BRAND_DECK_APIFY_BASE: "http://a.test" });
  assert.equal(r.out.trim(), "http://s.test http://l.test http://a.test");
});

test("one of the two job env vars alone is not job mode", async () => {
  const r = await py(["-c", "import sys; sys.path.insert(0, '" + SK + "'); import seams as s; print(s.proxy_on())"], { BRAND_DECK_PROXY_BASE: origin + "/job/proxy" });
  assert.equal(r.out.trim(), "False");
});

test("job mode: publish api + upload go to the slides proxy with the job credential", async () => {
  calls.length = 0;
  const code = "import sys; sys.path.insert(0, '" + SK + "'); import publish as p; print(p.api('POST', '/api/v1/prototypes', {'name': 'x'}))";
  const r = await py(["-c", code], jobEnv());
  assert.equal(r.code, 0, r.out);
  assert.equal(calls[0].url, "/job/proxy/slides/api/v1/prototypes");
  assert.equal(calls[0].method, "POST");
  assert.equal(calls[0].auth, "Bearer " + CRED);
  assert.ok(!r.out.includes(CRED));
});

test("job mode: apify actor call goes to the apify proxy path", async () => {
  calls.length = 0;
  const code = "import sys; sys.path.insert(0, '" + SK + "/audit'); import apify_collect as a; print(a.run_actor('apify~instagram-profile-scraper', {'usernames': ['x']}, a.token()))";
  const r = await py(["-c", code], jobEnv());
  assert.equal(r.code, 0, r.out);
  assert.match(calls[0].url, /^\/job\/proxy\/apify\/v2\/acts\/apify~instagram-profile-scraper\/run-sync-get-dataset-items\?timeout=/);
  assert.equal(calls[0].auth, "Bearer " + CRED);
});

test("spend.py: posts the take, refusal is a fact and exit 0", async () => {
  const run = join(root, "runs", "acme");
  mkdirSync(run, { recursive: true });
  calls.length = 0;
  let r = await py([SK + "spend.py", run, "audit", "1.7", "social audit", "acme-audit"], jobEnv());
  assert.equal(r.code, 0, r.out);
  assert.equal(calls[0].url, "/job/spend");
  assert.equal(calls[0].auth, "Bearer " + CRED);
  assert.deepEqual(JSON.parse(calls[0].body), { takeId: "acme-audit", kind: "audit", credits: 1.7, what: "social audit" });
  spendStatus = 409;
  r = await py([SK + "spend.py", run, "image", "1.25", "p1 image", "acme-p1"], jobEnv());
  assert.equal(r.code, 0);
  assert.match(r.out, /SPEND REFUSED.*409.*payer_unset/);
  assert.equal(readFileSync(join(run, "spend-facts.jsonl"), "utf-8").trim().split("\n").length, 2);
  spendStatus = 200;
});

test("spend.py outside job mode does nothing", async () => {
  const run = join(root, "runs", "none");
  mkdirSync(run, { recursive: true });
  const r = await py([SK + "spend.py", run, "image", "1.25", "x"]);
  assert.equal(r.code, 0);
  assert.match(r.out, /not in job mode/);
  assert.ok(!existsSync(join(run, "spend-facts.jsonl")));
});

test("gen.py: ledger can -> spend -> generate -> download -> ledger add; STOP at the cap", async () => {
  const run = join(root, "runs", "gen1");
  mkdirSync(run, { recursive: true });
  writeFileSync(join(run, "ledger.json"), JSON.stringify({ cap_usd: 10, usd_per_credit: 0.06, items: [] }));
  writeFileSync(join(root, "prompt.txt"), "a dish");
  calls.length = 0;
  let r = await py([SK + "gen.py", run, "image", "p1", "--prompt-file", join(root, "prompt.txt"), "--ref", "https://x.test/a.jpg"], jobEnv());
  assert.equal(r.code, 0, r.out);
  assert.deepEqual(calls.map((c) => c.url), ["/job/spend", "/job/proxy/higgsfield/generate", "/job/proxy/higgsfield/jobs/g1", "/file.png"]);
  const gen = JSON.parse(calls[1].body);
  assert.equal(gen.kind, "image");
  assert.deepEqual(gen.references, ["https://x.test/a.jpg"]);
  assert.equal(readFileSync(join(run, "gen", "raw", "p1.png"), "utf-8"), "PNGDATA");
  assert.equal(JSON.parse(readFileSync(join(run, "ledger.json"), "utf-8")).items.length, 1);
  // cap reached: no spend, no generate
  writeFileSync(join(run, "ledger.json"), JSON.stringify({ cap_usd: 10, usd_per_credit: 0.06, items: [{ credits: 166, what: "x" }] }));
  calls.length = 0;
  r = await py([SK + "gen.py", run, "image", "p2", "--prompt-file", join(root, "prompt.txt")], jobEnv());
  assert.notEqual(r.code, 0);
  assert.match(r.out, /STOP/);
  assert.equal(calls.length, 0);
});
