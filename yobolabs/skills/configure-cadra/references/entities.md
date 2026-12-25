# CadraOS entity contracts

## Contents

- [The update verb is not uniform](#the-update-verb-is-not-uniform)
- [agent → `/api/v1/agents`](#agent--apiv1agents)
- [role → `/api/v1/roles`](#role--apiv1roles)
- [skill → `/api/v1/skills`](#skill--apiv1skills)
- [tool → `/api/v1/tools`](#tool--apiv1tools)
- [team → `/api/v1/teams`](#team--apiv1teams)
- [board → `/api/v1/board-configs`](#board--apiv1board-configs)
- [kb → `/api/v1/knowledge-bases`](#kb--apiv1knowledge-bases)
- [prompt → `/api/v1/prompts`](#prompt--apiv1prompts)
- [guardrail → `/api/v1/guardrails`](#guardrail--apiv1guardrails)
- [The rest](#the-rest)
- [Verified coverage gaps](#verified-coverage-gaps)
- [Item routes take the uuid, not the numeric id](#item-routes-take-the-uuid-not-the-numeric-id)
- [Fields no REST verb can set](#fields-no-rest-verb-can-set)
- [Skill create example](#skill-create-example)
- [Which verb update sends](#which-verb-update-sends)

The **authoritative** create/update contract for each entity, taken from the
server-side validators (`src/extensions/<entity>/schemas.ts` in cadra-web), not
from the OpenAPI doc — the OpenAPI at `/api/v1/docs` is a hand-maintained subset
and lists fewer fields than the validator accepts.

Verification order when something 400s:

1. Read the `details` the helper prints — it is the raw validator error.
2. `cadra schema <entity> create` — live, but partial.
3. `cadra <entity> get <id>` on a record that already works — ground truth.
4. This file.

Common to every entity: responses use `{ success, data }` (the helper unwraps
`data`); `limit` and pagination params vary per route; every key is org-scoped.

## The update verb is not uniform

Verified against the routes themselves. Sending the wrong verb returns a bare
**405 with an empty body** — no error code, no message. The helper picks
correctly; hand-rolled `curl` does not.

| Update verb | Entities |
|---|---|
| **PUT** | agent, skill, tool, team, kb, prompt, guardrail, model, rule, project, workflow, decision-table |
| **PATCH** | role, channel, remote-agent |
| **neither** | board (`/board-configs/{uuid}` is GET-only — edit via `draft`, then `publish`) |

Validation failures come back as **422 `VALIDATION_ERROR`** with a per-field
`errors` map, not 400.

---

## agent → `/api/v1/agents`

Permissions: `agents:read` / `agents:create` / `agents:update` / `agents:delete`.
`POST` validates with `createAgentSchema` directly.
`/api/v1/agents/{id}` routes take the agent uuid (`getAgentByUuidSchema`); a numeric agent id returns 422 Invalid uuid. Look up the uuid first.

| Field | Req | Type / range | Default |
|---|---|---|---|
| `name` | ✅ | string ≤200 | |
| `agentType` | | `ORCHESTRATOR` \| `SPECIALIST` | `SPECIALIST` |
| `description` | | string ≤2000 | |
| `systemInstruction` | | string ≤50000 | |
| `roleUuid` | | uuid — pre-fills everything from a role | |
| `roleTemplate` | | string ≤100 (legacy label) | |
| `taskTypes` | | string[] ≤50 | `[]` |
| `modelProvider` | | string ≤100 | `google` |
| `modelId` | | string ≤100 | `gemini-3-flash-preview` |
| `temperature` | | number 0–2 | `0.7` |
| `thinkingBudget` | | number 1–100 | `5` |
| `maxTokens` | | number 1000–500000 | `4096` |
| `upfrontRag` | | boolean — force RAG before the loop instead of JIT | `false` |
| `outputSchema` | | JSON Schema — structured output | |
| `skillIds` | | **number[]** (numeric ids, not uuids) | |
| `toolIds` | | **number[]** | |
| `connectorIds` | | **number[]** — grants every tool of each connector | |
| `guardrailProfileIds` | | **number[]** | |
| `teamUuids` | | **uuid[]** | `[]` |
| `workspaceId` | | int — defaults to the creator's personal workspace | |
| `memoryEnabled` | | boolean | `false` |
| `memoryScope` | | `isolated` \| `org` | `isolated` |
| `memoryExtractionModel` | | string ≤100 | `gpt-4o-mini` |
| `memoryRetrievalTopK` | | int ≤50 | `20` |
| `memoryMaxObservationsPerPeer` | | int ≤1000 | `500` |
| `memoryConsolidationThreshold` | | int ≤200 | `50` |
| `memoryProfileEnabled` | | boolean | `false` |

**Mixed id types is the #1 trip-up**: capability arrays are numeric ids,
`teamUuids`/`roleUuid` are uuids.

### Agent sub-routes (all take the agent **uuid**)

| Route | Method | What it does |
|---|---|---|
| `/{uuid}/publish` | POST | draft → `deployed` + status `ACTIVE`. Permission `agents:publish`. |
| `/{uuid}/deploy` | POST | **activate only** — 412s unless already published. Permission `agents:deploy`. Misnamed; `publish` is the one that makes a new agent runnable. |
| `/{uuid}/tools` | POST | replace the tool assignments: `{"tools":[{"toolId":6387,"isEnabled":true}]}` |
| `/{uuid}/skills` | POST | replace the skill assignments: `{"skills":[{"skillId":12}]}` |
| `/{uuid}/runs` | GET | recent executions |
| `/{uuid}/execute` | POST | run the agent |

There is **no GET** on `/tools` or `/skills` — read the grants from
`agent get <uuid>` (`tools[]` / `skills[]` on the record).

`cadra agent deploy` issues publish-then-activate, which is what the UI's Deploy
button does.

---

## role → `/api/v1/roles`

Permissions: `agents:read` / `agents:create` / `agents:update` / `agents:delete`
(roles are governed by the agents permission family). Item route is **PATCH**
(PUT accepted as an alias).

List query: `limit`, `offset`, `search`, `source=all|platform|org`,
`agentType`, `spawnableOnly=true` (product roles only). The list payload is
`{ roles: [...], total }`.

| Field | Req | Type | Default |
|---|---|---|---|
| `name` | ✅ | string ≤200 | |
| `description` | | string ≤2000 | |
| `icon` | | string ≤100 | |
| `agentType` | | `ORCHESTRATOR` \| `SPECIALIST` \| `ROLE` | `SPECIALIST` |
| `systemInstruction` | | string ≤50000 | |
| `modelProvider` | | string ≤100 | |
| `modelId` | | string ≤200 | |
| `temperature` | | number 0–2 | |
| `maxTokens` | | number 1000–500000 | |
| `taskTypes` | | string[] ≤50 | `[]` |
| `toolIds` | | number[] | `[]` |
| `outputSchema` | | object \| `null` — JSON Schema; `null` clears (p81) | |

Roles carry a lot more state than they accept on create (uuid capability presets,
golden locks, the versioned method prompt) — see `roles.md`.

`outputSchema` needs p81 on the origin (not yet on `develop`, not on prod; without it
create and update drop it silently). With p81 it is bounds-checked (400
`"<CODE>: <detail>"` in `error.message`), 403 on a Core role, and live only after
promote. `get` returns it, `list` omits it. See `roles.md` → *Structured output*.

---

## skill → `/api/v1/skills`

Permissions: `skills:*`. A skill is a **prompt template**, not code.

| Field | Req | Type |
|---|---|---|
| `name` | ✅ | string ≤200 |
| `template` | ✅ | string ≤50000 — the prompt body, `{{var}}` placeholders |
| `description` | | string ≤1000 |
| `inputs` | | string[] ≤50 — the variable names used in `template` |
| `knowledgeBaseId` | | int |
| `category` | | string ≤100 |

Forgetting `template` is the most common 400 on this entity.

### Skill gotchas — visibility, loading and write traps

- **What the model sees up front.** The skill `description` is the **only always-visible** skill text. The `template` and the reference files load **on demand** (the model calls `activate_skill` / `read_skill_file`). Put the trigger conditions in `description`; anything the model must know before it decides to load the skill belongs there too.
- **Reference files have no REST route.** Add or replace them through tRPC `skills.files.put` from a signed-in browser tab (use the browser agent profile, and **restore the org afterwards** if you switched it). Uploading one reference file keeps the others. `skills.files.put` takes `{ skillUuid, expectedCurrentVersion, files: [{ path, text }] }` (read `currentVersion` from `skills.files.list` first) and creates a new skill version; read back with `skills.files.get` (field `content`).
- **`POST /agents/{uuid}/skills` REPLACES the whole list.** Re-GET the agent, then send the current skills plus the new one.
- **`PUT /skills/{uuid}` and tRPC `skills.update` need `baseVersion`** (optimistic concurrency). Without it: 400 zod `baseVersion Required`. Read the current version first. Reference files go through `skills.files.put` with `expectedCurrentVersion`, one version per call.
- **A template-only skill version inherits the previous version's files.** Its `files_manifest` is NULL, and `skills.files.list {version}` still lists them. That is not a lost file.
- **Prod may lack lock-skill pre-activation.** Then a skill template never reaches a prod role spawn unless the role activates the skill. Check the `Role skills pre-activated from lock` log on the target env before you rely on a template rule.
- **A spawned role reads a lock skill's files only when its golden lock froze them.** A lock that froze the skill's file manifest gives the spawned role `read_skill_file` for those files; an older lock, or a skill with no files, gives none. After adding or changing a skill's files, re-promote the role (new lock) and name the file in the tool result that needs it. A must-follow rule still belongs in the tool schema or a short role line.
- Delete a Cadra skill by its uuid: `cadra skill delete <numericId>` returns nothing and leaves the row. Read the row back to confirm it is gone.
- **An agent save can be a whole-agent PUT.** When several lanes share one agent, send partial updates (for example only `harnessId`) so you do not overwrite another lane's fields.

---

## tool → `/api/v1/tools`

Permissions: `tools:*`. Full authoring guide in `tool-authoring.md`.

| Field | Req | Type | Default |
|---|---|---|---|
| `name` | ✅ | string ≤200 | |
| `implementation` | ✅ | `API` \| `MCP` \| `WEBHOOK` | |
| `description` | | string ≤1000 | |
| `category` | | `INTERNAL` \| `EXTERNAL` \| `DATA` | `EXTERNAL` |
| `endpoint` | | URL (single-endpoint form) | |
| `method` | | `GET` \| `POST` \| `PUT` \| `PATCH` \| `DELETE` | |
| `schema` | | JSON Schema of the tool's parameters | |
| `endpoints` | | endpoint[] (multi-endpoint form) | `[]` |
| `mcpConfig` | | see `tool-authoring.md` | |
| `agentInstructions` | | string ≤50000 — when/how the agent should call it | |
| `authCredentialId` | | int — a stored credential | |
| `viewPath` | | root-relative path with exactly one `{uuid}` or `{id}` | |
| `isActive` | | boolean | `true` |
| `isGlobal` / `isEnabled` / `targetOrgId` | | backoffice-only | |

---

## team → `/api/v1/teams`

Permissions: `teams:*`. Routed through the tRPC bridge, so validation errors come
back from the tRPC layer.

| Field | Req | Type |
|---|---|---|
| `name` | ✅ | string |
| `description` | | string |
| `leadAgentUuid` | | uuid |
| `memberAgentUuids` | | uuid[] |
| `defaultGuardrailProfileUuid` | | uuid |

List query: `limit` (≤100), `offset`, `search`, `isActive`,
`orderBy=name|createdAt`, `orderDir=asc|desc`.

Members must be **deployed** agents.

---

## board → `/api/v1/board-configs`

Permissions: `board_config:read/create/update/delete/publish`.

Create takes `{ name, description? }` and yields **draft v1**. The lifecycle
definition is edited separately:

- `PATCH /{uuid}/draft` — **replaces** the whole draft definition. Always
  GET → mutate → PATCH back; never send a partial.
- `POST /{uuid}/publish` — draft → published. The Conductor executes the
  **published** version only.

A lane handler is `{ "type": "cadra_agent" | "remote_agent" | "none", … }`; a
lane `trigger` is `event` (card enters the lane) or `scheduled` (swept on the
board `cadence`). Confirm `BoardDefinition` / `BoardStage` / `BoardHandler`
shapes at `/api/v1/docs`.

Note: this list route returns `{ configs: [...] }`, not `{ items }` — the helper
normalizes it.

---

## kb → `/api/v1/knowledge-bases`

Permissions: `knowledgeBase:*`. A key that cuts agent releases can lack `knowledgeBase:update`: its KB upload gets 403, so use a key that holds the verb.

| Field | Req | Type |
|---|---|---|
| `name` | ✅ | string ≤200 |
| `embeddingModel` | ✅ | string (e.g. `text-embedding-3-small`) |
| `vectorDB` | ✅ | string (e.g. `pgvector`) |
| `description` | | string ≤1000 |

Extra ops: `GET /{id}/documents`, `POST /{id}/query`, `POST /{id}/documents` (upload).

**Upload — `POST /{id}/documents`, `multipart/form-data`, one file per request.**
`cadra kb upload` drives it; see SKILL.md → *Knowledge bases*.

| Field | Req | Value |
|---|---|---|
| `file` | ✅ | the document; its filename is the document name. Text formats only (`md txt csv json jsonl yaml yml log`), ≤ 4 MiB; body ≤ 4 MiB + 64 KiB |
| `source_path` | | relative display path, e.g. `docs/guide.md`; defaults to the filename |
| `archived` | | `"true"` \| `"false"`; omitted = format default (AI session transcripts archive), or the current value on a replace |
| `documentUuid` | | replace that document instead of adding one |

- Permission: `knowledgeBase:update` on the key, **and** the key's creator must be an
  active member of the org with `knowledgeBase:update` (rechecked per request). A key with
  no creator → `403 {"error":"api_key_has_no_owner"}`.
- `202 {"success":true,"data":{"documentUuid","generation","status":"queued"}}`.
- Upload errors are **flat** — `{"error":"<code>"}`: `invalid_input` 400,
  `permission_denied` 403, `scoped_not_found` 404, `embedding_stamp_mismatch` 409,
  `size_limit` 413, `unsupported_content` / `credential_detected` / `source_untrusted` 422,
  `service_updating` / `provider_unavailable` / `dependency_unavailable` 503. The key gates
  before it (401 bad key, 403 missing `knowledgeBase:update`, 422 malformed kb uuid, 429)
  use the usual `{"success":false,"error":{"code",…}}` shape.
- A JSON body still reaches the pre-p76 contract (pre-uploaded S3 paths), which the
  server refuses with `use_finalize` once the p76 schema exists — do not use it.

---

## prompt → `/api/v1/prompts`

- **New AI function version on dev:** from a signed-in dev tab, `prompt.update {uuid, systemPrompt}` (it merges over the prompt row, so first check the row equals the golden version), then `prompt.getVersions {promptUuid}` for the new id and `prompt.setGoldenVersion {promptUuid, versionId}`. A UI-minted API key lacks `prompt:update`. Undo = setGoldenVersion back to the old id.

Permissions: `prompt:*`. **Identity field is `title`, not `name`** — `find` and
`apply` key on `title` for this entity.

| Field | Req | Type |
|---|---|---|
| `title` | ✅ | string ≤200 |
| `content` | ✅ | string ≤100000 |
| `description` | | string ≤2000 |
| `systemPrompt` | | string ≤50000 |
| `category` | | string ≤100 |
| `tags` | | tag[] ≤20 |
| `variables` | | variable[] ≤50 |

AI function (prompt) traps:

- **An empty answer is a refusal.** When a prompt line already asks for the whole output and the model still returns an empty list or empty text, add an output-schema floor (`minItems: 1`, `minLength: 1`) and one line saying the whole plan is always returned. More prompt words alone did not fix it.
- **`prompt_executions.response` is a preview of at most 20,000 characters.** Long outputs are cut there, so counts read from it are lower bounds. Read the caller's stored full text before calling something dropped.
- **A failed run keeps its provider reason.** The run read returns `providerReason` (finish reason, native finish reason, refusal, error or HTTP status and cause), `provider` and `model`; a synchronous failure throws with `details.executionId` and `details.providerReason`.
- **The vision cap counts declared image parameters, not images:** at most 6 image parameters per function, and one image parameter takes a list of up to 100 uuids.
- **Test runs from a browser tab:** the tab's script state can reset mid-run. Send `aiFunctions.testRun` with an `idempotencyKey` and poll `prompt_executions` by that key. A prod prompt publish needs the gate id on its command.

---

## guardrail → `/api/v1/guardrails`

Permissions: `guardrails:*`. A guardrail *profile* is attached to agents via
`guardrailProfileIds`, or to a team as its default.

| Field | Req | Type | Default |
|---|---|---|---|
| `name` | ✅ | string ≤200 | |
| `description` | | string ≤5000 | |
| `piiRedaction` | | boolean | `true` |
| `profanityFilter` | | boolean | `true` |
| `bannedTopics` | | string[] ≤50 | `[]` |
| `humanApprovalTrigger` | | `NEVER` \| `ALWAYS` \| `ON_HIGH_RISK` … | `NEVER` |
| `maxCostPerRun` | | number ≤10000 (USD) | |
| `apiCallBudget` | | int ≤10000 | |
| `tokenLimit` | | int ≤1000000 | |
| `timeLimitSeconds` | | int ≤86400 | |
| `compactionThreshold` | | number 0.01–0.99 | |
| `historyWindowPct` | | number 0.01–0.99 | |
| `isDefault` | | boolean | `false` |
| `isActive` | | boolean | `true` |

---

## The rest

Same generic verbs, contracts via `cadra schema <entity> create`:

| Alias | Path | Permission family |
|---|---|---|
| `model` | `/models` | `model:*` |
| `provider` | `/providers` | `providers:read` |
| `rule` | `/rules` | `rules:*` |
| `project` | `/projects` | `projects:*` |
| `workflow` | `/workflows` | `workflow:*` |
| `channel` | `/channels` | `channel:*` |
| `remote-agent` | `/remote-agents` | `remote_agents:*` |
| `decision-table` | `/decision-tables` | `decisioning:*` |
| `webhook` | `/webhooks` | — |
| `execution` | `/executions` | read-mostly |
| `artifact` | `/artifacts` | read-mostly |

`provider` is read-only over REST — provider **credentials** are configured in
the app, never through this helper.

---

## Verified coverage gaps

Full verb sweep against a **production** origin (2026-08-14). Everything not listed
here passed: `ping`, `entities`, `docs`, `schema`, `--dry-run`, `--quiet`, `list`
(20 entities), `find`/`get`/`export`, `create`, `update`, `set-tools`, `set-skills`,
`deploy`, `runs`, `apply` (idempotency confirmed), `delete`, `kb list`/`docs`,
`board list`.

| Entity / verb | Status | Detail |
|---|---|---|
| **wardrobe (worn/spawn roles)** | ✗ no REST at all | Write path is tRPC `agents.assignRole` (`src/extensions/agents/router.ts`). The only REST surface is `GET /api/v1/internal/agents/{uuid}/worn-roles` — **internal-key**, not a builder key. `assignWornRoleSchema` carries no `mode`, so wear-vs-spawn is a separate p53 tRPC call. Over REST, attaching roles cannot be scripted. From a signed-in app tab on the agent's org, tRPC `agents.assignRole`, `agents.removeRole {agentUuid, roleUuid}` (returns `removed:true`), `agents.setRoleMode` and `agents.setRolePin` work. A removed role leaves the pinned release until the next release cut. |
| `project` | ✗ broken | `404 INTERNAL_ERROR: No procedure found on path "projects,list"` — the route bridges to an unregistered tRPC procedure. |
| `artifact list` | ✗ 404 | `src/app/api/v1/artifacts/` contains only `[artifactId]`; there is no collection route, though `artifact` is listed as an entity. |
| `rule`, `decision-table` | ⚠ ungrantable | Routes demand `rules:read` / `decisioning:read`. `src/permissions/registry.ts` defines only `rule:read` (**singular**) and `copilot:configure_decisioning` — so **no role can grant them** and no UI-minted key reaches these entities. Both work the instant the slug exists (proved by writing it straight into `api_keys.permissions`, which is what `validateApiKey` reads). |
| `kb query` | ✗ retired | `503 SERVICE_UNAVAILABLE` — "Direct knowledge-base vector search over this REST endpoint has been retired. Use an agent with the knowledge base attached (native retrieval via cadra-api)." |

⚠ The permission families in *The rest* table above are aspirational for three
rows: `rule → rules:*`, `project → projects:*`, `decision-table → decisioning:*`
name families the registry does not define.

**Environments drift.** A deployed origin can sit many commits behind the branch
these docs are written against — a route that exists in the repo may still 404 in
production. `cadra ping` does not detect it. Probe the specific route
unauthenticated before concluding a payload is wrong: **404 = route absent from
that origin, 401 = route present.**

## Item routes take the uuid, not the numeric id

`get` / `update` / `delete` on an item route return `422 VALIDATION_ERROR
(Invalid uuid)` when handed the numeric id that `list` prints. `find` already
returns the **uuid** in its `id` field, so `find` → `get` chains correctly.
Numeric ids are for the capability arrays (`skillIds`, `toolIds`, `connectorIds`)
and for `set-tools` / `set-skills` — nowhere else.

## Fields no REST verb can set

`iterationLimit` and `maxSubtasks` appear in **neither** `createAgentSchema` nor
`updateAgentSchema`, and have no `.tsx` surface anywhere in the app — the DB or the
p49 config-io import are the only paths. Worse, the v1 route docblock
(`src/app/api/v1/agents/route.ts`) documents `iterationLimit (1-10, default 3)`
as if it were accepted; it is **silently stripped**, and real orchestrators run
values above that documented maximum. An orchestrator created over REST therefore
inherits the default and stalls part-way through a delegation round-trip.

**Role `outputSchema`** is the same shape of gap on any origin without p81 (every
deployed origin today): `POST`/`PATCH /api/v1/roles` return 200/201 and store
nothing. p81 (cadra-web `feature/p81-role-config-panel`, not yet merged) makes it a
real, bounds-checked field. Details in `roles.md` → *Structured output*.

**`channelProfile`** (per-agent channel notices and copy keys such as `messages.notices.wrongLine`, `opt_out.*`): `PUT /api/v1/agents/{uuid}` returns 200 and **silently ignores** it. Write it with **`PATCH /api/v1/agents/{uuid}/channel-profile`** `{ messages: { "<key>": { "en": "…" } }, expectedVersionId: <versionId from GET> }`: it **merges** the named keys (others kept), saves a new profile version, and needs `agents:update`. (Older path: tRPC `agents.saveChannelProfile { agentUuid, profile }`, whole profile.)
- **Live at once only while the deployed release carries no channel profile.** The runtime reads the release snapshot's `channelProfile` first and the live column only when the release has none; with one, the change reaches runs only through a release cut (`prod-releases.md`, channel copy). `POST /agents/{uuid}/messages/render { key, lang }` reads the live profile — prove a copy change there with the *consuming app's* runtime key. A later release cut from an older snapshot can revert the key: tell whoever cuts that agent next which profile version to carry, and re-check after.
- **Diff before/after `messages`** and confirm only your keys changed; save the before-file as the undo.
- The PATCH also saves an agent **snapshot** version (`agent_versions.kind = snapshot`) without moving `deployed_version_id`; the next release cut from the working copy carries the keys.
- A runtime key without `agents:update` gets `403 INSUFFICIENT_PERMISSIONS`. With no write key for that env, run cadra-web's `saveChannelProfile` (versions-repository) in a script from an origin/develop worktree: stub `server-only` (`NODE_OPTIONS=--require <stub>`), and set `INTERNAL_API_DATABASE_URL` too or it fails "Privileged database client is not available"; guard the DB host.

**Harness settings** (`numbers`, `policy`, `texts`) have no REST route: tRPC `harnesses.get`, `harnesses.usage` (which agents share it, check before changing a shared harness) and `harnesses.update {uuid, numbers?, texts?, policy?}` (system user only). `numbers` and `texts` each **replace the whole object**, so send the full current value with your edit merged in; `policy` merges (`unset` removes keys). Unknown keys are refused by the harness guard. Each update mints a new harness version; a pinned agent runs it only after a release cut pins it. A harness's name does not tell its values (a name can still describe a setting changed versions ago): read the current version's `numbers`, never the name.

**Em/en dashes never reach the user (since 2026-10-15).** cadra-api rewrites every em dash and en dash in what any agent sends the user (reply, stream, status lines, paused reply) into plain punctuation; code and URLs are left alone. There is no switch. Write prompts and copy without them anyway, so stored text and what the user reads match.

## Which org a REST key writes, and what REST cannot create (2026-11-06)

- **A Cadra REST key acts in ONE org.** The dev Yobo key (vault route `cadra-dev-yobo`, field `api_key`) is org 4. REST
  refuses ids that belong to another org (agent, tool, credential), so a cross-org link fails with not-found, not 403.
  Read the key's org first (list its agents and check `orgId`) before planning writes.
- **Schedules and credentials have no public REST create.** Create them through the internal/copilot routes or a
  cadra-web service script (`SchedulesRepository`), run from an origin/develop worktree. That script needs
  `INTERNAL_API_DATABASE_URL` as well as `DATABASE_URL` (privileged client); guard the DB host before writing.
- A tool row inserted by raw SQL has no version until an UPDATE: see `cadra:agents` → `references/tools.md` →
  *A tool UPDATE mints a version by trigger*.

## Skill create example

### Skill

A skill is a **prompt template** an agent can be granted. `template` is required —
omitting it is a 400.
Delete a skill by its uuid and read the row back (`references/entities.md`).

```bash
cadra skill create '{
  "name": "Summarize Thread",
  "description": "Condense a comment thread",
  "template": "Summarize the following thread in {{maxBullets}} bullets:\n\n{{thread}}",
  "inputs": ["thread", "maxBullets"],
  "category": "content"
}'
```

## Which verb update sends

**`update` verb is not uniform across the API.** Most item routes implement
**PUT**; `role`, `channel` and `remote-agent` implement PATCH; `board` implements
neither. The helper sends the right one — hitting the wrong verb by hand returns
a bare **405 with an empty body**.
