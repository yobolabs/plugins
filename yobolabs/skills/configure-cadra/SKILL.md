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

- A harness change on a gated agent is three gated commands: write (harnesses.update), cut (pinOverrides harness → the new harness_versions.id), move. The update response and harnesses.get carry only the version number, never the row id: read it with a read-only select (harness_id + version) between the write and the cut, and ask the lead for a cut id and a move id up front.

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

The guard also denies a release that adds words banned from merchant-facing text. Cut with `deploy:false`, then move the pointer: a cut that deploys in one call is refused for checked agents.
- A prod release change on a checked agent needs TWO gate ids: one for the cut (deploy:false), one for the pointer move (the guard checks the move separately). Ask the lead for both in the agent-review. The gate-log row must carry the footprint field before the first gated command; a guard denial does not spend the id.
  - The pointer-move gate row on a core agent carries the class token plus literal bar:, measured: and verdict: tokens, like the cut row; the core-lockdown guard denies the move otherwise. Check the move row before the first gated command.
  - A change that edits a tool row and cuts a release runs as separate gated steps: tool writes, then a read-only read of the new tool_versions ids, then the cut (fail closed on the pin diff), then the move. tools.update and tools.getById return no version id, so the writes and the cut never share one command. Ask the lead for one id per step up front.

Pinned-release cut, diff, deploy-pointer, spent-id handling, the ~5 min config cache and how to prove a turn: `references/prod-releases.md`. Spent id: ask the lead for a new one, never `AGENT_GATE_OVERRIDE`.
- A change with several writes (new tool row, key mint, release cut, pointer move) runs as ONE script under `AGENT_GATE=<id>` (`AGENT_GATE=<id> bash <script>`), read-back and key shred inside it. Separate commands would each spend the id.

**The agents lead owns Cadra/Yobo agents:** improving and optimizing agents is the lead's
work. Message the lead for: (a) a review — a plan before you build an agent change, or the §2 request for a
prod id (dev proof ids go INSIDE that request); (b) a question about agent behaviour or troubleshooting;
(c) an idea or finding to improve or optimize an agent. Nothing else: no FYIs, no "built / deployed / proof
passed" updates, no captain or chief relays. Progress goes in your own task file; the lead reads the gate-log
and your §2. A code-only fix that does not change how an agent behaves needs no lead message.
Dev agents are release-pinned too: an edit changes HEAD only; a proof counts only if its run logs the changed version (`harness <uuid> vN`, `agent_executions.agent_version_id`).
  - A new msg-api conversation can continue an old Cadra session, which stays on its start release. Before counting a proof turn, read `agent_executions.agent_version_id` and the contextTokens of the 'Continuing existing session' row.
- In a gate step script, give injected secrets names no sourced helper uses (e.g. SECRET_OPENAI, never K/KEY/TOKEN), and assert the secret's length + sha256 prefix inside the child before any write. A sourced helper that assigns the same name replaces the secret silently.

For an agent on the no-net-growth list, the gate-log row carries `footprint: before=<footprint.sh line> after=<predicted line>`. The guard denies the write without it, and the denial does not spend the gate id. Write the field in the row before the first gated command.

## Agent config: dev by you, prod by the release captain

- A new task kind whose instructions live in a skill reference gets ONE trigger line in the agent's root instruction ("A task that starts with <MARKER> …: activate skill <name> and follow references/<file>.md"), placed before any root rule that could answer that task first. Skills load just-in-time: without the trigger the agent never opens the reference. Prove it on dev by the run log showing activate_skill and a read of that file.
- Agent config changes (roles, skills, tool rows, agent settings, prompts): your own session writes them on dev,
  undo file before, read-back after. Prod is a train item (`rel-agent`): the agents lead gives the GO for that
  sealed dev release and the release captain runs the promote (`dev-workflow:deploy` references/agents-promote.md).
- **Speed and cache contract on every agent write.** Before saving an agent, role, skill or tool change, check: root instructions within the agent's size budget (an index of skills, detail in skill references); tool text within budget, rarely used tools deferred; one model and one provider key for the whole chat path (root, roles, fallback); no preview models; nothing that rewrites earlier conversation text. Report each check as a fact in the write result; show a breach to the owner with the measured value, never save it silently.
- **Before touching a live prod agent:** a prod agent changes only by `cadra agent promote` from its proven dev twin (§ Promote a whole agent version), under a root `STATE.md` DEPLOY-LOCK row `cadra · prod agent <id>` (one session per agent at a time) with the current version/pin saved as the undo, then one real prod proof turn (`references/prod-releases.md` § Proof turns). The only direct prod write is a deploy-pointer rollback.
- Dev agent first, always.

## Compare an agent between two environments (`cadra agent diff`, read-only)

- Before calling a brief or format regression new, diff the prod agent's served release against its dev twin. A feature can ship its yobo half (runner task text that names a section or tool) while its Cadra half (agent template and skill) stays on dev; the model then improvises or drops that section.

Use it before a promote, to gate a release ("does dev run what local proved?"), or to find drift. It writes nothing.

```bash
cadra agent diff local:443@2315 dev:443@2311            # table; exit 0 all same, 1 any differ, 2 incomplete
cadra agent diff dev:443@2311 prod:362@2290 --fields    # + the field-level diff under every differing row
cadra agent diff dev:443 prod:362 --json                # machine form for a gate (rows, summary, warnings)
cadra agent diff --help                                 # usage and the full list of ignored fields
```

