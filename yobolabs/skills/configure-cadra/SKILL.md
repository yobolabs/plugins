---
name: configure-cadra
description: Use when creating, updating or managing CadraOS building blocks through the REST API, meaning agents, roles, skills, tools, teams, agentic boards, knowledge bases, guardrails and channels. Triggers include "link a board", "Notion board", "Jira board", "board_link", "create a CadraOS agent", "update a Cadra agent", "register a Cadra tool", "deploy agent", "publish board", "kb upload", or a /api/v1 CadraOS path.
---

# Configure CadraOS (agents, roles, skills, tools, teams, boards, KBs)

Create, update, and manage every CadraOS building block from the CLI through the
public REST API — the same operations the in-app copilot runs (`configure_agent`,
`configure_kanban_board`, `configure_knowledge`), but scriptable and reviewable.

Works identically in Claude Code, Codex, or a plain terminal: the helper is
dependency-free Node.

**Facts, not refusals; the single owner decides.** A tool, AI function, skill or role never
refuses on the agent's behalf and never tells the agent to refuse. It returns facts — what happened, why, and
what is possible next (`{status, reason, options|next}`) — and does the best deliverable it can: deliver
something rather than nothing. The conversation's single owner decides what to do with those facts. No skill,
role or tool text says "refuse", "reject", "do not proceed" or "stop" as a policy. The only stops that stay are
facts too: an auth/tenant error (`access_unavailable`), and money is spent only on the merchant's own tap or yes
(the tool posts the buttons and returns that fact). A guard that protects the merchant (an invented offer, a
made-up product) changes the data and returns the fact; it does not refuse the call. Reviewers block any change
that adds a refusal (gate G4). Enforced at the harness (one principle line on every agent) and in these skills,
not in a knowledge base. Full rule, hook and review checks: `agent-ops:agent-no-refusals`.

**Cadra sets no product limits on an org's agents; the org configures them.** Do not add a
cap, timer or truncation to an agent config to "be safe". Money, rate or safety caps need a `LIMITS.md` row
and a review (gate G8). Detail: `cadra:agents` → `agent-structure-best-practices.md` § Limits.

> **Scope.** This skill drives the product from the outside, over its public API.
> For work *inside* the platform — the ReAct loop, provider resolution, why an
> execution hangs, cadra-web/cadra-api code — use the `cadra` plugin
> (`cadra:agents`, `cadra:cadra-api`). Authoring config → here; debugging the
> runtime that consumes it → there.

**Two ways to work:**

| Mode | Use for | Command |
|------|---------|---------|
| **Imperative** | one-off changes, exploring | `cadra agent create '{…}'` |
| **Declarative** | the team's real workflow — definitions live in git | `cadra agent apply @agents/` |

Prefer **declarative** for anything a team maintains. `apply` is an idempotent
upsert keyed on `name`, so the same file re-applies cleanly to local, dev, and
prod.

## PROD agent changes need a review gate id (HARD RULE, hook-enforced)

Every change to a **prod** Cadra agent's config needs an approved review id from the agent architect
before it is written: a `cadra agent promote --apply`, a deploy-pointer move or a rollback. Dev needs no id.

1. Prove on dev first (N >= 3 real channel runs, execution ids).
2. Send ONE `agent-review:` request to the agents lead (`m-agents-lead-N`, check the chief-of-staff LEADS file; was m-agent-architect) (SendMessage) in the format of
   `_context/cadra/_specs/p152-agent-architecture/3-review-gate.md` §2: agent + live base release,
   one change, layer, dev proof ids, diff + undo file, root `+N/-M` chars, LIMITS row, lane approval.
3. On `APPROVED prod gate-YYYYMMDD-N`, put `AGENT_GATE=gate-YYYYMMDD-N` in the write command and
   `gate: gate-…` in your DEPLOY-LOCK row and release note. The id must be approved for prod in
   `_context/cadra/_specs/p152-agent-architecture/gate-log.md`. One id = one change, used once.

