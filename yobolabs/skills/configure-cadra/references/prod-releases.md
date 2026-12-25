# Prod agent releases and proof turns

Mechanics for changing a **prod** agent that serves a pinned release, and for proving a change on dev.
The review-gate id rule is in SKILL.md; this file is the how.

## Pinned releases: REST edits do not go live

A prod agent can serve a **pinned release** instead of its working copy. Then a REST edit (prompt, role, tool
link) changes the working copy only; nothing live moves until a release is cut and the pointer is moved.

1. **Cut**: `POST /agents/<agent-uuid>/releases` with
   `{ "base": "working_copy", "expectedFromId": <live release id>, "deploy": false, "pinOverrides": {...} }`.
   The response `release.id` is the new release. `deploy:false` cuts without moving the pointer.
2. **Diff** before moving: `GET /agents/<agent-uuid>/releases/<a>/diff/<b>`.
3. **Move**: `POST /agents/<agent-uuid>/deploy-pointer` with
   `{ "toVersionId": <release id>, "expectedFromId": <live release id>, "action": "promote" | "rollback" }`.
4. **Foreign drafts**: the working copy may carry someone else's unreleased edits. Hold them out of your cut with
   `pinOverrides`; read the **last DEPLOY-LOCK row** for the held pins and its NEXT CUT FROM base, and write the
   new row when you finish.
5. **Diff the working copy against the deployed release before a working-copy cut** (tools, persona mode, code mode). A working copy with no agent tools drops every pinned tool. Persona mode and code mode are release content: change them by a cut, never by the row alone.
6. A rollback is the same pointer call with `action:"rollback"` and needs no gate id.

Agent REST routes take the **uuid**. The numeric id that `list` prints returns `422 "Invalid uuid"`.

- `pinOverrides` ids are row ids. Kind `skill` takes the `skill_versions` row id, not the skill's version number. Kind `role_lock` takes the lock id. After a `skills.update`, read the new row id (the max id for that skill) before the cut. A version number gives a 500 on the pin insert.

## Gate id traps (agent-gate-guard)

- One id = one change. It is **spent only by the deploy/promote write**, not by earlier edits.
  - Each command that carries a deploy or promote signal spends its id: a role re-promote (`promoteGolden`), a golden
    set, a pointer move, a body with `deploy: true`. A release that re-promotes roles and then moves the pointer needs
    one id per such command: ask the lead for all of them in one request, with the same footprint row. Text edits
    with no promote or deploy reuse the id.
- **Spent id: ask the lead for a new id.** Never use `AGENT_GATE_OVERRIDE`; the architect logs an override as a
  deviation.
- The guard treats any `GET` whose path contains `/releases` as a config write: it needs the gate tag in the
  command but does not spend the id.
- A change that alters every reply (for example a style rule) is its own release, not a rider on another.
- The guard reads the gate-log **verdict column**: it must say `APPROVED prod`. "Approved in a message" or
  "APPROVED dev; prod same id after…" blocks the write — ask the architect to set the row.
- **Agent-field writes (e.g. `state_mode`) and AI-function rows have no deploy step**, so the guard never spends
  their id; the architect records the spend in `gate-used.txt` by hand.
- A command that names the guard's own script path trips the guard (it reads the file and sees write patterns).
- The guard reads origin's gate log (fetched at most once a minute) plus the local file. A row pushed in the last minute can be denied once: wait out the minute and retry the same command; never use the override and never edit the shared local gate log. A row needs 6 or more cells and `APPROVED prod` in the 6th (id | date | scope | change | proof | verdict | conditions); a row with fewer cells is ignored and its id is denied.
- Run the deploy-pointer call and the DEPLOY-LOCK row edit as separate commands. The guard can block a chained command, and then nothing in it runs.

- A gate row's `footprint:` field is exactly `before=<full footprint.sh line> after=<full footprint.sh line>`. The guard reads every `si=`, `tools=`, `tooltext=`, `skillindex=` and `harness=` token in it: shorthand (`after=same`) is refused, and a note that contains a measure token is read as the after value. Write comments in words only.
  - Measure the footprint with `_devtools/prompt-budget/footprint.sh <env> <agent>` before asking the lead for the gate id, and give the lead the exact cell plus the Sean minute the `lead-decided:` token must cite: the guard reads only minutes on a master list as Sean's. A row missing either is denied before the command runs, and the id stays unspent.
  - Predict a prod after-line as the prod before-line plus the dev delta (dev candidate minus dev base): footprint.sh prints different absolute numbers on dev and prod for the same content.