- **Same env vars as promote:** `CADRA_<ENV>_API_URL` + `CADRA_<ENV>_BUILDER_API_KEY` per side; `agents:read`, plus `prompt:read` for the AI functions.
- **Release:** `@<releaseId>` per side. Omitted = the deploy pointer, which only works where `GET /agents/{id}` returns it; otherwise the CLI stops and asks for `@<releaseId>`.
- **One row per object:** agent, channel profile, harness, role lock, the role's prompt versions, skill, each skill file (manifest sha), tool, and AI function (golden version: content, system prompt, variables, output schema, model, params). AI functions compared: every key a bundle names, every `remix_*`, and any `--function KEY`. Prompt text, system prompt, model and params need a key with `prompt:read`; a UI-minted key lacks it, so the CLI compares the public descriptor (title, description, output kind, parameters, output schema), warns what was not compared and exits 2 when nothing else differs.
- **Mapping:** same uuid, then the twin map, then exact name. A twin can exist with no twin-map row: look up the same uuid on the target first, and never promote a second copy before that check. Hash = sha256 of the canonical JSON after ignored fields (ids, org ids, credential/provider/connector ids, timestamps, version counters) are removed; the list is in `--help`.
- **Hosts:** a consistent env pair (dev `app-dev.yobolabs.ai` on side A, prod `app.yobolabs.ai` on side B; a local `127.0.0.1:<port>` and the dev host) is learned from the mapped objects (same field, same path after the host, majority both ways, at least 2 values) or given with `--host a=b`, and reads as one host when comparing. It is listed at the top (`env hosts: ...`). **A host in the wrong env is a difference, not noise:** a prod value holding the dev host, a dev value holding the prod host, a value whose host is not its pair's host, or a loopback host on a side that is not local is row status `wrong-env-host` (exit 1) with the field path and the stored value. Printed values are always the stored ones.
- A `differs` row with no `--fields` names only the object. Read the diff before calling two sides "the same".
- `--host <from>=<to>` replaces the host (and port) only; the scheme of the source string stays. A target that serves plain http then gets `https://<to>` endpoints and every tool call on it fails with `fetch failed`. After promoting into such a target, rewrite the endpoint scheme on its tool rows and tool versions and check one tool call before relying on the agent.

- A gate id goes only on the real write command. The gate guard counts any command that carries it as one use, including offline generators that only write local files.
- A read-only prod proof uses `GET /agents/{id}/messages`, not `POST .../messages/render`: the gate guard reads any POST to prod as an agent write and wants a gate id.
- Take the DEPLOY-LOCK row in its own command before the gated write. The guard denies the whole command, and anything chained with it is lost. An id counts as spent once a command carrying it ran, even if the browser call inside failed: read the DB to see what landed before asking for the next id.
- A new run-rule or harness key cannot be saved on prod until the API that publishes it is live. For an opt-in rule that replaces default-on behaviour, the order is: web schema key, then the API deploy, then the harness write at once. Accept the short gap. The web reads the run-rules shape strictly: an unknown key serves no policy at all (the root loses its orchestrator rules), so the key goes into the web schema first. Run rules come from the agent's own harness when it has one; the platform run-rules config row is only the fallback for an agent with no harness, and the two are never merged.
- **Agent text is a promise.** A skill, KB doc or prompt line seeded to an environment names only the tools and capabilities that environment's running code has (check with a content grep on the running build). A part whose code is not live there waits, or ships with that clause removed and re-added with the code. A prod batch never adds root text that names a tool absent on prod. Why: a dead tool name makes the agent call a tool that is not there, and a capability the copilot promises a user is false.
  - Case: the content grep runs on the branch the target env deploys from (for a dev env, origin/develop of the app repo), one grep per code, fact or tool name the text adds. A hit only on the feature or release branch that built it means not live there: hold the save and cut them in the same window the code deploys.
- Before porting a held-out commit, measure what prod runs. A commit believed unshipped can already be live; porting it alone can turn that behaviour off for every role not on the opt-in list.
- Provider row names lie. Check key identity by the key's hash prefix from the key endpoint, never by row name. Dev and prod never share a key.
- The context repo is main-only. Gate-log pushes there need the branch override; it has no develop branch.

## Promote a whole agent version, env → env (`cadra agent promote`, p151)

Every promote ends with `cadra agent diff` at parity (0 differing rows), or with every differing row named as an open item; a promote that leaves rows is not done.
- Model policy: remix roles, the teardown agent, Remix Product Discovery and every remix_* text AI function run `openai/gpt-6.1-sol` through the org OpenRouter row. Other agents keep their agreed model; image and video-input steps keep theirs. Moving any other agent is an ask to the owner.
- A promote keeps the TARGET role lock's provider and model. After every promote, read back each role lock's and agent's model and confirm it matches the policy above.

- After any prod-to-dev rebuild by promote, compare every AI function and skill file between dev and prod, field by field. A promote misses skill file versions and AI-function input declarations: copy every skill file row missing on the target (`skills.files.put`) and cut a new release before calling the copy done.

An agent reaches another environment as ONE new release that carries the whole proven source
release: its own config, harness, tools, skills, roles, delegates and channel profile. Never
hand-copy objects one at a time.

