# Authoring a CadraOS tool

## Contents

- [Single-endpoint API tool](#single-endpoint-api-tool)
- [Multi-endpoint API tool](#multi-endpoint-api-tool)
- [MCP tool](#mcp-tool)
- [Making results clickable — `viewPath`](#making-results-clickable--viewpath)
- [Testing](#testing)
- [Gotchas](#gotchas)
- [Create a tool and its credential](#create-a-tool-and-its-credential)

A tool is what lets an agent do something outside the model. Three
`implementation` kinds; pick by how the capability is reached.

| `implementation` | Reached by | Use for |
|---|---|---|
| `API` | direct HTTP call the runtime makes | REST endpoints you control or consume |
| `MCP` | an MCP server (stdio / HTTP / websocket) | an existing MCP toolset |
| `WEBHOOK` | fire-and-forget POST | notifications, triggers with no useful response |

`category` is `INTERNAL` (Cadra's own surfaces), `EXTERNAL` (third-party), or
`DATA` (reads a datastore). It drives grouping and some policy — set it honestly. An `INTERNAL` tool with no `authCredentialId` is sent the platform's internal-key header; a tool with a stored credential is not, and neither is an `EXTERNAL` tool with its own base URL, so an app route that expects the internal key answers 401. Check category and credential before blaming the key.

## Single-endpoint API tool

The simplest and most common shape:

```json
{
  "name": "Get Customer",
  "description": "Fetch one customer record by id",
  "implementation": "API",
  "category": "EXTERNAL",
  "endpoint": "https://api.example.com/customers/{id}",
  "method": "GET",
  "schema": {
    "type": "object",
    "properties": {
      "id": { "type": "string", "description": "Customer uuid" }
    },
    "required": ["id"]
  },
  "agentInstructions": "Use to fetch ONE customer by id. Never call it to list customers. If it 404s, report that the customer does not exist — do not guess.",
  "authCredentialId": 4
}
```

- `schema` is the **JSON Schema the LLM fills in**. Every property needs a
  `description` — that text is the only thing the model sees explaining the
  parameter. Mark `required` accurately; optional-everything schemas produce
  empty calls. A required field the user cannot know gets invented by the model (a required source URL was filled with a made-up site): make it optional, or say where the model finds it.
- `agentInstructions` is where call-time policy lives (when to call, when not to,
  what to do on failure). Keep it out of the agent's system instruction so it
  travels with the tool.
  - On an agent with code mode on, a script-only tool is shown by the first sentence of its description alone (a single-endpoint tool: its endpoint description). Put what the model needs to call it right (its action ids, its required input) in that one sentence; agentInstructions and later sentences reach the model only through get_tool_info.
- `authCredentialId` points at a stored credential. **Never inline a key** into
  `endpoint` or `headers`.

## Multi-endpoint API tool

One tool, several operations — the agent picks the endpoint by `name`:

```json
{
  "name": "Customers",
  "implementation": "API",
  "endpoints": [
    {
      "id": "get-customer",
      "name": "getCustomer",
      "method": "GET",
      "path": "https://api.example.com/customers/{id}",
      "description": "Fetch one customer by id",
      "parameters": { "type": "object", "properties": { "id": {"type":"string"} }, "required": ["id"] }
    },
    {
      "id": "create-customer",
      "name": "createCustomer",
      "method": "POST",
      "path": "https://api.example.com/customers",
      "requestBody": {
        "type": "object",
        "properties": { "email": {"type":"string"}, "name": {"type":"string"} },
        "required": ["email"]
      },
      "headers": { "X-Source": "cadra" }
    }
  ]
}
```

Per-endpoint fields: `id` (stable, required), `name` (what the model calls,
≤100), `method`, `path`, `description` (≤500), `parameters` (path/query JSON
Schema), `requestBody` (body JSON Schema), `headers`, `viewResult`.

**`requestBody.properties` is a whitelist.** When it names any property, only those arguments are sent in the body. A new argument the app starts to expect is silently dropped until the tool row's `requestBody` names it, so ship the row update in the same cut as the app change.

**`id` is a stable key — do not renumber it.** Changing it detaches history and
any binding that references it.

## MCP tool

```json
{
  "name": "Filesystem MCP",
  "implementation": "MCP",
  "mcpConfig": {
    "transport": "STDIO",
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-filesystem", "/data"],
    "envVars": { "LOG_LEVEL": "info" }
  }
}
```

`transport` is `STDIO | HTTP | WEBSOCKET`. **`STDIO` requires `command`;
`HTTP`/`WEBSOCKET` require `serverUrl`** — the validator rejects the mismatch.
`availableTools` optionally pins which of the server's tools are exposed.

## Making results clickable — `viewPath`

`viewPath` turns ids in a tool result into links into the portal. It must be
root-relative and contain **exactly one** `{uuid}` or `{id}` placeholder:

```json
{ "viewPath": "/customers/{uuid}" }
```

If the response nests the entity, tell the enricher where to look with the
endpoint's `viewResult` (paths are relative to the unwrapped `data`):

```json
{
  "viewResult": {
    "collectionPath": "items",      // the array in a list response; omit for a single entity
    "entityPath": "",               // the entity within each item; empty = the item itself
    "when": { "field": "type", "in": ["customer"] }
  }
}
```

Set `viewResult.enabled: false` to opt one endpoint out.

## Testing

```bash
cadra tool create @tools/get-customer.json
cadra tool find "Get Customer"        # → id
cadra agent update <agentId> '{"toolIds":[<toolId>, …]}'   # arrays REPLACE
```

Then run the agent against a real case and read the execution. A tool that
"doesn't get called" is almost always a thin `description`/`agentInstructions`
problem, not a wiring problem.

## Save evidence — what the stop check counts

A tool that writes data must return evidence the cadra-api stop check reads (`resultSaveEvidence`,
`src/services/agent-runtime/stop-check-judge.ts:243`). A result counts as a save when ONE of these holds:

- a `saved`, `created` or `edited` flag is `true` beside `id`, `version` or `url`; or
- a `saved`, `created` or `edited` list whose items carry `uuid` or `id` (the name shown); or
- `updatedFields` is non-empty.

A per-item status alone (`results: [{status: 'saved'}]`, counts) reads as unverified. The judge then forces
a re-check, which can overwrite a correct reply.

A save by a child role counts when its tool result has one of those shapes: it rides `_childSaves` to the
root judge (`stop-check-judge.ts:264`, `:289`). A child's bare text ("saved") counts for nothing; only its
tool result does. If root must state the outcome, root's own tool or the delegate's tool result must carry
the shape.

## Gotchas

- **`endpoint` is effectively frozen once agents depend on it.** Repointing a
  live tool's URL changes behaviour for every agent holding it, with no version
  boundary. Create a new tool and migrate instead.
- **Capability arrays replace.** `agent update {"toolIds":[…]}` drops any tool
  not in the list.
- **`isGlobal` / `isEnabled` / `targetOrgId` are backoffice-only** — an ordinary
  org key cannot set them, and trying returns 403.
- **`isActive: false` hides the tool from agents** without deleting it; prefer it
  over `delete` while debugging.
- Deleting a tool that agents reference leaves those agents with a dangling
  grant. Detach first.
- **A list the API returns unordered must be ordered by the tool, not the prompt.**
  With result handles the model chooses its own `read_result` query, and it will
  slice (`[:3]`) a list it assumes is newest-first. A prompt line "sort by
  timestamp" is not reliably followed. Sort (and project to the fields agents use)
  in the tool response. Evidence: Apify instagram-scraper posts, YMS-760.

- **cadra-web's `toolEndpointSchema` is a plain `z.object`: an endpoint key it does not declare is stripped on save.**
  The PUT still answers 200, so a 200 proves nothing. After any tool PUT that adds an endpoint key, GET the tool and
  confirm the key is in the read-back. A tool has no metadata column; the build-config step passes the stored
  endpoints through unchanged, so what survives the save is what the runtime sees.
- **Endpoint `speaksOwnLine`** (list of action names): for those actions the runtime sends no pre-tool narration,
  because the tool's own reply is the line the user reads. Needs the cadra-api and cadra-web builds that know the
  flag; on an older web build it is stripped on save (see the bullet above).
- **A tool that posted the user's line says so itself**: a top-level `shownInChat: true` (or `silentEnd: true` when the next line arrives by itself). `speaksOwnLine` is the blanket form, so prefer the per-result flag. A refused or failed result never counts as posted unless it also says `shownInChat: true`, so a tool that posted must not also return `refused: true`: return a status that names what was posted. Set the flag only after the post really happened in that conversation. An explicit `shownInChat: false` beats the endpoint's `speaksOwnLine`: a tool that only queues a line to post after the reply returns `shownInChat: false`, or the run drops its reply and nothing is sent.
- **Cadra does not validate the model's arguments against `schema`.** No validator is wired, so the receiving app's own validation is the only gate. Make its refusal name the field.
- A tool whose endpoint is a protected Vercel Preview needs the project's automation bypass value on every call (header x-vercel-protection-bypass). Carry it through the tool's credential, never as a static header in the tool row; or point the tool at a deployment with no Vercel Authentication. Without it every call answers 401 "Protected by Vercel Authentication" and the app never sees the request.

## Platform tools and safe tool edits (2026-11-06)

- **A tool row with `org_id` null is a platform (global) tool.** It is shared by every org, so an org-scoped key gets
  `404 NOT_FOUND "Tool with ID <uuid> not found"` on `GET/PUT /api/v1/tools/<uuid>`, even when the agent pins it. It is not
  agent config: it changes by platform seed or migration, never by an agent edit or promote. In a dev-vs-prod diff, list it apart.
- The tool test endpoint (`POST /api/v1/tools/{id}/test`) looks the tool up in the calling key's org only. A prod tool in another org cannot be test-run with that key. Use a key of that org, or prove the tool by its first real call (the execution's tool row: status and output), never by a NOT_FOUND from the test route. The route sends no internal-key header and no run context, so it cannot prove an INTERNAL tool or any tool whose host checks Cadra's callback signature: prove such a tool with one real agent run whose release pins the new tool version (read `agent_executions.agent_version_id` and the tool row).
- **Before a `PUT /api/v1/tools/<uuid>`, check that the tool's newest `tool_versions` row is the version your agent release pins.**
  If it is newer, another session has an unreleased edit there and your PUT would overwrite it. Coordinate first.
- To make a tool equal another environment's text, patch field by field: description, agentInstructions, schema, endpoint texts.
  Map hosts back to this environment. Never pin an older version instead: the next working-copy cut picks up the newer head again.

## Create a tool and its credential

### Tool

- A rule the agent must act on goes in the tool's result text, not only its description. A description-only change did not change behaviour on 3 of 3 fresh dev chats. Test a description change on fresh chats before shipping; if behaviour does not change, move the rule into the result.

```bash
cadra tool create '{
  "name": "Get Customer",
  "implementation": "API",
  "category": "EXTERNAL",
  "endpoint": "https://api.example.com/customers/{id}",
  "method": "GET",
  "schema": { "type":"object", "properties": { "id": {"type":"string"} }, "required":["id"] },
  "agentInstructions": "Use to fetch one customer by id. Do not call for lists."
}'
```

`implementation` is `API | MCP | WEBHOOK`. Multi-endpoint tools, MCP servers,
credential binding, and the `viewPath` link-enrichment contract are all in
`references/tool-authoring.md`.

- Creating a tool credential has no REST route: use tRPC `tools.createCredential` with a session cookie of an agent account whose active org is the target org (the session org decides the credential's org). Capture the cookie from the browser straight into a mode-600 file, inject it with secret-run, delete it after, and read back org_id before creating the tool.
- Tools read their key from a `credentials` row (`authCredentialId`); AI functions read `providers`, and a `providers` row cannot back a tool. Before creating a tool on another environment, check that environment's `credentials` for the provider. If only a `providers` row holds the key, create a credentials row from the same vault key (compare by length and sha256 prefix, never by value) and record both undo steps: delete the tool, then the credential.