- A gated change needs its `footprint:` line in the gate-log row before the first prod write (skill create or update, cut with `deploy:false`), not only before the pointer move. Ask the lead for a predicted after-line (before plus the added pins and description chars), then measure the `deploy:false` cut with `footprint.sh` and stop if it differs.
  - A change that does not move the footprint (a harness number) still carries the line: the measured line as both before and after, with the reason in words. The lead writes it into the row when it issues the id.
- A new skill pin adds its description to skillindex. Offset it in the same release (shorter descriptions of pinned skills, templates untouched) and prove the trimmed skills' behaviour by the right tool call on the phrasings removed, not by the skill load.
- Right before a gated browser eval, read `document.readyState` in its own ungated eval and run the gated command only when it returns "complete". A gated eval that times out on page readiness never ran its call but still spends the id.
- Before a gate request that names a tool id, resolve the tool on the target environment from the agent's served release pins (by name), never from the source environment's id: ids differ per environment and a source id can name another tool on the target.
- Before a gated prod write, read the login's active org and its right for the exact verb (a harness write needs `harnesses:update`; not every prod login has it). When only a login on another org has it, the gate row names the org window (switch, write, switch back, read back the org).
  - The org window needs the login to be a member of that org: read its orgs first (`userOrg.getUserOrganizations`). A system role does not let `switchOrg` enter an org the login is not a member of (403), and agent and harness reads from another org answer 404. Adding the membership is a prod write: its own DEPLOY-LOCK row, and for an org that is not ours its owner decides.
- A prod gate request names the exact proof state it needs (for example an open card of a named kind) and says STOP if that state is absent; the prover never substitutes another state.

## Prod cut: from the sealed live release only

- A skill change in a gated cut: `files.put` (expectedCurrentVersion = applied version), then `skills.update` (baseVersion = the version files.put returned), then pin the skill_versions row id. Both writes return version numbers only: read max(skill_versions.id) just before the gated script, pin max+1 / max+2, and read the rows back (skill, version, template hash) before the pointer move. A NULL files_manifest on the new version means files unchanged since the last manifest. `skills.update` builds on the applied version, not a 'suggested' head row: check the new template hash equals the pinned one.

- **Never cut prod from `base: "working_copy"`.** A prod working copy can drift far from its releases. A working-copy cut ships that drift and also sweeps newer tool versions into the release.
  - The one exception: a cut from a served version can only override pins that version already holds. A pin kind it lacks (a harness, a new skill outside `addSkills`) is refused with `PIN_OVERRIDE_NOT_IN_RELEASE`. Then cut from the working copy with `expectedFromId` = the served version and `deploy: false`, and diff the cut against the served release both ways (`getReleaseDiff` plus a DB pin comparison): it must equal exactly the pin you add. Any other difference (a release-only pin, a setting changed by a snapshot patch) stops the move: restore that item on the working copy (read back), leave the unclean cut unserved, and cut again. The agents lead's OK goes on the gate row.
- Cut from the live release: `base: {fromVersionId: <live>}` with `expectedFromId: <live>`. Hold every other pin at its live version with `pinOverrides`.
- Change the prompt with `snapshotPatch: {persona: {systemInstruction}}`. It is allowed only with a `fromVersionId` base. Every base pin is kept, and the working copy is never read or written. The agent's working copy then keeps the old text, and the next working-copy cut reverts the change: follow every such release write with a sync of the working copy (its own gate id).
- Add a tool with `snapshotPatch: {coreRole: {addTools: [{toolId, versionId}]}}` (CAD-604). It becomes a native pin at `versionId`. It is refused when the base already pins that tool natively (move it with `pinOverrides`); a tool the base holds only through a role lock is allowed. One release pins a tool at only one version across native and spawn pins: a native copy of a role-held tool at a new version is refused at commit.
- Add a skill with `snapshotPatch: {coreRole: {addSkills: [{skillUuid, versionId?}]}}` (CAD-654). `versionId` omitted means the skill's applied current version. It is refused when the base already pins the skill. Every check runs before anything is written.
- Channel copy reaches a release only via cutRelease {base:{fromVersionId:<served>}, snapshotPatch:{channelProfile:{messages}}} (messages replaced whole; behaviour kept unless given). Never cut working_copy to carry copy: it ships head drift. Check the release diff = channelProfile only before the move.
  - `snapshotPatch.channelProfile.behaviour` replaces the whole behaviour object: send every current key plus the change. Save the same JSON with `saveChannelProfile` so the live column stays in step; `saveChannelProfile` alone changes nothing while the release carries a profile.