```bash
export CADRA_DEV_API_URL=… CADRA_DEV_BUILDER_API_KEY=…    # one origin + key per side
export CADRA_PROD_API_URL=… CADRA_PROD_BUILDER_API_KEY=…
cadra agent promote --from dev:<agent>@<releaseId> --to prod:<agent> --link            # twins: which target object each source object is
cadra agent promote --from dev:<agent>@<releaseId> --to prod:<agent> --link --apply --host <srcHost>=<dstHost>
cadra agent promote --from dev:<agent>@<releaseId> --to prod:<agent>                   # dry run → plan file
cadra agent promote --from dev:<agent>@<releaseId> --to prod:<agent> --apply [--deploy]
```

Rules:
- `--from` names a **sealed release**, never a working copy. The target gets exactly those versions.
- **The promote refuses rather than overwrite.** A target item changed since the last promote (or with no
  promote history yet), a target-only item, or an object shared with an unpinned target agent each stops
  it. Fix by porting that item to the source and proving it there; name an item in `--overwrite` /
  `--drop` / `--shared-ok` (ONE `kind:id` per flag) only when that is the decided outcome.
  - A reverse promote (prod to dev, to port an agent) maps onto shared dev objects other dev agents use. Run its dry run with `--link` first: refusals `PROD_CHANGED_SINCE_LAST_PROMOTE` there mean the port would overwrite other lanes' dev work, and a fresh empty dev twin maps onto the same shared objects. Take the scope to the agents lead instead.
- Every run writes its plan file. A prod promote is a prod agent change: the plan file goes inside the
  §2 review request, and the apply needs its gate id (section above).
- **Env values keep the target's.** Ids, hosts, provider and credential names, role-lock providers and
  `keywordHandoff.messagingOrgUuid` come from the target; twinned role/skill/harness names stay the
  target's and every source-name reference is rewritten. A target binding the source lacks (a tool's
  `connectorId`) refuses `TARGET_BINDING_DROPPED`: bind it in the source and twin it, or remove it on
  purpose with `--unbind kind:id.field` (one binding per flag, e.g. `tool:524.connectorId`).
- Platform (org-null) objects are never written; a difference shows as `info`.
- Not carried: secret values, channel bindings, triggers, schedules, app switches. The plan lists them.
- Route missing (404 on `/promotions` or `/releases/{id}/bundle`) = origin predates p151.
- **A clean dry run is not a clean apply.** The dry run skips role-lock closure, role-only skills and platform objects. A clean dry run can still fail at apply with `409 ROLE_WRITE_REFUSED` or `ROLE_LOCK_MISMATCH`. Before `--apply`, list every role lock the apply writes (overwrite and create), check each tool/skill ref has a twin or a create, and save missing twins by name (prefer the id the prod twin role already uses).
- **Role-only skills** (referenced only by a role lock, not by the agent) are not carried. Create them on the target as copies of the pinned skill version, then twin them.
- **Platform (org-null) objects** (for example higgsfield tools) cannot be twinned (`TARGET_NOT_IN_ORG`) and break closure when their uuids differ. Use `--keep role:<id>` for that role.
- **Target roles whose skills differ from source:** `--overwrite` re-freezes the lock and fails `ROLE_LOCK_MISMATCH`. Use `--keep role:<id>` (p151 keep flag) for every role not meant to change.
- **Dev labels ride into the target.** The persona name and description, the core role name and any dev email binding are copied. Rename the dev source to the prod labels and cut a new release before promoting. Snapshot `channelBindings` are audit-only: prove the change with `channel_connections` and `agent_channel_bindings` row counts before and after.
  - Porting tool text from dev to prod: grep the dev text for environment-specific names (dev role or agent names, dev hosts, a DEV suffix) and replace each with the target's name before the write.
- Roles with a deployed-release pin: a role promote does not reach an agent pinned to a release. Cut a new release after promoting a role (`cadra:agents` → `agent-releases.md` § *A role promote does NOT reach an agent pinned to a release*).

## Session writes from a shared browser profile

- A session tRPC write from a shared cmux browser profile checks `location.host` and the server org in the SAME eval as the write; the profile's org can change between two of your calls. Never switch the org without restoring it: record the org before, switch, write, switch back, and log both times.
- The server org is the DB `users.current_org_id`, not the session's `currentOrgId`. Check the DB value before a session write: a write in the wrong org can silently no-op. `userOrg.switchOrg` changes the org for every session on that login, so switch, write and switch back in one eval, and read the DB value back after.
  - Yobo app sessions differ: their tRPC runs in the JWT currentOrgId, so `userOrg.switchOrg` alone does not move an org-scoped write there. Switch through the app's org switcher (JWT update) or use a session whose JWT org is the target, and read the target object (id and org) in the same eval as the write; stop if it is not the target org's.
  - Some Cadra writes also take the org from the session token (credentials, keys): after `userOrg.switchOrg`, refresh the session (POST `/api/auth/session` with `{csrfToken, data:{}}`), then GET it and check `user.currentOrgId` is the target org before the write. Until then such a write lands in the old org even though `users.current_org_id` shows the new one. A Connect sign-in resets `current_org_id` to the account's home org.

## Setup

| Env var | Purpose |
|---------|---------|
| `CADRA_BUILDER_API_KEY` | API key with the entity's `*:read/create/update/delete` (+ `publish`/`deploy`) permissions |
| `CADRA_API_URL` | cadra-web origin, no trailing slash — local `http://localhost:3000`, otherwise `https://<cadra-web-host>` (deployed origins are in `_ai/server/server-inventory.yaml`) |

