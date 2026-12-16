// brand-deck i18n: a fixed string of a section the deck left out (no diagnostic in audit.json) does not stop an
// Indonesian build; a fixed string missing from a section that is built still does.
import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const scripts = path.join(here, "..", "skills", "brand-deck", "scripts");

function build(withDiagnostic, dropKick) {
  const py = `
import sys, types
sys.path.insert(0, sys.argv[1])
import i18n
page = "".join(a for a, _ in i18n.ID_PAIRS if a not in i18n.SECTION_OF)
if sys.argv[2] == "1":
    page += '<section data-id="diagnostic">' + ("" if sys.argv[3] == "1" else '<p class="kick">Diagnostic</p>') + '</section>'
deck = types.ModuleType("deck"); deck.MONTHS = []
class Deck:
    B = {"lang": "id"}
    def html(self): return page, 0
    def captions(self): return {}
deck.Deck = Deck
i18n.install(deck)
h, _ = deck.Deck().html()
print("OK")
`;
  return spawnSync("python3", ["-c", py, scripts, withDiagnostic ? "1" : "0", dropKick ? "1" : "0"], { encoding: "utf8" });
}

test("no diagnostic section: the build goes on", () => {
  const r = build(false, false);
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /OK/);
});

test("diagnostic section built with its kicker: the build goes on", () => {
  const r = build(true, false);
  assert.equal(r.status, 0, r.stderr);
});

test("diagnostic section built without its kicker: the build stops", () => {
  const r = build(true, true);
  assert.equal(r.status, 1);
  assert.match(r.stderr, /not found in the page/);
});
