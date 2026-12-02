# fleet-tasks — traps

Moved verbatim from `SKILL.md` (2026-09-30). Read before diagnosing a lost, late, duplicate or wrong-number brief, or retrying a run.

## Traps

- **The task KEY switches the brief rules on.** `isMorningBriefTask(taskKey)` (`morning-brief-artifact.ts`) is a substring check for `morning_brief` / `daily_brief`; it gates the brief-validity shape rule, the Files copy and source traceability (the `iteration_cap_exhausted` refusal applies to every key). A proof under any other key (2026-09-15: `dev_brief_validity_proof` let a headless stop and a stub reach CTAs) proves nothing and looks like a gate bug: name every brief proof or test task `morning_brief_*`. To force a run now, set the enrolment `sendTimeHour` to the org's current local hour; to stop tomorrow's run without expiring an outstanding CTA, switch the schedule to weekly instead of deactivating.
- **A finished brief is no longer lost (YMS-191, on prod 2026-09-18).** Before this, a brief that
  finished after `limits.runTimeoutMinutes` was swept `failed/timeout-swept` and never sent, and a
  failed CTA send could only be retried by REGENERATING (new LLM cost, different brief). Now the
  reconciler FINISHES a late run from the stored execution and RE-SENDS a failed CTA; ops retry
  re-sends a stored brief; a merchant's tap recovers a run whose CTA probably arrived. Rules, edges
  and the msg-api half: `references/fleet-tasks.md` → "Never lose a brief". **Do not "fix" a
  `failed` run by hand with psql** — every recovery goes through guarded `@jetdevs/state` edges.
- **A timezone "set" that reads `timezone_source='browser'` did not save.** `orgs.timezone_source`
  records provenance: `NULL`/`phone` = a guess, replaced once by the OWNER's browser zone; `browser`
  = observed, kept; `admin` = set in back office, never overwritten
  (`src/server/services/domain/org-timezone.service.ts`, `sdk-org.ts` writes `admin`). A back-office
  change always leaves `admin`; if you still see `browser` with the old zone, the edit never
  persisted in THAT environment. The zone drives both the fire time and the brief's country/language.
- **`tenantOrgId` is a label, not a Cadra org.** Yobo runs every brief on its own org-scoped
  `CADRA_API_KEY`; the merchant org id rides along as `context.tenantOrgId` (`src/lib/cadra/client.shared.ts`)
  so Cadra can echo it to yobo's tools. The SDK also sends it as `X-Org-Id`, which cadra-web honours
  ONLY for its internal key (as a Cadra org id, default 1) and ignores for org-scoped keys
  (`cadra-web/src/lib/api/auth.ts`). Harmless today; never switch yobo to the internal key without
  changing what goes into that header.
- **Meta `132000` / `localizable_params`** — the runner passes a fixed pair to whatever template
  resolves. A template declaring a different parameter count rejects the **whole** message: the
  merchant gets nothing and the run row still reads `notified`. The adapter clamps to the count
  declared in the stored `components`.
- **Category drift is silent at Meta.** A UTILITY template can be approved as MARKETING or
  recategorised later with no notification; sends keep "succeeding" and merchants stop
  receiving. msg-api's watcher is unreachable for a yobo-submitted template, so the adapter
  checks `whatsapp_template.category` itself on every send.
- **Destination ladder has THREE rungs, and rung 3 IS `users.phone`** (CORRECTED 2026-09-18; this
  entry used to say the ladder never reads it, which sent a live investigation down the wrong path).
  `whatsapp.adapter.ts:672-726`: (1) subscription `destination.phone` (E.164), (2)
  `daily_digest_configs.phone_number`, (3) the org's **ACTIVE OWNER's `users.phone`** via
  `resolveOwnerPhone` (`:650`, predicate `role='owner' AND status='active'`). Rung 3 is a deliberate
  deviation from implementation.md §5, decided with the WABA quality-rating
  tradeoff in view and narrowed to `owner` — the reasoning is in a comment at `:625-648`,
  so read it before "restoring" the two-rung version. Email falls back to the org's active owner.
  `cadra_channel` has **no** fallback and fails `no-destination`.
