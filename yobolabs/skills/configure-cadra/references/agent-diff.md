# Compare an agent between two environments

Read before comparing an agent across environments, gating a release on parity, or calling a brief or format regression new.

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
