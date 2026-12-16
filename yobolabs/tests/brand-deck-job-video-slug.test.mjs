// YMS-2340 (lf rerun 2026-12-16): job mode makes the skill's 3 videos through the yobo proxy, and the deck slug is the
// merchant's from the job inputs (inputs.slug, else the slugified merchantName), never a contact's name.
// Run from the repo root: node --test yobolabs/tests/*.test.mjs
import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { createServer } from "node:http";
import { execFile } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, rmSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const SKILLS = fileURLToPath(new URL("../skills/", import.meta.url));
const SK = join(SKILLS, "brand-deck", "scripts");
const bdSkill = readFileSync(join(SKILLS, "brand-deck", "SKILL.md"), "utf8");
const opSkill = readFileSync(join(SKILLS, "outreach-pack", "SKILL.md"), "utf8");
const jobSection = bdSkill.slice(bdSkill.indexOf("## Job mode"), bdSkill.indexOf("## Ground rules"));

let server, origin, root, credFile, calls, polls;
const py = (args, env = {}) =>
  new Promise((resolve) =>
    execFile("python3", args, { cwd: root, env: { PATH: process.env.PATH, HOME: root, PYTHONIOENCODING: "utf-8", ...env } }, (err, stdout, stderr) =>
      resolve({ code: err ? err.code : 0, out: String(stdout) + String(stderr) }),
    ),
  );

before(async () => {
  root = mkdtempSync(join(tmpdir(), "bd-jobvid-"));
  credFile = join(root, "job-credential");
  writeFileSync(credFile, "job-cred-xyz\n");
  calls = [];
  polls = 0;
  server = createServer((req, res) => {
    let b = "";
    req.on("data", (c) => (b += c));
    req.on("end", () => {
      calls.push({ method: req.method, url: req.url, body: b });
      const send = (code, o) => (res.writeHead(code, { "content-type": "application/json" }), res.end(JSON.stringify(o)));
      if (req.url === "/job/spend") return send(200, { takeId: "t", charged: 25, already: false });
      if (req.url === "/job/proxy/higgsfield/generate") return send(200, { id: "hf_v1" });
      if (req.url === "/job/proxy/higgsfield/jobs/hf_v1") {
        polls += 1;
        if (polls === 1) return send(504, {});                                   // a gateway timeout is not a failure
        if (polls === 2) return send(200, { status: "running", url: null, error: null });
        return send(200, { status: "completed", url: origin + "/s3/v1.mp4", error: null });
      }
      if (req.url === "/s3/v1.mp4") return (res.writeHead(200), res.end("MP4DATA"));
      send(404, {});
    });
  });
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  origin = "http://127.0.0.1:" + server.address().port;
});
after(() => { server.close(); rmSync(root, { recursive: true, force: true }); });

const jobEnv = (work) => ({ BRAND_DECK_PROXY_BASE: origin + "/job/proxy", BRAND_DECK_JOB_CRED_FILE: credFile, BRAND_DECK_WORK: work, CSM_ROOT: join(root, "clients") });
function jobDir(name, inputs) {
  const d = join(root, name);
  mkdirSync(join(d, "brand-deck"), { recursive: true });
  if (inputs) writeFileSync(join(d, "outreach-inputs.json"), JSON.stringify(inputs));
  return d;
}

test("brand-deck job mode no longer says the proxy has no video host", () => {
  assert.ok(jobSection.length > 100, "job mode section found");
  assert.doesNotMatch(bdSkill, /no video host/i);
  assert.doesNotMatch(opSkill, /no video host/i);
  assert.match(jobSection, /gen\.py <run> video/);
  assert.match(jobSection, /3 videos/);
});