- **`skipped_no_destination` is usually the TEST-ACCOUNT RESET, not a bug.** A recurring prod
  `WHATSAPP_TEST_ACCOUNT_RESET` deliberately strips test accounts' phones so WhatsApp onboarding can
  be retested clean. It nulls `users.phone`, sets `org_members.status='removed'`,
  and on newer runs also sets `agent_task_subscriptions.enabled=false` + `bo_disabled=true` — so it
  empties rung 3's BOTH halves at once and the org goes dark silently. Check `audit_logs` for
  `WHATSAPP_TEST_ACCOUNT_RESET` near the date before investigating (2026-09-16 id 249/250 = 17 orgs,
  20 users). **It costs nothing**: destination resolves BEFORE dispatch, so these runs carry 0 Cadra
  executions and $0.00 (measured 2026-09-18 prod: 161 such runs, 0 executions, $0). The reset tool's
  source is NOT in the polyrepo, so its behaviour can only be read off `audit_logs`.
- **The merchant's own `message_phone_numbers` row is NEVER read on this path** (CORRECTED
  2026-09-18; the older `skipDefaultConfig` / `META_DEFAULT` note described a lookup the adapter
  no longer makes). The merchant is only a recipient. The sender is either msg-api's line
  resolution or Yobo's own `org_id IS NULL` `DAILY_DIGEST` row — see "Which number the CTA
  leaves from".
- **"Got the brief twice" — check DEV before prod.** Prod cannot double-send one task to one
  org: `agent_task_runs` is UNIQUE on `(task, org, run_local_date, run_local_slot)`. A real
  duplicate needs two active definitions, two orgs whose owner shares a phone (ladder rung 3),
  or reminders. Measured 2026-09-18: prod sent ≤1 CTA per person per day, while the **dev**
  gateway sent 110 real (`is_mock=0`) CTAs from the dev WABA to 9 whitelisted prod recipients —
  7 active dev test definitions plus dev reminders. Map runs to people by decoding the wamid
  (recipient MSISDN is in it), not by joining phone columns.
- **Reminders on a DAILY task stack with the next day's CTA.** Defaults are
  `reminderMaxCount 3`, `reminderIntervalHours 24` — so day N's reminder lands in the same hour
  as day N+1's CTA (dev org 6912: 3 CTAs in one hour). Nothing supersedes an older run's
  reminders. Set `reminderMaxCount: 0` on daily tasks; prod `morning_brief` has 0.
- **Mock delivery still costs an LLM run.** The runner dispatches to Cadra *before* delivery;
  `mock` only suppresses the send. Watch `limits.monthlyCostCapUsd` or expect `budget-cap`.
- **The preview gate is deliberate.** Activate is unavailable until the audience currently in
  the form has been previewed, and editing any audience control withdraws activation. It stops
  previewing twelve merchants, widening, and activating against four thousand paid runs.
- **A template approved on the dev WABA does not exist on prod.** Different WABA, separate Meta
  submission and approval.
- **The fabrication gate kills a brief when a p78 READER call fails, even one the model retried.**
  Since YMS-929, a run with at least one failed and one successful data tool is a partial brief: delivered, with an "unfetched sources" line written by code (`withUnfetchedSourcesLine`). Still suppressed: every data tool failed, an unrecovered reader loss with no source name, truncated or missing traces. p78's `read_result` /
  `search_result` introduced a recoverable failure class: the model writes one malformed call
  (`bad_args`, empty `resultId`), the tool refuses, and it retries correctly a second later. Fixed
  2026-09-18 — the exemption is narrow on three axes (reader tool **AND** one of four recoverable
  error codes `bad_args`/`bad_query`/`bad_pattern`/`too_large` **AND** a successful reader result at
  a LATER index). An unknown code fails closed. Do not widen it to "any reader failure": `evicted`,
  `expired`, `unknown` and `query_timeout` are per-handle, so exempting them ships a brief with half
  its data invented.
- **`retry` used to be INERT — fixed 2026-09-18.** It moved the run `failed → pending` and enqueued
  nothing; the scanner only claims runs whose slot is DUE, and a retried run's slot is in the past,
  so the reconcile worker failed it again ~2 h later while the operator saw "retry succeeded". It
  now enqueues on the scanner's own queue with `jobId = runId` (dedup; a uuid has no colon, and a
  colon makes BullMQ drop the job silently) behind a **5 s deadline** — the shared ioredis client
  uses `maxRetriesPerRequest: null`, so `queue.add` **hangs rather than throws** during a Redis
  outage and a bare `await` never reaches its catch. On failure the run is rolled back to `failed`
  with reason `retry-enqueue-failed` and logs `agent_task.retry.enqueue_failed`.