The monorepo hook `agent-gate-guard.py` denies a prod write without a valid id. A rollback through
the deploy-pointer (`action: rollback`) needs no id. A daily audit matches every prod release to a
gate-log row, so writes from scripts or the app UI are caught too. Standard the review checks:
`cadra:agents` -> `references/agent-structure-best-practices.md`.

Pinned-release cut, diff, deploy-pointer, spent-id handling, the ~5 min config cache and how to prove a turn: `references/prod-releases.md`. Spent id: ask the lead for a new one, never `AGENT_GATE_OVERRIDE`.
- **Read `references/gate-writes.md` before running any gated command** (a change with several writes or two gate ids, a harness change, secrets in a step script, footprint lines).

**The agents lead owns Cadra/Yobo agents:** improving and optimizing agents is the lead's
work. Message the lead for: (a) a review — a plan before you build an agent change, or the §2 request for a
prod id (dev proof ids go INSIDE that request); (b) a question about agent behaviour or troubleshooting;
(c) an idea or finding to improve or optimize an agent. Nothing else: no FYIs, no "built / deployed / proof
passed" updates, no captain or chief relays. Progress goes in your own task file; the lead reads the gate-log
and your §2. A code-only fix that does not change how an agent behaves needs no lead message.
Dev agents are release-pinned too: an edit changes HEAD only; a proof counts only if its run logs the changed version (`harness <uuid> vN`, `agent_executions.agent_version_id`).
  - A new msg-api conversation can continue an old Cadra session, which stays on its start release. Before counting a proof turn, read `agent_executions.agent_version_id` and the contextTokens of the 'Continuing existing session' row.

## Agent config: dev by you, prod by the release captain

- Agent config changes (roles, skills, tool rows, agent settings, prompts): your own session writes them on dev,
  undo file before, read-back after. Prod is a train item (`rel-agent`): the agents lead gives the GO for that
  sealed dev release and the release captain runs the promote (`dev-workflow:deploy` references/agents-promote.md).
- **Speed and cache contract on every agent write.** Before saving an agent, role, skill or tool change, check: root instructions within the agent's size budget (an index of skills, detail in skill references); tool text within budget, rarely used tools deferred; one model and one provider key for the whole chat path (root, roles, fallback); no preview models; nothing that rewrites earlier conversation text. Report each check as a fact in the write result; show a breach to the owner with the measured value, never save it silently.
- **Before touching a live prod agent:** a prod agent changes only by `cadra agent promote` from its proven dev twin (§ Promote a whole agent version), under a root `STATE.md` DEPLOY-LOCK row `cadra · prod agent <id>` (one session per agent at a time) with the current version/pin saved as the undo, then one real prod proof turn (`references/prod-releases.md` § Proof turns). The only direct prod write is a deploy-pointer rollback.
- Dev agent first, always.

- **Agent text is a promise.** A skill, KB doc or prompt line seeded to an environment names only the tools and capabilities that environment's running code has (check with a content grep on the running build). A part whose code is not live there waits, or ships with that clause removed and re-added with the code. A prod batch never adds root text that names a tool absent on prod. Why: a dead tool name makes the agent call a tool that is not there, and a capability the copilot promises a user is false.
  - Case: the content grep runs on the branch the target env deploys from (for a dev env, origin/develop of the app repo), one grep per code, fact or tool name the text adds. A hit only on the feature or release branch that built it means not live there: hold the save and cut them in the same window the code deploys.

## Promote a whole agent version, env → env (`cadra agent promote`, p151)

Every promote ends with `cadra agent diff` at parity (0 differing rows), or with every differing row named as an open item; a promote that leaves rows is not done.
- Model policy: remix roles, the teardown agent, Remix Product Discovery and every remix_* text AI function run `openai/gpt-6.1-sol` through the org OpenRouter row. Other agents keep their agreed model; image and video-input steps keep theirs. Moving any other agent is an ask to the owner.
- A promote keeps the TARGET role lock's provider and model. After every promote, read back each role lock's and agent's model and confirm it matches the policy above.

