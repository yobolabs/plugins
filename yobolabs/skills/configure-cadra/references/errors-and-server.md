# API errors and server requirements

Read on any 4xx, 5xx or route-level 404 from the v1 API or the CLI, and before assuming a failure on a new origin is your payload.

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