- **`failed / timeout-swept` with "claimed N minutes ago and never dispatched"** is a `pending` run the reconciler wrote off. It no longer proves a lost enqueue: a run still waiting in the runner queue behind a big wave is skipped by the sweep (log field `stillQueued`), so check the queue before calling it lost.
- **`skipped_no_profile` has two reasons.** `no-business-profile`: no named business profile. `no-online-presence`: named, but no website and no Instagram saved (the org website, the profile, or the website or Instagram confirmed at chat sign-up all count; other platforms do not). Preflight and the runner share `missingProfileDetail`, and ops counts the two apart.
- **`orgs.business_category` defaults to `other`** and is rarely refined, so a `businessCategory` audience rule matches little. Preview the audience before activating.
- **A fleet proof on chosen orgs has no run-now.** The audience matches orgs by name only, and dev test orgs share names, so a pilot cannot target one org without a rename. The Back Office offers preview, upsert and retry run, not run now. Make a dedicated MOCK-channel task on a 15-minute interval, give the target orgs unique names first (restore them after), and expect a gate to skip an org silently (no run row).
- **A deliverable number is not an OPENABLE one.** The send side resolves a phone through the
  destination ladder; the TAP resolves the acting org from that phone's chat identity. They can
  disagree — a CTA lands on a handset that answers as a different org and `get_daily_brief` returns
  `BRIEF_NOT_FOUND`, with the run stuck at `notified`, preflight passed and the gateway reporting
  READ. Guarded since 2026-09-18 at the destination gate (before dispatch, so a mismatch costs no
  brief). The check compares the run's org against the number's **ACTIVE MEMBERSHIPS** — never
  `resolveChatIdentity`'s `orgId`, which may be `users.currentOrgId`, mutable web-session state that
  changes when an owner switches org in the browser.
- **The internal REST API answered 400 for server faults, and could 400 AFTER writing the row.**
  Until 2026-09-18 every route funnelled its catch into `code:'invalid'` → 400, so `POST
  /definitions` could create the definition and still report failure; the operator retries, the
  `key` now collides, and the first failure is unreproducible. Unexpected throws are now **500
  `internal`**, dependency failures **503 `unavailable`**. If you are reading older transcripts, a
  400 from these routes does NOT prove the request was malformed.
- **The runner's `pollToTerminal` backs off; before 2026-10-05 it did not.** It polls the Cadra
  execution with base 2 s + jitter, exponential to a 30 s ceiling, and honours `Retry-After` from
  `@cadraos/sdk` `RateLimitError.retryAfter` (seconds, capped at 60 s) — since yobo `42450118c`
  (YMS-370). Before that it polled a flat 1 s, which 429-stormed the shared Cadra key on
  2026-10-05 (4618 `poll_error`) and starved the other workloads on that key. The runner logs only
  errors, so call-rate proof is the Cadra per-key Redis counter (`ratelimit:{env}:{apiKeyId}:{windowStart}`),
  never worker logs (a container recreate also wipes them).

## YMS-508 (2026-10-12): the tap, repeated content, team-member 409

**Tap wire shape.** The gateway (`whatsapp/internal/service/webhook_handle_service.go`,
`buildN8nChatbotRequestBody`) forwards a template quick-reply id as top-level `payload`. It never sends
`button`. Every msg-api reader (`brief-tap.ts`, `system-tap.ts`, `business-created-carry.ts`) reads
`providerMetadata.button.payload`, which was set only from `p.button`. On prod 0 of 30 taps stored it.
The YMS-363 pin never fired, so a person tapping brand B's CTA while their chat was on brand A got
BRIEF_NOT_FOUND ("The prepared brief isn't available right now") or A's brief. Fixed in msg-api
`171d0fa7`, prod `fe8a5d58`. Find taps in msg-api `messages` with `direction='INBOUND'` (uppercase) and
`metadata->>'type'='button'`. The gateway log line `received button quick reply - payload: brief:<org>:<run>`
shows what was really tapped. A used WhatsApp button cannot be tapped again, so prod proof must be a
natural tap.

**Repeated content.** Skill 338 deduped through `memory_search`/`memory_write`. Cadra suppresses
`memory_write` for org-scope agents (`cadra-api/src/services/tool-executor/memory-tools.ts:216`, agent 369
`memory_scope='org'`), so the list of sent links was always empty. Baseline: 15 of 38 links repeated
across 7 briefs. The fix has two halves:
- yobo `already-sent-links.ts` reads this task's runs from the last 7 merchant-local days and pulls the
  links from their Cadra execution outputs.