**Get a key:** in CadraOS → profile menu → **API Keys** → create (shown once).
- **Dev test keys (agents lead decision):** minted only through the CadraOS API Keys page (the key-create route in cadra-web `src/server/api/root.ts`, `apiKeysRouterConfig`, hashed and audited). Never by direct DB write. The worker mints from its own cmux browser login, with the smallest role that has the verbs it needs. It revokes the key on the same page when the step ends. The key name carries the worker, the purpose and the date. No scripted mint route exists; revisit only if a scripted mint is needed three times, which then needs its own card.
  **Check the host exactly:** `location.host === 'app-dev.cadraos.com'`, never a prefix or `startsWith` (a prefix check minted a Yobo dev key on `app-dev.yobolabs.ai`). Revoke a stray key on that app's API Keys page (audit trail), never by DB.
- **Keys are full org admin.** The Cadra API Keys page offers no smaller role, so a minted key can do everything in its org. Mint, use and revoke it in one step.
  - Mint from a cmux tab with an async XHR that stores status and body on `window`, then read it with a second eval straight into a mode-600 file. A sync XHR inside `browser eval` times out while the server still creates the key, and a lost response leaves a live key whose secret is gone: give every minted key a 1 h expiry.
  - After revoking a scripted dev key, read api_keys.revoked_at for its id from the DB before reporting done; a revoke in a finally block can fail silently. Put the revoke in the main path and read it back.
  - Mint a temporary API key from a signed-in session in the same org the key will act for. Check that the revoke path is reachable from that session before minting. A session in another org cannot revoke the key.
    - Switching org on a shared login switches it for every session on that login: switch, mint, verify and switch back in one step, and post the other lanes on that login first.
- A 401 `INVALID_API_KEY` on a key copied from the dialog usually means the copied text is not the secret: check that the sha256 of the copied value equals the stored key hash before anything else.
Keys are **org-scoped** — every call only sees and edits that key's organization.
The key inherits its **role's** permission set, so pick a role that has the verbs
you need — deploying an agent needs `agents:publish` *and* `agents:deploy`.

- A new org on the Free plan holds one API key; a second key is refused 403 PLAN_LIMIT. A dev test org that needs a second key gets a price-0 plan first (Back Office Org Subscriptions, assign plan), recorded with its undo. An org with no provider row cannot run an agent when the environment has no platform models: check both before planning a run in a new org.

### Server requirements

Three routes are newer than the rest of the v1 API. Against an origin that
predates them you get a **404 on the route itself** (not on the record):

| Route | Needed for | Missing ⇒ |
|---|---|---|
| `/api/v1/roles`, `/api/v1/roles/{id}` | every `cadra role …` command | roles unmanageable — use the app |
| `/api/v1/agents/{id}/publish` | `cadra agent deploy` | agents stay draft; only the app can deploy them |
| `/api/v1/tools/{id}` GET/PUT/DELETE fix | `tool get/update/delete` | **404 on a tool the same key can `list`** |

`cadra ping` does not detect these. Confirm with `cadra role list` against a new
origin before assuming a failure is your payload.

Define the wrapper as a **function** (a `VAR="node …"` alias breaks in zsh, which
does not word-split unquoted parameters):

```bash
cadra(){ node "${CLAUDE_PLUGIN_ROOT}/skills/configure-cadra/scripts/cadra.mjs" "$@"; }
cadra ping     # verify key + origin before anything else
```