test("job mode text names inputs.slug as the deck slug, never a contact's name", () => {
  assert.match(jobSection, /inputs\.slug/);
  assert.match(opSkill, /inputs\.slug/);
  assert.match(opSkill, /never a contact's or person's name/);
  assert.doesNotMatch(opSkill, /as `--name`'s slug seed/);
});

test("init.py in job mode takes the slug from inputs.slug, not --name", async () => {
  const d = jobDir("j1", { merchantName: "Aura Sushi", slug: "aura-sushi" });
  const r = await py([join(SK, "init.py"), "--name", "Test Contact", "--market", "US", "--category", "F&B"], jobEnv(join(d, "brand-deck")));
  assert.equal(r.code, 0, r.out);
  assert.ok(existsSync(join(d, "brand-deck", "runs", "aura-sushi", "run.json")), r.out);
  assert.equal(JSON.parse(readFileSync(join(d, "brand-deck", "runs", "aura-sushi", "run.json"), "utf8")).slug, "aura-sushi");
});

test("init.py in job mode falls back to the slugified merchantName when inputs.slug is empty", async () => {
  const d = jobDir("j2", { merchantName: "Bakerman's Bread & Co", slug: null });
  const r = await py([join(SK, "init.py"), "--name", "Jane Doe", "--slug", "jane-doe", "--market", "ID", "--category", "F&B"], jobEnv(join(d, "brand-deck")));
  assert.equal(r.code, 0, r.out);
  assert.ok(existsSync(join(d, "brand-deck", "runs", "bakermans-bread-co")), r.out);
});

test("init.py outside a job is unchanged: slug from --name", async () => {
  const d = jobDir("local", { merchantName: "Other", slug: "other" });
  const r = await py([join(SK, "init.py"), "--name", "Aura Sushi", "--market", "US", "--category", "F&B"], { BRAND_DECK_WORK: join(d, "brand-deck"), CSM_ROOT: join(root, "clients") });
  assert.equal(r.code, 0, r.out);
  assert.ok(existsSync(join(d, "brand-deck", "runs", "aura-sushi")), r.out);
  assert.ok(!existsSync(join(d, "brand-deck", "runs", "other")));
});

test("seams.job_slug: inputs.slug, else merchantName, '' outside a job", async () => {
  const d = jobDir("j3", { merchantName: "X", slug: "Merchant-Slug" });
  const code = "import sys; sys.path.insert(0, sys.argv[1]); import seams; print(repr(seams.job_slug()))";
  assert.match((await py(["-c", code, SK], jobEnv(join(d, "brand-deck")))).out, /'merchant-slug'/);
  assert.match((await py(["-c", code, SK], { BRAND_DECK_WORK: join(d, "brand-deck") })).out, /^''/);
});

test("gen.py video goes through the proxy, survives a 504 poll, prints the hosted mp4 url", async () => {
  const d = jobDir("j4", { merchantName: "Aura Sushi", slug: "aura-sushi" });
  const env = jobEnv(join(d, "brand-deck"));
  assert.equal((await py([join(SK, "init.py"), "--name", "Aura Sushi", "--market", "US", "--category", "F&B"], env)).code, 0);
  const run = join(d, "brand-deck", "runs", "aura-sushi");
  writeFileSync(join(root, "vp.txt"), "slow push-in on the bowl");
  const r = await py([join(SK, "gen.py"), run, "video", "v1", "--prompt-file", join(root, "vp.txt"), "--start", "https://cdn.example/v1-still.jpg"], env);
  assert.equal(r.code, 0, r.out);
  const gen = calls.find((c) => c.url === "/job/proxy/higgsfield/generate");
  const body = JSON.parse(gen.body);
  assert.equal(body.kind, "video");
  assert.equal(body.model, "magi-2");
  assert.equal(body.start_image, "https://cdn.example/v1-still.jpg");
  assert.equal(body.aspect_ratio, "9:16");
  assert.equal(body.takeId, "aura-sushi-v1");
  assert.ok(calls.some((c) => c.url === "/job/spend" && JSON.parse(c.body).kind === "video"), "spend step before the render");
  assert.equal(readFileSync(join(run, "gen", "raw", "v1.mp4"), "utf8"), "MP4DATA");
  assert.match(r.out, new RegExp("result url v1: " + origin.replace(/[.]/g, "\\.") + "/s3/v1\\.mp4"));
});
