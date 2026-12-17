// brand-deck job mode: the deck is published as a Slides LANDING PAGE through yobo's outreach page route (YMS-2340).
// Run from the repo root: node --test yobolabs/tests/*.test.mjs
import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { createServer } from "node:http";
import { execFile } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const SK = fileURLToPath(new URL("../skills/brand-deck/scripts/", import.meta.url));
const CRED = "job-cred-token-456";
let server, origin, root, credFile, calls, prepareAnswer;

const py = (code, env = {}, stdin = "") =>
  new Promise((resolve) => {
    const c = execFile("python3", ["-c", "import sys; sys.path.insert(0, " + JSON.stringify(SK) + ")\n" + code],
      { cwd: root, env: { PATH: process.env.PATH, HOME: root, PYTHONIOENCODING: "utf-8", ...env } },
      (err, stdout, stderr) => resolve({ code: err ? err.code : 0, out: String(stdout), err: String(stderr) }));
    c.stdin.end(stdin);
  });
const jobEnv = () => ({ BRAND_DECK_PROXY_BASE: origin + "/job/proxy", BRAND_DECK_JOB_CRED_FILE: credFile });

const DOC = `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Acme &amp; Co x Yobo</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter&display=swap" rel="stylesheet">
<link rel="icon" href="https://x.test/a.png">
<style>:root{--a:1}</style>
<link rel="stylesheet" href="https://unpkg.com/icons.css">
</head>
<body class="v-pack locked">
<section class="slide"><h1>Hi</h1></section>
<style>.late{color:red}</style>
<script type="application/ld+json">{"a":1}</script>
<script>var a = 1;</script>
<div id="end"></div>
<script>
console.log(a);
</script>
</body></html>`;

before(async () => {
  root = mkdtempSync(join(tmpdir(), "bd-page-"));
  credFile = join(root, "job-credential");
  writeFileSync(credFile, CRED + "\n");
  calls = [];
  server = createServer((req, res) => {
    let b = "";
    req.on("data", (c) => (b += c));
    req.on("end", () => {
      calls.push({ method: req.method, url: req.url, auth: req.headers.authorization, body: b });
      const send = (code, o) => (res.writeHead(code, { "content-type": "application/json" }), res.end(JSON.stringify(o)));
      if (req.url === "/job/page") {
        const a = JSON.parse(b).action;
        if (a === "prepare") return send(200, prepareAnswer);
        if (a === "content") return send(200, { ok: true });
        if (a === "publish") return send(200, { url: origin + "/live/acme" });
      }
      if (req.url === "/live/acme") return (res.writeHead(200, { "content-type": "text/html" }), res.end("<html><title>x</title></html>"));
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

test("page_content splits a full deck doc into CustomCode html / css / js", async () => {
  const r = await py("import json, publish as p; print(json.dumps(p.page_content(sys.stdin.read(), 'CustomCode-1')))", {}, DOC);
  assert.equal(r.code, 0, r.err);
  const c = JSON.parse(r.out);
  assert.deepEqual(c.root, { props: { title: "Acme & Co x Yobo" } });
  assert.deepEqual(c.zones, {});
  assert.equal(c.content.length, 1);
  const { type, props } = c.content[0];
  assert.equal(type, "CustomCode");
  assert.deepEqual({ ...props, html: undefined, css: undefined, js: undefined }, {
    id: "CustomCode-1", html: undefined, css: undefined, js: undefined,
    backgroundColor: "transparent", minHeight: "auto", maxWidth: "full", borderRadius: "0", overflow: "visible",
  });
  // stylesheet links only (no preconnect, no icon), then the body without scripts or styles
  assert.equal(props.html.split("\n")[0], '<link href="https://fonts.googleapis.com/css2?family=Inter&display=swap" rel="stylesheet">');
  assert.equal(props.html.split("\n")[1], '<link rel="stylesheet" href="https://unpkg.com/icons.css">');
  assert.ok(!props.html.includes("preconnect") && !props.html.includes('rel="icon"'));
  assert.ok(props.html.includes('<section class="slide"><h1>Hi</h1></section>') && props.html.includes('<div id="end"></div>'));
  assert.ok(!/<script|<style|<body|<head|<title/i.test(props.html));
  assert.equal(props.css, ":root{--a:1}\n.late{color:red}");
  // body classes first, then inline js scripts in order; ld+json is not js
  assert.equal(props.js, 'document.body.classList.add("v-pack","locked");\n;\nvar a = 1;\n;\nconsole.log(a);');
});

test("page_content refuses an external script", async () => {
  const r = await py("import publish as p; p.page_content('<body><script src=\"https://x.test/a.js\"></script></body>')");
  assert.notEqual(r.code, 0);
  assert.match(r.err, /external <script src>/);
});

test("outside job mode there is no page route", async () => {
  const r = await py("import seams; print(repr(seams.page_url()))");
  assert.equal(r.out.trim(), "''");
});

test("job mode: prepare -> content -> publish on the page route with the job credential, then the public check", async () => {
  const run = join(root, "run1");
  mkdirSync(run, { recursive: true });
  prepareAnswer = { siteId: "s1", micrositeId: "m1", subdomain: "acme", content: { root: {}, content: [] } };
  calls.length = 0;
  const r = await py("import pathlib, json, publish as p; print(json.dumps(p.publish_job_page(pathlib.Path(" + JSON.stringify(run) + "), sys.stdin.read())))", jobEnv(), DOC);
  assert.equal(r.code, 0, r.err);
  assert.deepEqual(calls.map((c) => c.method + " " + c.url), ["POST /job/page", "POST /job/page", "POST /job/page", "GET /live/acme"]);
  assert.deepEqual(calls.slice(0, 3).map((c) => JSON.parse(c.body).action), ["prepare", "content", "publish"]);
  for (const c of calls.slice(0, 3)) assert.equal(c.auth, "Bearer " + CRED);
  assert.equal(calls[3].auth, undefined);
  const content = JSON.parse(calls[1].body).content;
  assert.equal(content.content[0].type, "CustomCode");
  assert.equal(content.root.props.title, "Acme & Co x Yobo");
  assert.ok(!r.out.includes(CRED) && !r.err.includes(CRED));
  const meta = JSON.parse(readFileSync(join(run, "deck.json"), "utf-8"));
  assert.equal(meta.kind, "page");
  assert.equal(meta.micrositeId, "m1");
  assert.equal(meta.subdomain, "acme");
  assert.equal(meta.url, origin + "/live/acme");
  assert.equal(meta.verified, true);
});

test("job mode: a prototype-kind prepare answer stops before any content is written", async () => {
  const run = join(root, "run2");
  mkdirSync(run, { recursive: true });
  prepareAnswer = { prototypeId: "p1", slug: "acme", slots: [] };
  calls.length = 0;
  const r = await py("import pathlib, publish as p; p.publish_job_page(pathlib.Path(" + JSON.stringify(run) + "), sys.stdin.read())", jobEnv(), DOC);
  assert.notEqual(r.code, 0);
  assert.match(r.err, /template_prototype_id/);
  assert.equal(calls.length, 1);
});