Outside Claude Code (Codex, terminal, CI), point at the checked-out path instead
of `${CLAUDE_PLUGIN_ROOT}`.
- Creating a tool credential has no REST route: use tRPC `tools.createCredential` with a session cookie of an agent account whose active org is the target org (the session org decides the credential's org). Capture the cookie from the browser straight into a mode-600 file, inject it with secret-run, delete it after, and read back org_id before creating the tool.
- Tools read their key from a `credentials` row (`authCredentialId`); AI functions read `providers`, and a `providers` row cannot back a tool. Before creating a tool on another environment, check that environment's `credentials` for the provider. If only a `providers` row holds the key, create a credentials row from the same vault key (compare by length and sha256 prefix, never by value) and record both undo steps: delete the tool, then the credential.

## Never guess a field name

- A Copilot Auto-Key is minted by GET /api/v1/copilot/auth for the signed-in user only, and admins cannot set another user's password. A service user that needs its own key gets its own sign-in (an invite it accepts, or an SSO identity) before the key is due; otherwise the key is the operator account's, recorded as that actor, and swapped later.

- An AI function output field that the calling code reads goes in the output schema's `required` array (an empty list or null is a valid answer). An optional field is skipped by the model on most runs, and the code reads "not asked". After a schema change, read one real execution's response for the field before calling it live.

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

**`update` verb is not uniform across the API.** Most item routes implement
**PUT**; `role`, `channel` and `remote-agent` implement PATCH; `board` implements
neither. The helper sends the right one — hitting the wrong verb by hand returns
a bare **405 with an empty body**.

Entities: `agent role skill tool team board kb prompt guardrail model provider
rule project workflow channel remote-agent decision-table webhook execution
artifact` — run `cadra entities` for the path map.

## The four things the team actually builds

### Agent

```bash
cadra agent create '{
  "name": "Drafting Agent",
  "agentType": "SPECIALIST",
  "systemInstruction": "You draft social posts in the brand voice…",
  "modelProvider": "google",
  "modelId": "gemini-3-flash-preview",
  "temperature": 0.7,
  "maxTokens": 4096
}'
cadra agent deploy <id>          # REQUIRED — a draft agent is invisible to the runtime
```

`deploy` is a **two-call composite**: `POST /agents/{id}/publish` (visibility
flip → `deployed` + status `ACTIVE`) then `POST /agents/{id}/deploy` (activate).
The server's `/deploy` route only activates and 412s on a fresh agent, so calling
it alone never works. Verify with `cadra agent get <id>` — you want
`visibility: "deployed"` **and** `status: "ACTIVE"`.

The identity field is **`systemInstruction`**, not `systemPrompt`.
Read `references/agent-authoring.md` before writing one — it covers the
system-instruction structure, model/provider resolution, capability wiring
(skills/tools/KBs/connectors), teams, guardrails and structured output.

### Role

A **role** is a reusable starter config that pre-fills a new agent, and (as a
*product role*, `agentType: "ROLE"`) the unit a team spawns at runtime. Roles have
their own versioning + golden-lock lifecycle — see `references/roles.md`.

**Building one big agent with many roles?** Read
`references/multi-role-agents.md` first — wear-vs-spawn, the prompt budget that
caps how much one agent can hold, and the when-to-use / NOT-for description rule
the platform gates on.

A role description **must** carry both sections or the publish gate fails:

```
When to use: writing and iterating ad creative — headlines, body copy, image briefs.
Not for: choosing WHO to send to (segmentation owns that) or sending in Klaviyo
(lifecycle owns that).
```

```bash
cadra role apply @roles/researcher.json
cadra agent create '{"name":"Researcher #2","roleUuid":"<role-uuid>"}'
```

**Structured output on a role** is `outputSchema` on role create/update (object;
`null` clears), bounds-checked on save, live for spawns only after promote. Live on dev
and prod since 2026-09-21 (cadra-web p81); an origin without p81 drops it silently (200,
nothing stored), so `cadra role get` after a write. In the app: Agents → Roles → open a
role → **Output** tab. `references/roles.md` → *Structured output* has the limits, error
codes, the Core-role rule and the app steps.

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

## Knowledge bases

`cadra kb upload` is how documents get into a KB from outside the app. The KB MCP
endpoint is **read-only by design** — it searches and reads, it never uploads.

```bash
cadra kb upload "Team Docs" docs/                          # a folder → docs/a.md, docs/sub/b.md …
cadra kb upload <kbUuid> notes.md                          # one file → source_path notes.md
cadra kb upload <kbUuid> notes.md --replace <documentUuid> # new version of one document
cadra kb upload <kbUuid> docs/ --archived                  # keep out of default search
cadra kb upload <kbUuid> docs/ --dry-run                   # print the plan, send nothing
cadra kb docs <kbUuid>                                     # status: queued → ready
```

- **Text only:** `md txt csv json jsonl yaml yml log`, ≤ 4 MiB each. Anything else,
  hidden entries and `node_modules` are skipped with a one-line note.
- **Paths:** a folder is walked name-sorted and each file's `source_path` is relative
  to the folder's **parent** — the same path the app's folder drop records. A lone
  file uses its base name.
- **Output:** 4 uploads at a time, one line per file — `✓ path → documentUuid` or
  `✗ path → error_code (status)` — and exit 1 if any file failed.
- **Archive:** without `--archived` the server decides (AI session transcripts are
  archived, everything else is searchable); `--replace` keeps the document's setting.
- The KB argument is a uuid or a name (resolved like `cadra kb find`; an exact name
  wins, an ambiguous one refuses).

**Who can upload.** The key needs `knowledgeBase:update` **and** the key's creator must
still be an active member of the org holding `knowledgeBase:update` — rechecked on every
file, so a key never does more than the person who minted it. A system-provisioned key
(no creator) gets `403 api_key_has_no_owner`; a creator without the grant gets
`403 permission_denied`.

Upload queues ingestion; the document is searchable once `cadra kb docs` shows it
`ready`. Other codes: `scoped_not_found` (KB or `--replace` document not in the key's
org), `size_limit` (413), `credential_detected` (422, the file looks like it holds a
secret), `embedding_stamp_mismatch` (409), `service_updating` / `dependency_unavailable`
(503, retry).

**Server requirement.** The multipart upload on `POST /api/v1/knowledge-bases/{id}/documents`
is newer than the rest of the API. An origin without it answers the CLI with
`INSUFFICIENT_PERMISSIONS` (asking for `knowledgeBase:document_upload`) or
`INTERNAL_ERROR`; the CLI says so.

## Fleet tasks (yobo p37) — the Cadra half

A **fleet task** runs one Cadra agent once per merchant on a schedule. It is split
across two repos, and this skill owns exactly one side:

| Half | Lives in | Managed by |
|---|---|---|
| the task — key, schedule, audience, channel, limits | yobo `agent_task_definitions` | yobo backoffice `/backoffice/agent-tasks`, tRPC `bo.upsertDefinition` |
| **the agent it points at, and the tools it calls** | Cadra | **this skill** |

There is no `cadra fleet-task` command and there should not be — the definition
is not a Cadra entity. What breaks a fleet task is almost always the Cadra half,
and it fails **silently**: the task dispatches, the execution 500s or the tap
returns nothing, and the merchant sees no brief.

### Before a fleet task is activated, prove three things

```bash
# 1. the agent exists, and its uuid is the one on the definition
cadra agent find "Daily Brief"
cadra agent get <id>                # confirm uuid, status, visibility

# 2. it is DEPLOYED — a draft agent 500s the internal execution route with
#    "Agent is not deployed. Current visibility: draft, status: DRAFT"
cadra agent deploy <id>             # publish + activate, the full step

# 3. its tool belt carries the tools the brief actually calls
cadra agent get <id>                # inspect the linked tools
```

**`visibility`, not `status`, is what the caller sees.** The internal execution
route admits `visibility = 'deployed'` OR `status = 'ACTIVE'`, and the two drift
independently — an agent reading `ACTIVE` in a list can still be
`visibility: draft`. Read both; `cadra agent deploy` sets them together.

### The tap tool (`pull` channels)

A WhatsApp fleet task is a **two-step pull**: the merchant gets a CTA, taps it,
and only then is the brief produced by a tool call. That tool is split too — the
handler is yobo's, the **definition is a Cadra `tools` row plus an `agent_tools`
link**, and this skill owns that half.

Missing the Cadra half is the failure most likely to ship: the send works
perfectly and the merchant taps into silence, with no error anywhere.

```bash
cadra tool find get_daily_brief      # no hit ⇒ the tap answers nothing
cadra tool create @tools/get_daily_brief.json
cadra agent set-tools <agentId> '{"tools":[{"toolId":<id>}, …]}'
```

⚠️ **`set-tools` REPLACES the whole belt.** Every existing link is deleted and
recreated. Send the FULL list, never the one tool you are adding — dropping a
sensing tool this way has blinded a live agent for days. Re-read the agent after
any tools change and confirm the belt is what you meant.

### Tool lookup and write traps (fleet-task tools, learned 2026-10-07)

1. **Find a tool by the AGENT's tool links, never by name.** Same-named twins exist: dev has
   `get_daily_brief` (org 4, unlinked, 403s) and `get_daily_brief_v2_paywall` (org 36, linked to
   the responder agent 443); prod has the live one on org 2 / agent 362 with an unlinked twin.
   `cadra agent get <id>` and trust the linked id.
2. **Update `agentInstructions` together with the tool `description`** — they can contradict, and
   the agent follows whichever it reads last.
3. **Cadra prod `PUT /api/v1/tools/<numericId>` returns `422 "Invalid uuid"`** — PUT by uuid.
   `endpoints` in a PUT **replaces the whole array**; send every endpoint.
4. **Diff dev vs prod endpoints before relying on sender identity.** The prod daily-brief tool
   lacked headers `X-Execution-Id` / `X-Chat-Customer-Ref` / `X-Root-Execution-Id`
   (`{ctx.executionId}` / `{ctx.customerRef}` / `{ctx.rootExecutionId}`) until 2026-10-07.

### Per-environment, every time

Tool rows are **per-org** and agent uuids differ per environment. A definition
exported from dev carries a dev uuid; applying it to prod points the task at an
agent that does not exist there. Re-resolve `agent_uuid` per environment, and
run the three checks above against **that** origin.

- Harness values that name a host (`numbers.guard.shareableUrlPrefixes`) are per environment too: a dev agent gets the dev app host, a prod agent the prod host. A prod host on a dev agent is a wrong-env value.
  - `numbers.guard.shareableUrlPrefixes` exempts reply URLs from the confidentiality guard's endpoint_host check only (a merchant connect link on a tool's host). Adding a host widens what passes; it never removes a made-up link on another host. An invented-link problem is a code check on reply URLs, not a prefix change.