An agent reaches another environment as ONE new release that carries the whole proven source
release: its own config, harness, tools, skills, roles, delegates and channel profile. Never
hand-copy objects one at a time.

**Read `references/agent-promote.md` before any promote** (commands, what it refuses, clean-dry-run traps); compare two sides with `references/agent-diff.md`.

## Setup

| Env var | Purpose |
|---------|---------|
| `CADRA_BUILDER_API_KEY` | API key with the entity's `*:read/create/update/delete` (+ `publish`/`deploy`) permissions |
| `CADRA_API_URL` | cadra-web origin, no trailing slash — local `http://localhost:3000`, otherwise `https://<cadra-web-host>` (deployed origins are in `_ai/server/server-inventory.yaml`) |

**Get a key:** in CadraOS → profile menu → **API Keys** → create (shown once).
Keys are **org-scoped** — every call only sees and edits that key's organization.
The key inherits its **role's** permission set, so pick a role that has the verbs
you need — deploying an agent needs `agents:publish` *and* `agents:deploy`.

Define the wrapper as a **function** (a `VAR="node …"` alias breaks in zsh, which
does not word-split unquoted parameters):

```bash
cadra(){ node "${CLAUDE_PLUGIN_ROOT}/skills/configure-cadra/scripts/cadra.mjs" "$@"; }
cadra ping     # verify key + origin before anything else
```

Outside Claude Code (Codex, terminal, CI), point at the checked-out path instead
of `${CLAUDE_PLUGIN_ROOT}`.

Before minting a key read `references/api-keys.md`; on a 404 from a new origin read `references/errors-and-server.md`; before creating a tool credential read `references/tool-authoring.md`.

## Never guess a field name

The single most common failure is inventing a field. Two guards, in order:

```bash
cadra schema agent create     # live field contract from the server's OpenAPI
cadra agent get <id>          # an existing record — the ground truth
```

`references/entities.md` carries the **full** verified contract for each entity
(the OpenAPI subset is thinner than the real validator). Read it before authoring
anything non-trivial. A 400 prints the server's Zod `details` — read them.

## Commands

```
cadra ping | entities | schema <entity> [create|update] | docs

cadra <entity> list [--search S] [--limit N] [--offset N] [--<k> <v> …]
cadra <entity> find <name>                # name → id (substring, case-insensitive)
cadra <entity> get <id>
cadra <entity> create <json|@file>
cadra <entity> update <id> <json|@file>   # partial; PUT or PATCH picked per entity
cadra <entity> delete <id>
cadra <entity> apply <@file|@dir>         # idempotent upsert by name
cadra <entity> export [id] [--out FILE]   # dump as apply-able JSON

cadra agent deploy <id>                   # publish + activate (the full step)
cadra agent publish|activate|runs <id>
cadra agent set-tools  <id> '{"tools":[{"toolId":6387}]}'    # REPLACES
cadra agent set-skills <id> '{"skills":[{"skillId":12}]}'    # REPLACES
cadra board draft <id> <json|@file> | publish <id>
cadra kb    docs <id> | query <id> <json|@file>
cadra kb    upload <kbUuid|name> <file|dir>... [--archived] [--replace <documentUuid>]

--dry-run    print the request (or the upload plan), send nothing
--quiet      suppress the per-record apply log
```

Entities: `agent role skill tool team board kb prompt guardrail model provider
rule project workflow channel remote-agent decision-table webhook execution
artifact` — run `cadra entities` for the path map.

## The four things the team actually builds

An agent: read `references/agent-authoring.md` (deploy is a two-call step). A role: `references/roles.md`. A skill: `references/entities.md`. A tool: `references/tool-authoring.md`.