- **Diff before moving the pointer.** Compare the new release with the live one (`getReleaseDiff`). The diff must hold exactly the intended change: pins compared on kind, subject and version (not ids), and the snapshot minus the pins. Refuse the cut otherwise.
- **Judge a cut by the pins in the database too.** `getReleaseDiff` keeps one pin per kind and subject, so a tool held natively and through role locks collapses into one row. Compare `agent_version_pins` of the two releases with `EXCEPT ALL` over (kind, source, subject, version, via_role_lock_id). A role-lock override does not move an agent-level tool pin: override the tool explicitly and read the pins back for every tool you meant to change.
- The release note records the snapshot patch and the pin overrides. That line is the audit trail.
- A step file that cuts several agents: read each new release's owner from `agent_versions.agent_id` before its pin diff and before the pointer move. Never map new release ids to agents by list position: a file built from an object keyed by agent id runs in ascending id order.

## Building on the live head (prod)

- **Prod agents carry unreleased foreign heads** (another lane's draft on a skill/tool). Before writing a row,
  compare head vs the pinned version: if they differ, build your change on the **pinned** content, never on top
  of the draft, report the head diff, and tell the draft's owner it must re-apply on your new version.
- A cut that takes current heads ships every foreign draft blind: hold all other pins at the live release and
  list them in the report.
- **A tool row before its endpoint is live = a broken tool**; **an AI-function row ahead of the code that feeds
  its new inputs = a worse reviewer**. Verify the code on prod by code read (not tag) first, or roll the row back
  until the code cut and re-promote in the same window.
- **`RELEASE_MOVED: deployed release moved (x != y)`** on a cut = another lane deployed after you read the live id
  (sometimes with no DEPLOY-LOCK row). Read `GET …/releases/<old>/diff/<new>`, then cut again **from the current live
  release** with only your override; never roll their release back. Report it to the agents lead.
  - At the pointer move: check the new cut's diff is your pin only, move with `expectedFromId` = the new live id, and name the never-deployed first cut on the lock row. A harness numbers change is built on the served harness version's numbers, never on the head: heads carry other lanes' parked drafts.
- **A tool PUT does not return the new tool version id.** Read it with a probe cut from the working copy (no `base`,
  `deploy:false`): the response pins show the tool's head `versionId`. Then cut
  `{ "base": { "fromVersionId": <live> }, "pinOverrides": [{ "kind": "tool", "subjectId": <tool id>, "versionId": <head> }],
  "deploy": true, "expectedFromId": <live> }` and check the diff shows only that pin. Name the never-deployed probe
  release in the lock row.
- **`harnesses.update` returns a version number, not the `harness_versions` id a pin needs.** Read the new id from the DB, then cut with it. It is two gated steps (update, then cut): ask the lead for both ids up front.
  - When update and cut run in one gated eval, use `max(harness_versions.id) + 1` read just before it, and read the release pin (harness id and numbers) from the DB before the gated pointer move.
- **A tool-row PUT never reaches a pinned agent, including tools its spawned roles use.** The PUT mints a new
  `tool_versions` row; the deployed release keeps its pins (rows with `source='spawn'` and a `viaRoleLockId` for
  role tools). Proofs after a PUT alone run the OLD tool bytes (waiting out the config cache does not help). One
  `pinOverrides` entry for the tool moves every pin of it in the release. A read-only DB alternative to the probe
  cut for the head id: `SELECT max(id) FROM tool_versions WHERE tool_id=<id>`.
- **Before changing a shared tool, list who reaches it two ways**: agents whose deployed release pins it
  (`agent_version_pins` joined on `agents.deployed_version_id`, `kind='tool'`, `tool_version_id IN (tool_versions of
  the tool)`) AND `agent_tools` links (an agent with no release reads the row live). Each pinned agent needs its own
  release; a linked unreleased agent changes on the PUT.
- **Role promote alone does not reach spawned roles**: the agent version pins the role lock. A role change needs
  role promote + agent publish + deploy.
- `promoteGolden` NOT_FOUND on a role is usually a **stale browser org context**, not an ownerless role: switch org
  (`userOrg.switchOrg(<org>)`) and use a fresh session before any data fix.

## Proof turns

- **Config cache is about 5 minutes.** Run proof turns only after it; a turn 40 s after a pointer move proves
  nothing (it ran the old release).
- **Dev REST edits may not reach runtime until an app Deploy.** Check the **prompt length** in the LLM request
  per run before trusting a proof; if it did not change across edits, the runtime is not seeing them.
- **Role edits change nothing until Publish** in the app, and agents may still pin an older role lock.
- **Direct `/agents/<id>/execute` proofs lack org context**: tools that need an org (yobo tools with a global key)
  return 400 ("requires X-Execution-Context or X-Org-Id"). Prove through the real channel (for a WhatsApp agent,
  inject through the WhatsApp gateway), at least 3 runs, and record the execution ids for the review request.
- **Waiting on a REST `/agents/<uuid>/execute` run: poll `GET /executions/<executionUuid>`** (`cadra execution
  get`) until the status leaves `running`. The `streamUrl` it returns serves the app's HTML shell to an API key,
  not events. Read the tool result from `agent_execution_logs` (`outputLength`, `resultRef`) for the proof.
- **Proofs run on a TEST contact** (fictional sender, test org), never a real person's chat, never the owner's own
  dev or prod chat or run, and each lane on its own test conversation (shared test chats collide). An injected
  inbound posted as a real phone counts as sending in that person's name, and a proof that stores anything on a
  real run (a save, a note) changes what that person sees. Prod proofs run in a dedicated test org's chat; the
  proof report says "injected" and names the chat, and the gate row names the org.
- **Dev twin write route** when the dev org's API-key quota is full: session tRPC `tools.update` +
  `agents.cutRelease` from a signed-in dev app tab (check `location.href` first).
- Plain-chat and advice turns are part of the proof: a formatting change that fixes a draft can break ordinary
  replies, and a release that fails them is rolled back, not patched forward.
- **A reply that promises a card but shows none** ("brings up …:") with no tool call means the tool is missing on that environment, not a staging or render bug. First check whether the run called any tool (tool rows in the execution logs), then whether the tool exists on the agent's pinned release (tools table and release pins).

- Yobo web-chat proof turn in a test org: in a signed-in app tab, switch to the test org through the user-org switch call, then refresh the session with the next-auth update call (csrf from the csrf endpoint). Reload the chat, open a new side chat (never the main chat), set the textarea with the native value setter and an input event, and click the send button by its aria label. Read the root and role executions by agent id and time, not by the newest row. Switch the session back to the operator's home org in the same step.

## Also true on dev, and other release traps (m-yobo-offerguard-1, 2026-11-05)

- **Dev agents are release-pinned too.** A harness/skill/root edit on the dev twin changes HEAD only; three dev
  "proofs" ran on the old harness until a dev release was cut. Check the proof run's `harness <uuid> vN` log line.
- **`agents.state_mode` is not in the release snapshot**: it is live at once (agent config cache), and a release
  rollback does not undo it — keep its own undo.
- **Root system instruction** is a snapshot field: the diff shows one `persona` field and 0 pins.
- **Via the cadra-web tRPC bridge** (`callTrpcProcedure`), `cutRelease` returns no usable id: read
  `max(agent_versions.id)` after the cut, then diff by that id. Pass long release notes through the environment;
  a quoting failure cuts nothing.
- **Harness text edits** need a signed-in system user (browser tab): check `location.href` before every write — a
  tab left on prod receives a "dev" write.
- **A browser tab driving tRPC can drop the POST response** ("Load failed") while the server finishes the write. Verify every write in the database; never re-POST.
- **A browser-eval tool that returns before async work ends** (cmux `browser eval`) never hands back an async `fetch` result: use a synchronous `XMLHttpRequest` for calls from the page. Browser panes can be closed mid-task, and an eval aimed at a closed pane runs on whichever tab is active: re-open the tab and check `location.host` exactly before every write.
- **Spawned roles inherit the parent's harness text** (log line `… (inherited)`) but get no State and no
  `state_update` tool: guard State instructions with "If you have state_update: …".

## Footprint guard compares with the live release

- The root footprint guard compares a new cut with the agent's live release: any tooltext growth is refused, whatever was freed earlier. A tool description holds at most 1000 characters. Words for a new tool option go in the endpoint's field description (the requestBody property), which the footprint does not count; keep the tool description unchanged. Write text changes net ≤ 0 (drop redundant words in the same change). Code-defined tool text (meta-tool descriptions) is not in the footprint: measure it with a unit test that builds the served description, on base and head.

## Tool pins and billing class before a release

- Check that the tool is pinned on the agent at all. A tool can be pinned on neither prod nor dev.
- When pinning a dev twin, compare `billing_class` with prod. Dev 199 (generative) against prod 128 (read) made entitlement refuse the call.
- A prod cut from the live release moves existing pins with `pinOverrides`; a new tool or skill pin goes in with `snapshotPatch` (see *Prod cut*).
- **A product flag that makes the agent call a tool goes ON in prod only when that tool is pinned in the deployed prod release.** List the tools the flag's code path wakes the agent to call and check each pin first. Otherwise the prepared work is never delivered and the agent writes text pointers instead.

## Read the live id, not the release note (2026-11-06)

A release note can say "no deployment" while `agents.deployed_version_id` points at that very release (dev 443, rel 2255).
Before any diff, parity check or cut, re-read `deployed_version_id` on both sides. Shared admin users write many sessions' releases,
so `created_by` does not tell you which session made a release: only the note does. Always write a note.

## Agent config never comes from scripts or saved bundles

- Agent config moves only from the source agent's live state, through the platform's own promote or save path. Never write agent config with a hand-written script, and never use a saved bundle, snapshot, plan file or old export as the source. Those are for undo and audit only.
- A promote that writes only the release does not reach runtime when the agent's head is not pinned: the build-config route serves the live agent row and its tools. After every promote, read back the persona hash and tool list from the live row, not from the release bundle.

## Gate probes spend ids

Testing the gate guard with a real approved, unused gate id on the live hook marks that id used. Test the approved-unused path only in the sandbox suite. Test the live hook only with an already-used or non-existent id. A test command that names a production host is itself blocked by the live hook, so keep probe inputs in a scratch script.

## Harness update and locked keys

`harnesses.update` merges the policy keys you send (unset removes). `on_new_message` and `continue_step` are locked and refuse any write, so never resend a whole stored policy. Send only the changed keys, then read the new `harness_versions` row, because the update returns no version id.

To change one harness number on a served release, compare the harness head with the version the served release pins. If they differ, write the head as the served numbers plus the one change, cut from the served release with `pinOverrides` to that new version, move the pointer, then write the head back to its previous numbers so another lane's draft stays. `harnesses.update` does not return the new version id: read `harness_versions` for it before the cut, outside the gated command.

## Removing or swapping a skill

A cut from a version can add a skill but not remove one; a skill pin with `versionId` null is refused. To remove or swap a skill, set the agent's own working-copy skill links (per agent; other agents keep theirs), then cut from `working_copy` with `pinOverrides` holding every other pin at its live version.

## Remove a tool from a cut

Remove a tool the base pins natively with `snapshotPatch: {coreRole: {removeTools: [toolId]}}` on a `{fromVersionId}` base. This drops the native pin and the coreRole tool uuid and tool setting entries together.
A tool pinned natively in a release can be absent from the agent belt (agent_tools, coreRole tool list). Before set-tools, compare the release pins with the belt; a tool only in the snapshot is removed with snapshotPatch.coreRole.removeTools in the next cut.

## Agent and role promotes are rows of the release train

- Every agent or role promote, dev or prod, is an item on the release train runbook: one card per promote on the train, with its owner and undo written on the card.
- The proof is a read-back: after the promote, read the live pointer (`agents.deployed_version_id`) and each changed role lock, and record the version ids on the card.
- A train with an agent promote is not closed until the read-back is on the card. Undo is the previous release pointer, moved back by one cut.

- Harness change on a prod agent: take `numbers` whole from the harness version the DEPLOYED release pins (not the harness head, which can hold an undeployed version), add the change, write it, then read the new harness version id from the DB (`harness_versions` newest for that harness) before the cut. Do not rely on a version id in the harnesses.update response.
- A harness change: read the uuid from `harnesses` (by harness id), never from a run log title; `harnesses.update` writes a new harness_versions row. Ship it with `agents.cutRelease {base: {fromVersionId: <served>}, pinOverrides: [{kind: "harness", subjectId: <harness id>, versionId: <new harness_versions id>}], deploy: false}`, then check `getReleaseDiff` shows the harness pin only. A working_copy cut can return a release with no pins: never move a pointer to it.

## Channel-profile cuts

- Before a channel-profile cut, read the deployed cadra-web channel-profile schema for the field you change: the cut is validated by the web, not by the api or msg-api that consume it. A new shape ships its web schema change first.