## Link a board to Notion or Jira (Cadra MCP)

Tools live on Cadra **DEV first** (2026-10-06). Use the Cadra MCP, not REST. Order:

1. `list_connectors` -> `list_host_boards` (pick the Notion/Jira board)
2. `board_link_ready_check`; if it fails on shape, `fix_board_shape`, re-check
3. `link_board` (link starts **paused**) -> `bind_lane_agent_and_start`
4. Later: `update_board_link`, `board_link_sync` (`status` | `start` | `pause` | `resume`)
5. Add a Live lane: `save_board_draft` + `publish_board`

Rules:
- Agent-works-in and hand-back lanes can NOT be Done. Live / other agent lanes may hand back to Done.
- Lanes must map to existing source statuses (Notion/Jira), no invented ones.
- Only a remote agent's owner can bind it.
- Cards follow the latest **published** board.
- Card comments + images reach the agent on every run.
- Remote Claude Code agents load the runner user's enabled plugins in `approve_all`.

Full guide: https://claude.ai/artifact/LWA8vL3QmKaKLcL3koFEfB (repo: `_context/cadra/_wiki/boards/linked-boards-howto.md`).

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
- **A team's lead needs a release cut after the team has its member rows.** A team root run loads the lead's deployed release; when that release does not pin the team, the run fails with `RELEASE_TEAM_NOT_PINNED`. A cut pins only teams where the agent has a `team_members` row with `is_lead`; creating a team with `leadAgentUuid` alone does not write that row. Order: create the team, set `memberAgentUuids` to include the lead (`teams.update`), cut and deploy a new release of the lead, then read back `snapshot.harness.teams`. Redeploying an already-deployed agent cuts nothing.
- **A UI-minted dev API key is org-admin.** It has no scope picker, and it cannot read prompts (`prompt:read` missing, prompt reads return 403). Revoke it on the API Keys page when the read job ends.
- **A deployed agent is listed only in workspaces the viewer can reach.** An agent in another user's personal workspace stays out of a member's agent list even when deployed; move it to the org's default workspace (`agents.moveToWorkspace`) to share it. tRPC `agents.deploy` cuts a pinned release when release pins are on; `agents.undeploy` sets visibility draft and status DRAFT, so an undo that must keep ACTIVE also calls `agents.update {status:'ACTIVE'}`.
  - Before a scripted config write with an org API key, check the agent's workspace type. A personal workspace is invisible to a userless key even when the agent is deployed; ask the owner to move it to the org default workspace (Agent > Settings > Workspace). Deploying does not help.
