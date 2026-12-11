// `cadra agent promote` flag parsing. Run: node --test yobolabs/tests/cadra-promote.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { parsePromoteArgs } from "../skills/configure-cadra/scripts/promote.mjs";

test("--keep repeats and lands in res.keep", () => {
  const o = parsePromoteArgs(["--from", "dev:1@2", "--to", "prod:3", "--keep", "role:362", "--keep", "role:7", "--overwrite", "tool:5"]);
  assert.deepEqual(o.keep, ["role:362", "role:7"]);
  assert.deepEqual(o.overwrite, ["tool:5"]);
});

test("--keep defaults to an empty list", () => {
  assert.deepEqual(parsePromoteArgs(["--from", "dev:1@2", "--to", "prod:3"]).keep, []);
});
