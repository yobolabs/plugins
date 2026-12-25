# Recipes

## Contents

- [Definitions in git (the intended team workflow)](#definitions-in-git-the-intended-team-workflow)
- [Seeding a new environment from an existing one](#seeding-a-new-environment-from-an-existing-one)
- [Renaming](#renaming)
- [Auditing what exists](#auditing-what-exists)
- [Using this from Codex or a plain terminal](#using-this-from-codex-or-a-plain-terminal)
- [CI / scripted use](#ci--scripted-use)
- [Safety](#safety)

## Definitions in git (the intended team workflow)

Keep one JSON file per record. `apply` upserts by name, so the same tree applies
to local, dev, and prod.

```
cadra-config/
  agents/    drafting-agent.json  research-agent.json
  roles/     researcher.json
  skills/    summarize-thread.json
  tools/     get-customer.json
```

```bash
cadra tool  apply @cadra-config/tools/      # tools first — agents reference them
cadra skill apply @cadra-config/skills/
cadra role  apply @cadra-config/roles/
cadra agent apply @cadra-config/agents/
```

Order matters: a thing must exist before something references it. Tools and
skills → roles → agents → teams → boards.

Review before applying:

```bash
cadra agent apply @cadra-config/agents/ --dry-run
```

## Seeding a new environment from an existing one

```bash
# source
export CADRA_API_URL=http://localhost:3000 CADRA_BUILDER_API_KEY=$LOCAL_KEY
cadra tool  export --out /tmp/tools.json
cadra agent export --out /tmp/agents.json

# target
export CADRA_API_URL=https://<cadra-web-host> CADRA_BUILDER_API_KEY=$DEV_KEY
cadra tool  apply @/tmp/tools.json
cadra agent apply @/tmp/agents.json
```

**Numeric ids do not survive the hop.** `skillIds` / `toolIds` /
`connectorIds` / `guardrailProfileIds` are per-environment. Strip them from the
export, apply, then re-resolve in the target:

```bash
cadra tool find "Get Customer"      # → the target's id
cadra agent update <agentId> '{"toolIds":[<targetId>]}'
```

Roles avoid this entirely if you use `toolUuids` / `skillUuids` /
`knowledgeBaseUuids` instead — see `roles.md`.

## Renaming

`apply` keys on name, so renaming in the file **creates a second record** rather
than renaming the first. Rename through the id:

```bash
cadra agent find "Old Name"
cadra agent update <id> '{"name":"New Name"}'
```

…then update the filename and the `name` in the file to match.

## Auditing what exists

```bash
cadra agent list --limit 100 | jq '[.items[] | {name, visibility, modelId}]'
cadra tool  list --isActive false | jq '[.items[].name]'      # disabled tools
cadra agent tools <id>                                        # what one agent can call
```

List payload shapes differ per entity (`items`, `configs`, a bare array). `find`
and `apply` normalize this; raw `list` output does not.

`list` tells you what is there; it does not tell you whether it is sound. The
bundled auditor answers the second question — read-only, exit 1 on any error, so it
doubles as a CI gate:

```bash
node "${CLAUDE_PLUGIN_ROOT}/skills/configure-cadra/scripts/audit.mjs"
node "${CLAUDE_PLUGIN_ROOT}/skills/configure-cadra/scripts/audit.mjs" --json
node "${CLAUDE_PLUGIN_ROOT}/skills/configure-cadra/scripts/audit.mjs" --only role-description,role-overlap
```

Eight checks over agents, roles, tools and teams: role description discipline,
routing overlap, spawnability, prompt budget, tool legibility, dead agents,
duplicate names, unresolvable model providers. The routing checks mirror
cadra-web's own publish-time lint — same markers, same stopwords, same 0.50
threshold — so a finding here is the finding the platform will report.

Work the report in order: **descriptions → overlap → budget.** Overlap results are
meaningless until descriptions pass (a role with no when-to-use never overlaps).

## Using this from Codex or a plain terminal

The helper has no Claude-specific dependency. Point at the checked-out path:

```bash
# <plugin-root> = this plugin's installed directory. Inside Claude Code that is
# ${CLAUDE_PLUGIN_ROOT}; elsewhere, resolve it once and hardcode nothing else.
cadra(){ node "<plugin-root>/skills/configure-cadra/scripts/cadra.mjs" "$@"; }
export CADRA_API_URL=https://<cadra-web-host>     # or http://localhost:3000
export CADRA_BUILDER_API_KEY=<api-key>
cadra ping
```

For Codex, put that function plus a pointer to this skill's `SKILL.md` and
`entities.md` in the repo's `AGENTS.md`, so the model has the field contracts
without re-deriving them.

**Do not assume Codex has this skill installed.** Codex keeps its own marketplace
clones, separate from Claude Code's, under a temp path — they lag, and they do not
necessarily include the marketplace this skill ships in. The `AGENTS.md` route
above needs no plugin install and is the one to rely on; check the skill into the
repo (or vendor `cadra.mjs`) if Codex must work offline from the marketplace.

## CI / scripted use

```bash
set -euo pipefail
cadra agent apply @cadra-config/agents/ --quiet
```

Every command exits non-zero on failure, prints the server's validation
`details` on a 400, and writes progress to stderr — so stdout stays clean JSON
for `jq`.

## Safety

- `delete` is permanent. `export` first, or set `isActive: false` instead.
- A key is scoped to one org. Double-check `CADRA_API_URL` and which key is
  exported before an `apply` — the same command against prod is not a drill.
- `--dry-run` prints the exact request for every write in the batch.
