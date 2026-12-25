# Gated prod writes and footprint lines

Read before running any command that carries a gate id, a `FOOTPRINT=` line or a DEPLOY-LOCK-guarded write. The gate id rule itself is in SKILL.md § PROD agent changes need a review gate id.

## Gate ids and gated commands

- A prod release change on a checked agent needs TWO gate ids: one for the cut (deploy:false), one for the pointer move (the guard checks the move separately). Ask the lead for both in the agent-review. The gate-log row must carry the footprint field before the first gated command; a guard denial does not spend the id.
  - The pointer-move gate row on a core agent carries the class token plus literal bar:, measured: and verdict: tokens, like the cut row; the core-lockdown guard denies the move otherwise. Check the move row before the first gated command.
  - A change that edits a tool row and cuts a release runs as separate gated steps: tool writes, then a read-only read of the new tool_versions ids, then the cut (fail closed on the pin diff), then the move. tools.update and tools.getById return no version id, so the writes and the cut never share one command. Ask the lead for one id per step up front.

- A harness change on a gated agent is three gated commands: write (harnesses.update), cut (pinOverrides harness → the new harness_versions.id), move. The update response and harnesses.get carry only the version number, never the row id: read it with a read-only select (harness_id + version) between the write and the cut, and ask the lead for a cut id and a move id up front.

- A change with several writes (new tool row, key mint, release cut, pointer move) runs as ONE script under `AGENT_GATE=<id>` (`AGENT_GATE=<id> bash <script>`), read-back and key shred inside it. Separate commands would each spend the id.

- In a gate step script, give injected secrets names no sourced helper uses (e.g. SECRET_OPENAI, never K/KEY/TOKEN), and assert the secret's length + sha256 prefix inside the child before any write. A sourced helper that assigns the same name replaces the secret silently.

- A gate id goes only on the real write command. The gate guard counts any command that carries it as one use, including offline generators that only write local files.

- A read-only prod proof uses `GET /agents/{id}/messages`, not `POST .../messages/render`: the gate guard reads any POST to prod as an agent write and wants a gate id.

- Take the DEPLOY-LOCK row in its own command before the gated write. The guard denies the whole command, and anything chained with it is lost. An id counts as spent once a command carrying it ran, even if the browser call inside failed: read the DB to see what landed before asking for the next id.

## Footprint lines

For an agent on the no-net-growth list, the gate-log row carries `footprint: before=<footprint.sh line> after=<predicted line>`. The guard denies the write without it, and the denial does not spend the gate id. Write the field in the row before the first gated command.

## Dev writes on the no-net-growth agents

Dev writes to an agent on the no-net-growth list (443, 362) need a root footprint line in the command: `FOOTPRINT='footprint: before=<line> after=<line>' <command>`, both lines from the footprint script.

- The FOOTPRINT after-line is measured, not predicted: tooltext = description + agentInstructions + definition.schema of native tools; args under endpoints[].requestBody count 0. Compute the new tool_version's value with that formula (read-only) before the gated command.
- The footprint harness number counts harness_versions.texts only: a policy (run-rules) key added or removed leaves it unchanged, so its FOOTPRINT after-line equals the before-line apart from the release id. Measure numbers and texts changes with footprint.sh after the cut.

## The gate log

## Gate guard reads the local gate log

The guard reads the local gate log under the monorepo `_context` path, not origin. A gate id that origin shows approved but the guard denies means the local copy is stale: compare the gate id count in the local log against origin before re-running.

- The context repo is main-only. Gate-log pushes there need the branch override; it has no develop branch.

## Words banned from merchant-facing text

The guard also denies a release that adds words banned from merchant-facing text. Cut with `deploy:false`, then move the pointer: a cut that deploys in one call is refused for checked agents.