- `withAlreadySentLinks` appends `Already sent links (last 7 days):` to the task text. The links also go
  in `context.alreadySentLinks`, but the model never sees context keys.

Skill 338 v7 (id 249; v5 id 224 kept) step 1a reads that block. Normalized form: host without scheme or
`www.` + path without trailing slash + non-tracking params. Brief outputs write bare `www.` links, and
`v=`/`id=` name the video or ad. Proof: prod exec 485f1618 had 0 repeats.

**Team member, no thread.** A recipient whose phone never messaged a platform line gets msg-api 409
"Org N has no conversation on any active platform WhatsApp line". The recipient row reads
`failed / send-error` (prod: 2 a day since 10-10). It is the designed no-fallback
(`platform-notify.ts:32`). The member messages the line once, or msg-api adds an org-line fallback (a
product call). `generation-unavailable` "failures" are runs skipped before generation (no business profile,
tool gate) OR whose generation failed (`execution-error`; `discardUnfinishedRecipients` stamps them) — not send
failures. (Corrected 2026-10-21: this used to say "skipped before generation" only.)


## p141 (2026-10-19): sending ONE test brief hit five silent rules

A dev test brief for one recipient was stopped five different ways, each silently. Root cause: the
brief's rules are scattered (~31 rules across ~19 files; p141 consolidates them, p142 moves the
decisions out of msg-api). Until then, check all of these before concluding "the brief is broken":

1. **The p75 payment gate checks the PLAN, not credits.** A brand with credits but no paid plan is
   still gated. A test org needs the paywall switched off on the definition (`no_paywall`).
2. **A CRM `Test` tag skips the contact.** A recipient whose contact carries the Test tag is skipped
   from sends. Untag it for the run, restore the tag after (tester numbers keep it permanently).
3. **Deactivating a task expired already-sent CTAs.** Turning a task OFF marked its `notified` runs
   `expired`, so a merchant tapping an older CTA got nothing. Fixed by p141 S2 (reminders-stopped
   path, prod worker `v20261019-142528`). On older builds never turn the task off before the CTA is
   tapped.
4. **The main-brand rule follows `users.current_org_id`.** The default-ON brand is the owner's CURRENT
   org (multi-brand.md Rule A). Create or switch to a new brand and the previous brands silently
   stop getting a brief unless they hold an explicit enabled `agent_task_subscriptions` row.
5. **One prompt per day counted EXPIRED prompts.** A run that expired (see 3) still used the day's
   slot, so the re-send was dropped as already prompted. Fixed by p141 S1 (`already-prompted-today`
   no longer counts expired).

Two reading traps from the same sitting:

- **A recipient with `covered` / `duplicate_prompt` and NO `provider_ref` looks sent and is not.** It
  means a rule absorbed the send. Proof of a send is a `provider_ref` on the recipient row, never the
  run status or the recipient's reason text.
- **Preview does not apply the main-brand rule.** The ops preview renders a brief for any brand; it
  proves content, not that the real fan-out would pick that brand.