## Fleet tasks (yobo p37) — the Cadra half

Read `references/fleet-tasks.md` before creating, activating or debugging a fleet task: it fails silently on the Cadra half.

## Lifecycle rules that bite

- **Agents must be deployed.** `cadra agent deploy <id>` — a draft agent cannot be
  dispatched by a board lane or a team.
- **Boards are draft-then-publish.** New boards are draft v1. Edit with
  `board draft` (which **replaces** the whole definition — GET, mutate, PATCH
  back), then `board publish`. The Conductor only runs the published version.
  There is **no** board update or delete over REST.
- **Capability wiring is by numeric id, not uuid,** on `agent create/update`
  (`skillIds`, `toolIds`, `connectorIds`, `guardrailProfileIds`) — but
  `teamUuids` and `roleUuid` are uuids. Resolve with `cadra tool find <name>`.
- **Capability lists replace.** `set-tools`, `set-skills`, and the `*Ids` arrays
  all overwrite the full set — send everything the agent should keep.
- **Deleting is permanent.** There is no undo; `export` first.

## Reference

- **Read before editing any agent/role/skill/tool:** `cadra:agents` → `references/agent-structure-best-practices.md` (repo `cadraos/plugins`) — where behaviour lives (code / harness / Jev gate / tool / skill / role / root), prompt budget, N ≥ 3 proof, dev→prod content merge.
- `references/entities.md` — every entity: exact create/update fields, permissions, id semantics. **Read before authoring.**
  Also holds a skill create example.
- `references/agent-authoring.md` — writing a single agent that actually works.
  Read before writing a system instruction, adding a skill-reference task kind or an AI-function output field, or when a deployed agent is missing from a list.
- `references/multi-role-agents.md` — **structuring a big agent**: wear vs spawn, prompt budget, role/tool/connector boundaries, the master system instruction, the audit rubric.
  Read before splitting an agent into roles or creating a team.
- `references/roles.md` — roles, product roles, golden locks, spawning.
  Also role structured output. Read before creating or changing a role.
- `references/tool-authoring.md` — API/MCP/WEBHOOK tool definitions.
  Also tool credentials. Read before creating or changing a tool or its credential.
- `references/agent-diff.md` — `cadra agent diff`; read before comparing an agent across environments or calling a regression new.
- `references/agent-promote.md` — promote and clone rules; read before any promote, clone refresh, held-out commit port or new run-rule key.
- `references/prod-releases.md` — **prod agent changes**: pinned-release cut/diff/deploy-pointer, gate-id traps, config cache, proof turns.
  Read before changing a prod agent, cutting a release or a channel profile.
- `references/gate-writes.md` — gated commands, gate ids, footprint lines, the gate log; read before running any gated or footprint-checked command.
- `references/release-guards.md` — footprint guard and tool copies; read when a release is refused or before moving tool text between app and Cadra.
- `references/session-writes.md` — writes through a signed-in browser session; read before any such write or an org switch.
- `references/api-keys.md` — keys are full org admin and are minted only on the API Keys page; read before minting, using or revoking a key, or judging a provider key.
- `references/errors-and-server.md` — error codes and newer server routes; read on any 4xx, 5xx or route 404.
- `references/knowledge-bases.md` — `cadra kb upload`; read before uploading to a knowledge base.
- `references/fleet-tasks.md` — yobo fleet tasks and tap tools; read before creating, activating or debugging one.
- `references/board-linking.md` — link a board to Notion or Jira; read before linking a board.
- `references/recipes.md` — git-backed definitions, promoting local → dev, Codex usage.
  Also the auditor `scripts/audit.mjs`. Read before seeding an environment or auditing what exists.
- `scripts/audit.mjs` — the auditor (`--help` for checks and flags).
- Live OpenAPI: `GET {CADRA_API_URL}/api/v1/docs`.
