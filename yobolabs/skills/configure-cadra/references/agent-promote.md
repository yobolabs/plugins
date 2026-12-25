# Promote and clone agent versions

Read before any `cadra agent promote`, a prod-to-dev rebuild, a same-org clone refresh, porting a held-out commit, or saving a new run-rule or harness key. The parity and model-policy rules are in SKILL.md § Promote a whole agent version; the gate id rule is in SKILL.md § PROD agent changes need a review gate id.

## Promote a whole agent version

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

- After any prod-to-dev rebuild by promote, compare every AI function and skill file between dev and prod, field by field. A promote misses skill file versions and AI-function input declarations: copy every skill file row missing on the target (`skills.files.put`) and cut a new release before calling the copy done.

## Per-environment values

- Harness values that name a host (`numbers.guard.shareableUrlPrefixes`) are per environment too: a dev agent gets the dev app host, a prod agent the prod host. A prod host on a dev agent is a wrong-env value.
  - `numbers.guard.shareableUrlPrefixes` exempts reply URLs from the confidentiality guard's endpoint_host check only (a merchant connect link on a tool's host). Adding a host widens what passes; it never removes a made-up link on another host. An invented-link problem is a code check on reply URLs, not a prefix change.

## Order of code and config

- A new run-rule or harness key cannot be saved on prod until the API that publishes it is live. For an opt-in rule that replaces default-on behaviour, the order is: web schema key, then the API deploy, then the harness write at once. Accept the short gap. The web reads the run-rules shape strictly: an unknown key serves no policy at all (the root loses its orchestrator rules), so the key goes into the web schema first. Run rules come from the agent's own harness when it has one; the platform run-rules config row is only the fallback for an agent with no harness, and the two are never merged.

- Before porting a held-out commit, measure what prod runs. A commit believed unshipped can already be live; porting it alone can turn that behaviour off for every role not on the opt-in list.

## Same-org clone refresh

Source and target in the same org share every object, so a promote between them creates duplicates. Refresh a same-org clone with a release cut on the clone, from its live release: `pinOverrides` to each source-release version that differs, and `snapshotPatch` for `persona.systemInstruction` from the source.
  - A brand-new agent has no release: the first cut is `base: working_copy` (snapshotPatch needs a `fromVersionId` base). `setRolePin` works for wear roles only; a spawn role always runs its golden lock.
  - A new clone has no live release and `agents.clone` copies no role assignments, tool links or channel profile and resets brain.maxTokens and memoryScope. First set those from the source (assignRole then setRoleMode spawn, channel profile, toolIds, skillIds, maxTokens, memoryScope), then cut `base: working_copy` with skill and tool pin overrides only. Fix role locks in a second cut from `base: {fromVersionId}` with role_lock overrides (role_lock overrides on a working_copy base fail). Read the pin diff back against the source release.