**Recipe: send ONE dev test brief to a chosen phone.** (1) untag `Test` on the contact; (2) write an
explicit **enabled** `agent_task_subscriptions` row for the brand (beats the main-brand default);
(3) set `no_paywall` on the definition; (4) run, and keep the task ON until the CTA is tapped
(deactivating it expires the CTA on pre-S2 builds); (5) confirm a `provider_ref`; (6) restore the
`Test` tag and turn the task OFF after the tap. Dev `send_mode` must be `live` (SKILL.md "Sent is
not delivered").

## YMS-595 (2026-10-21): a failed brief, its retry, and the misleading ceiling stamp

- **`iteration_cap_exhausted` does not prove a step cap.** On 2026-10-21 (brief agent on DeepSeek via
  OpenRouter) two runs carried that stamp at iteration 7 and 11 with a loop cap of 200. The last
  `LLM Response` log had `toolCalls: []` and `finishReason: "unknown"`: the provider returned an EMPTY reply,
  the runtime wrote a ceiling summary, and cadra-web stamped it as a ceiling hit. A third run died on
  `TypeError: terminated` (undici abort) mid-call and did not fail over to the fallback model. Before blaming
  a limit, read the execution logs: `Starting ReAct loop {"iterations": N}` and the last `LLM Response`
  `finishReason`. Yobo is right either way: the stamp makes the run `failed / execution-error`, nothing sent.
- **A regenerate retry re-failed every `execution-error` brief before yobo `819401e7d`.** Ops retry moved the
  RUN `failed → pending` but left its recipient rows `failed / generation-unavailable`. While the new brief
  generated, `reconcileRecipientDeliveries` summarised the `running` run as all-failed → `failed / send-error`
  ("All recipient deliveries failed; inspect recipient outcomes"), before the new execution even finished.
  Fix: `requeueRunForRegeneration` reopens those rows to `awaiting_generation` inside the same
  `transitionRun` (`onTransition`). Workaround on an older build: wait for the NEW execution to complete, then
  retry again; a `send-error` row with a completed execution takes the `resend` path, whose step 7b calls
  `markRecipientsReady`.
- **`cancelled / brief-policy` with recipient `suppressed / nurture_sent` is YMS-570 working.** Three unopened
  briefs in a row (`expired / reminder-threshold-exhausted`) → the merchant gets the "keep receiving?" nudge
  instead of a brief. Not a failure; do not retry it.
- **The p37 integration tests SKIP on `mini-run`.** `agent-task-brief-recovery.int.test.ts` needs
  `DATABASE_MIGRATE_URL` + `INTERNAL_API_DATABASE_URL` (local Postgres); without them all tests skip and the
  command exits 0. Run them on the machine with the local DB and read `Tests N passed | M skipped`, not the exit
  code.
- **The per-recipient send builds its OWN notify input (YMS-630, 2026-10-24).** Every brief since p141
  (`recipientDeliveryVersion: 1`) sends through `dispatchRecipientDigest` (`recipient-dispatch.ts`), not
  `deliverRun`. A field added to `TaskNotifyInput` for `deliverRun` must be set there too. `briefTip` was
  missing, so the adapter never checked the 24 h chat window: tip-without-tap sent 0/190 on prod. Fixed in yobo
  `23e97ff39`; that path now writes `todaysTipSentDirect` / `todaysTipInAlert` with `markRunTipDelivery`.

## Proving a Runs-tab change: agents have no Super User login (2026-11-04)

- **`bo.listRuns` answers `Permission required: admin:agent_tasks_read` from every agent login
  profile.** The shared yobo logins are Owner of a merchant org, not Super User; another profile is
  simply unauthorised. Prove a Runs/dialog change with the component test (`run-table.test.tsx`)
  plus a read-only owner-role query of the new SQL on dev; say the rendered page was not checked.
  Dev has very few recipient failure rows, so a refusal usually cannot be shown on dev data at all.

## "Nobody gets the brief" on a free org = the tap paywall, not a worker fault (2026-09-14)

The CTA is delivered and READ; the tap reaches the responder agent, whose brief tool clone is tagged
`billing_class=generative`, so the p75 gate refuses `PAYMENT_REQUIRED / NO_ACTIVE_SUBSCRIPTION` for any
`subscriptions.status=free` org. Every free test org "fails" the same way, and people clone definitions
hunting a bug that is the paywall. Policy: the morning brief is received regardless of paywall. A brief needs BOTH: definition `scheduled_paywall_policy='no_paywall'` AND its
Cadra brief tool tagged `read` (not `generative`), or free orgs stay blocked. Triage order: an
`is_active` definition exists (scanner `definitions:0` = none) → run `status_reason`
(`payment-required`, `data-gate-empty`) → gateway message status for the wamid → the tap execution's
`metadata.entitlement.refusals` in Cadra. Test on a paid or `is_admin_override` org.

- **A run skipped as `tool-results-missing` is usually a restart, not a bad prompt.** A service restart mid-run leaves a tool call with no result, and the fabrication gate skips the run (`skipped_unreliable`) even with zero tool failures. Check `toolFailureCount` and the restart time before editing the task text; re-run after the deploy window.
- **A new opening label on a skill's output block is added to `SKILL_BLOCK_LABELS`** (`morning-brief-artifact.ts`) in the same change, with a test that a brief opening with that label passes validity. Otherwise the validity gate drops the whole brief as not brief-shaped.
- **A scheduled brief is live only after its real run.** Run a no-send preview on prod against the exact task text on the deployed build, get the item-by-item check passed, then confirm the real scheduled run went out. Code review does not replace the preview; a blocker it finds goes back into the release train before the deadline.