- Before a channel-profile cut, read the deployed cadra-web channel-profile schema for the field you change: the cut is validated by the web, not by the api or msg-api that consume it. A new shape ships its web schema change first.

## Errors

| Code | Meaning | Fix |
|------|---------|-----|
| 400 / **422** | field/shape rejected by the validator (most are 422 `VALIDATION_ERROR`) | read the printed `details`; run `cadra schema <entity> create` |
| 401 | bad/expired key | re-mint in CadraOS → API Keys |
| 403 | key lacks the verb's permission | mint a key with e.g. `agents:create`, `agents:publish`, `tools:update` |
| 404 on a record `list` just returned | server predates the tools item-route fix (see Server requirements) | update the origin, or work through `list` |
| 405 (empty body) | wrong HTTP verb for that item route | use the helper; it picks PUT vs PATCH per entity |
| 409 | duplicate name in this org | rename, or use `apply` (which updates instead of colliding) |
| 500 on `remote-agent get/update <numericId>` | the remote-agents item route reads a uuid | call it with the remote agent's uuid (`cadra remote-agent list` shows it) |
| 412 | agent not published yet | `cadra agent deploy <id>`, not `activate` |

A key minted from the UI carries the **role's** permission set. Deploying needs
both `agents:publish` and `agents:deploy` — a key missing `agents:publish` fails
at the first half of `deploy`.

## Auditing what exists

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

## Reference

- **Read before editing any agent/role/skill/tool:** `cadra:agents` → `references/agent-structure-best-practices.md` (repo `cadraos/plugins`) — where behaviour lives (code / harness / Jev gate / tool / skill / role / root), prompt budget, N ≥ 3 proof, dev→prod content merge.
- `references/entities.md` — every entity: exact create/update fields, permissions, id semantics. **Read before authoring.**
- `references/multi-role-agents.md` — **structuring a big agent**: wear vs spawn, prompt budget, role/tool/connector boundaries, the master system instruction, the audit rubric.
- `references/agent-authoring.md` — writing a single agent that actually works.
- `references/tool-authoring.md` — API/MCP/WEBHOOK tool definitions.
- `references/roles.md` — roles, product roles, golden locks, spawning.
- `references/prod-releases.md` — **prod agent changes**: pinned-release cut/diff/deploy-pointer, gate-id traps, config cache, proof turns.
- `references/recipes.md` — git-backed definitions, promoting local → dev, Codex usage.
- `scripts/audit.mjs` — the auditor (`--help` for checks and flags).
- Live OpenAPI: `GET {CADRA_API_URL}/api/v1/docs`.

## Release guard and tool copies

- A release refused with `footprint_grew` keeps the guard on. In the same cut, drop text whose fact a tool result already serves (check the live result first), then cut again. An exception id is only for growth with no such offset.
  - The footprint guard checks root size (si) and net served chars separately: a cut whose root grows is refused as si_growth even when net served chars fall. Shrinking a skill description or tool text does not offset root growth; trim the root itself to at most the deployed release's si, or ask the owner for the exception.
  - The footprint guard measures against the deployed release, not the cut's base. Build the new text from the served release's text and cut from it; to keep an older base, roll the pointer back to it first (rollback needs no gate on dev).
  - The footprint guard measures served config text only: a removal in code never offsets growth, and a footprintReason passes only when it starts with "sean-exception <minute>". Offset in the same cut's config text, or ask the owner for the exception.
- Before removing an app-side copy of a tool's description or parameter schema, diff it against the live Cadra tool row (requestBody/schema and text). Port anything the app copy has that the row lacks into the row first (function into requestBody, how-to into the role's reference doc), then delete the app copy. Cadra's requestBody is a whitelist: a parameter only the app copy names never reaches the tool.
- A new tool row copies endpoint, method and implementation from a sibling tool on the same belt, and one tool call proves it before any proof rig. An empty endpoint posts to a registry validator and returns 422 "name, implementation, orgId Required", not the app's answer.
  - Rename every tool-name field in the copy (endpoint name, id, bodyTemplate.tool): a copied bodyTemplate tool name sends the new tool's calls to the sibling's handler. Read the new tool_version back (endpoint, method, bodyTemplate) before the cut.

## Prod agent writes through the org profile

Prod Yobo agent writes: open the cmux login profile that is a member of the agent's org (`browser-tab.sh --new <profile>`), use session tRPC, switch to the agent's org for the write and back after, and read every write back. A tool pinned natively to a release has no `agent_tools` row and does not show in `tools.list`: find it through the release pin instead.

Before a prod Back Office write, read who the browser session is (host, and whether it is a personal account rather than the agent account) in the same eval as the write; never write through a personal session. Use the fixed agent account (its login profile, or its REST route) after checking it has Back Office admin. A flag row whose absence already means the default needs no write: prove ON by a prod row of the guarded path and note "row not needed (default on)".
- No agent-account profile signed in: launch a headless Playwright context (the app repo's playwright, chrome channel) with its own storage-state file (mode 600), sign in through the Connect host with the vault password passed by env, and read session user + org in the same eval as each write. Wrap each redirect-loop step in try/catch: a Connect redirect destroys the page context mid-query.
  - A session-write helper that treats any page on the app host as signed in can run with no session ("wrong session user none"): sign in first (password on stdin, never argv or a new env read), save the storage state mode 600, and pass it to the helper. For a gated prod step this keeps a sign-in failure from running under the gate id.
  - Dev agent session (vault `cadra_agent_dev_password`): open the app's /login, which redirects to the auth app; fill `input[name=identifier]` and `input[name=password]`, click the button named exactly 'Sign In' (never a /email/ match: it hits 'Email me a sign-in link'), then read /api/auth/session and expect the agent user and org before any write.
- Before any agent config write through a session or key shared with other lanes, switch to the target org (`userOrg.switchOrg`), read back the active org, then write, and name the org on the DEPLOY-LOCK row. A 404 "Agent not found" for an agent that exists means the session is on another org, not a missing agent.
- Harness writes (`harnesses.update`) need a system user on every env (`assertSystemUser`); the agent account on each env holds Super User. A session token minted before a role grant shows only the old roles: run `userOrg.switchOrg` and `POST /api/auth/session {data:{currentOrgId}}` once to refresh it, then read `session.user.roles` before the write.
- Read a tool's live text before a write from tool_versions (latest id for tool_id, read-only prod read), not a tRPC tools.getByUuid call (no such procedure: 404). A gated script whose pre-check gets a non-200 stops before the write; it never falls through.

## Same-org clone refresh

Source and target in the same org share every object, so a promote between them creates duplicates. Refresh a same-org clone with a release cut on the clone, from its live release: `pinOverrides` to each source-release version that differs, and `snapshotPatch` for `persona.systemInstruction` from the source.
  - A brand-new agent has no release: the first cut is `base: working_copy` (snapshotPatch needs a `fromVersionId` base). `setRolePin` works for wear roles only; a spawn role always runs its golden lock.
  - A new clone has no live release and `agents.clone` copies no role assignments, tool links or channel profile and resets brain.maxTokens and memoryScope. First set those from the source (assignRole then setRoleMode spawn, channel profile, toolIds, skillIds, maxTokens, memoryScope), then cut `base: working_copy` with skill and tool pin overrides only. Fix role locks in a second cut from `base: {fromVersionId}` with role_lock overrides (role_lock overrides on a working_copy base fail). Read the pin diff back against the source release.

## Browser write scripts

Run a browser write script with the gate variable on the same command, and treat the write as done only when the returned JSON shows the guard checks passed.
- cmux browser eval fails above about 5.5 KB ("Socket closed before reply"; nothing runs), and a gated command still spends its id. Keep every gated eval under 5 KB: first an ungated eval stages the payload in the page (window.__x = '<base64>'), then the gated eval reads window.__x, checks its length, and writes. Read the DB after any eval error before asking for a new id.
  - Stage only base64 text for any script or payload that names a prod write procedure: the guard reads procedure names in plain staging text as a prod write. The gated eval only decodes and runs.
- Write one script file per gated step (writes + cut in one file, pointer move in another, live-column sync in a third). A file that names both the cut and the move procedures is refused by the merchant-words check whatever mode runs, and a command that carries the gate id spends it even when the script throws before its first call. Build each step file from a template that already ran once, and never edit a step file by deleting lines from a shared file.
- A readback inside the gated script (cut text == approved text) must fail closed: if the read route errors, do not move the pointer; read the release text from the DB, then ask the lead for the move id.

- A role_lock pinOverride takes the numeric agent_role_locks.id; listGoldenLocks and getPromotionStatus return only uuid and lockId. Promote first in its own gated step and read the id from the DB by lock uuid, or ask the agents lead for one id per step; never plan promote + cut in one command.

## Dev writes on the no-net-growth agents

Dev writes to an agent on the no-net-growth list (443, 362) need a root footprint line in the command: `FOOTPRINT='footprint: before=<line> after=<line>' <command>`, both lines from the footprint script.

- The FOOTPRINT after-line is measured, not predicted: tooltext = description + agentInstructions + definition.schema of native tools; args under endpoints[].requestBody count 0. Compute the new tool_version's value with that formula (read-only) before the gated command.
- The footprint harness number counts harness_versions.texts only: a policy (run-rules) key added or removed leaves it unchanged, so its FOOTPRINT after-line equals the before-line apart from the release id. Measure numbers and texts changes with footprint.sh after the cut.

## Gate guard reads the local gate log

The guard reads the local gate log under the monorepo `_context` path, not origin. A gate id that origin shows approved but the guard denies means the local copy is stale: compare the gate id count in the local log against origin before re-running.

## Org window steps from a browser

Run an org window step (promoteGolden, skills.files.put) from a browser without awaiting it. Push each step to a window-level log array and return started, then poll that array until the last step is done.
