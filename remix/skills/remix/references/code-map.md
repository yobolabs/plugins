# Code map (where each step runs)

Back to [SKILL.md](../SKILL.md). Repo paths are for the dev team; specs and the lab manual are read through the `remix-context` MCP. Paths relative to each repo root; verify in live code (`git grep`) before relying on a name.

| Piece | Where |
|---|---|
| Remix service, tools, storyboards | slides `src/extensions/video-ads/remix-service.ts`, `remix-tools.ts`, `remix-storyboards.ts` |
| Storyboard check (gate) | slides `src/extensions/video-ads/storyboard-check.ts`, `src/lib/video/storyboard-check.ts` |
| Project model, shots, cuts, beat snap | slides `src/lib/video/remix-project.ts` |
| Needs, beats, shot lines, keyframes, video prompt, move-forward | slides `src/lib/video/remix-needs.ts`, `remix-beats.ts`, `remix-shot-lines.ts`, `remix-sketch.ts`, `remix-video-prompt.ts`, `remix-move-forward.ts` |
| Review/approve UI | slides `src/components/video-ads/remix/*` |
| Analyze, brief, scene words, runners, parts, join, post | yobo `src/server/services/video/remix/` (`analyze.ts`, `brief.ts`, `scene-words.ts`, `runners.ts`, `parts.ts`, `video-prompt.ts`, `join.ts`, `post.ts`) |
| Chat taps and deliveries | yobo `.../remix/tap.ts`, `deliver.ts`, `deliver-export.ts` |
| Chat transport | msg-api (reply buttons; native prefixes `needs:`/`go:` handed to yobo) |
| Cadra agent + functions | skill/tools on the remix agent; functions `video_blueprint`, `remix_brief_writer`, `remix_beats_writer`, `remix_scene_idea`, `remix_scene_reword`, `remix_needs_writer`, `remix_storyboard_review` (v7), `remix_set_check` (v2), `remix_video_prompt_writer`, `remix_sheet_*`, `remix_storyboard_*` |
| Specs, audits, journey plan | `remix-context` MCP, source path `_context/slides/_specs/p131-remix-in-ad-studio/` (`HOW-REMIX-WORKS.md`, `REASSESSMENT-2026-11-03.md`, `review-20261103/JOURNEY-PLAN.md`, `WHY.md`) |
| Lab (reference implementation) | `remix-context` search "Remix lab — how it works" |
| Templates: v2 schema (configuration FIXED + variables + brief) and capture from a run | yobo `src/extensions/remix/template/schema-v2.ts`, `capture-v2.ts` (v1 readers via `toV1View`) |
| Back office (Overview, Remixes, Templates, Review, Save as template, New template) | yobo `src/app/backoffice/remix/**`, `src/extensions/remix/components/Remix*.tsx`, `SaveAsTemplate.tsx`, `NewTemplateDialog.tsx`, `monitor/*-router.ts` |
| Merchant template gallery + card | yobo `src/app/(org)/remix/templates/page.tsx`, `src/extensions/remix/components/gallery/` (`TemplateCard`, `templateGalleryHref`, `gallery-query.ts`, `gallery-pick.ts`, `side-chat-open.ts`) |
| Web chat remix cards (Main Chat) | yobo `src/app/(org)/chat/components/RemixTurnCard.tsx`, `ChatListColumn.tsx` (Remix entry), `hooks/useRemixHistoryPoll.ts`, `src/lib/copilot/webchat/conversation-thread.server.ts`, `src/extensions/remix/web-chat.ts`, `web-focus.ts`, `web-surface.ts`; msg-api `src/routes/internal/webchat-session-conversation.ts` |
| Ad Library read (the ONE reader) | yobo `src/extensions/remix/library/ad-library.ts` → slides `GET /api/v1/content/items/{id}` (content.search key, Bearer) |
| Ad Library video into a remix | yobo `src/extensions/remix/library/library-copy.ts` (`libraryVideoUrl` port in `native-source-start.ts`) |
| Export of the final cut | `[Approve it]` (go:yes, target make:cut) at phase final → advance-loop exportPress → video-start chargeExport (gate → remix export job → charge-only run) → final → exported → export_ready. Runs in the worker |

## Roles (which agent part runs which step)

The Cadra remix agent is split into parts. Names only: role ids change per env, so look them up by name.

| Part | Runs | Tools (dev, 2026-11-08) | Asks the merchant |
|---|---|---|---|
| Root | routes only: passes the merchant's words to a role | none for remix | no, it hands on |
| Remix Storyboard (spawned, headless) | reading → needs → brief → storyboards → approval | get_products, remix_start, remix_get, remix_set, remix_scene, remix_make, remix_approve, remix_edit, remix_balance, missing-material search | no (no ask tool) |
| Remix Generation (spawned, headless) | paid video, payment, join, final | remix_get, remix_make, remix_balance, payment_options, checkout, payment_status | no |

Rules that follow:
- Roles cannot ask. Every merchant question is a yobo-posted ask with buttons.
- Roles never state a price. A balance is a fact and may be stated. The cost shows on the message that starts the paid step (P4).
- A new remix agent tool binds to the remix role lock that already holds remix_get and remix_make (Remix Storyboard for the free half), never to the root agent's own belt. Its instruction lines go into that role or the remix skill, never root text. A wake fact that names the tool says "hand the remix to the remix role to ...".
- Prod: check the live agent's split before relying on this table. Dev is split; prod is not split as of 2026-11-08.

Source: `_context/cadra/_specs/p152-agent-architecture/build/443-remix-roles-20261108/` (build packet) and the dev `agent_roles` rows (tool_ids read 2026-11-08). Missing-material search added in dev release 2291 (443-remix-discovery-20261108).

## Traps

- **yobo remix code has three homes that import each other:** `src/extensions/remix`, `src/server/services/video/remix` and `src/server/tools/remix-*.ts`. Most cross-home imports are `await import(...)`, so a search for static `from` lines finds a small part of a file's users. Before changing or moving a function, grep its name across all three homes and `src/app`, static and dynamic.
- **Before adding a rule to a menu, a typed-reply matcher, a tap handler or a tool result, list every builder of that thing** (grep the output shape, not one function name) and put the rule in the one shared function they call. A rule added to one builder leaves the others on the old behaviour.
- "Her choice" in code means a turn that carries HER inbound message newer than the card (or her tap). A wake, an unreadable inbound or an older inbound is not hers: store the write as a suggestion and return the fact (fail closed). A hero product suggestion passes a same-kind check first; a product carried from an earlier run is only a suggestion.
- A stage card shows the newest open ask of its own stage only. Older asks stay open (the supersede path is the only closer, never close by step rank) and show again when the newest is answered. Chat-level picks hosted on a run never render inside a run's card. A button with no title is left out and logged (button_no_label), never shown as its id.
- Typed text that names a posted card ("use ad N", a local-language form, a bare N) reaches the agent, because msg-api forwards only taps. Every remix_get recommended path resolves the typed label against the newest unconsumed pick-card row and starts that template without re-posting cards. Entry cards and ads-like-yours pick cards are separate systems; handle both.
- A teardown that fails with "missing sections" while the run called write_file is usually a failed write followed by a one-line reply. Check the run's tool calls and output length before blaming the teardown text; rerun when the failure overlaps a cadra-api restart.
- A remix tool call that names its remixId runs on that run. If her words also name another run, the result carries a fact (mentionsOtherRun) and the owner decides. A list lookup (chat video names) never decides a redirect: a missing entry makes the guard fail open.
- Diagnosing a reading or teardown on prod: first compare the prod golden version of the AI function (video_blueprint and the remix writers) with dev's, and check the stored output carries the fields the yobo code reads. A missing field on prod is a promotion gap for the agents lead, not a code bug.
- A remix tool that starts a step decides its answer from the step's effect on the run: the phase moved, or the step's job exists, created after the ask it pressed. A committed receipt or a closed ask is not evidence. Read the run before acting (effect already there -> already_started) and once after. Every tool fact states only what happened: applied:false or no job created says nothing started and names the real next step; never a "started" line without a job id.
- An agent tool that starts a free step from a wake (no merchant message in the turn) presses the run's own open ask through the server askTap commit port (the pressOpenNeedsAsk pattern), never the agent-press path (it needs a merchant inbound and answers not_open) and never a new system ask (her prepared ask would stay open with stale buttons).
- Ids (step names, job modes, model names) go in structured fields of a tool answer (startedStep, jobId), never inside next, nextFact or agentNote prose: the owner copies that prose into the merchant's chat.
- An ask or confirm a tool returns to a spawned role reaches the merchant only through the root. Yobo records it as an open ask, lists it in the root's next-turn facts and sends one owner wake per askId; never rely on the child's handoff text to carry it.
- A tap reported "applied" has only been recorded. Before code takes the owner's voice away from a tap, it confirms the step itself spoke (its own ack or wake was sent: started or duplicate). Any other outcome (recorded but not spoken, error, closed ask) keeps the owner's turn with the fact, so the merchant always hears one line.
- A job that ended failed applies nothing: no narrowing, merging or derived rows from its output. Only a done job's result feeds the next step; a failed one leaves its slot empty so the step's own failure path (retry ask or needs_help) runs.
- Destructive targets are decided in code, never by the chat's pinned run or any run-resolution default. A stop, cancel or remove_part that names the pinned run, with two or more runs open, no pane open and her words naming no run, returns the pick fact (needs_pick) and changes nothing. Only her words, her open pane or her pick name a destructive target. When you add or change a run-resolution default, check every destructive tool against it.
- Choice ids: a tool doc never restricts characters the code itself emits (the owner copies ids exactly). A posted choice adopts a yobo-staged ask only when that ask was staged in the same owner turn; an id already used by another open ask is renamed before posting. Facts name the button to press (`press: <buttonId>`), never a tool name: the root and a role press with different tools.
- A wake fact lists the live ask's buttons (showChoices) only when that ask's card never reached her. A delivered card is named by askId, question and next tap, never re-posted: otherwise the runtime's options_not_posted stop check forces a re-post and the card question replaces the owner's explanation.
- yobo's remote has a branch named `integration`, so any `integration/<x>` push fails "directory file conflict": name
  integration branches `integration-<x>`.
- Typecheck on the mini needs `NODE_OPTIONS=--max-old-space-size=12288`: without it tsc runs out of memory and a
  `grep "error TS"` filter shows nothing (a false "0 errors"). The mini has no `rg`; use grep in mini-run commands.
- Delivery proof for a remix chat line: yobo `remix_deliveries.message_ids` (+ `remix_action_tokens` for the buttons);
  a msg-api DB from the vault may not be the one the deployed env posts to.
- Config is not code: Cadra prompts/skills/tools/releases are hand-edited per env. Diff dev vs prod before promote; prod may pin an old tool version after a fix.
- Cross-service races: slides project, yobo jobs/worker, Cadra runs, msg-api chat. One idempotent advance per remix owns "what happens next"; do not add another per-hop patch.
- Worker and migration changes do not ship on a merge (see the polyrepo "a merge is not a deploy" rule); verify by code inside the container.
- Model token caps: a thinking model can eat the whole output budget (empty brief); keep writers on a bounded, tested model; re-run the eval set on any model/prompt change.
- Silent errors: log `finishReason` errors; "ready: N" must name failures.
- Worked from the lab: lab frames beats from soft cuts and picks a highlight (★) from motion; the product stores neither soft-cut spans nor motion, and one frame per scene feeds the storyboard. Check `HOW-REMIX-WORKS.md` §C before touching keyframes.
- Error codes die at the tRPC hop: slides' internal remix tool route turns every `TRPCError` except CONFLICT into
  `invalid_request` (BAD_GATEWAY → 502). A refusal the merchant can act on (e.g. `too_large`) must ride as a typed
  `cause` on the TRPCError and be translated into a `RemixToolError` (own code + `outcome`) in `remix-tools.ts`.
  A bare 502 `invalid_request` reads as a platform fault and the agent falls back to payment options.
- Every list that offers a template to REMIX applies the reference copy cap (`ads_gen.video_ref_max_bytes`, read from
  yobo `/enabled`): fit candidates, stored picks and the library fallback, in SQL (`remixSizeSql`) so paging never
  stops at an all-oversized page. The start-time copy check stays; unknown size is offered and re-checked at copy.
- The chat picks message closes the agent's turn (picks intro `closesTurn: true`), so the agent's own reply after it is
  dropped. Any reason line ("that ad is too big, pick another") is posted by the tool BEFORE the cards.
- **"I couldn't open that video" triage** (a link remix stopped at the start): `ad_video_jobs` row (mode
  `remix_analyze`; the error is in `result.error`, there is no `error` column) → `ad_video_blueprints` by
  `input.blueprintUuid` (`fail_reason`, `progress.steps`; FK is `ref_id`) → worker log events
  `video_fetch_ytdlp_failed` / `video_deconstruct_failed`. yt-dlp "Instagram sent an empty media response" = the post
  is hidden from logged-out fetchers: the merchant sends the file (button `needs:file`); re-sending the link fails the
  same way. Check the week's fetch success rate before calling it an outage. The silent retry in `prepareVideo` runs
  only on `file_unavailable`; non-video bytes (`unsupported`) get no retry although the copy says "second try" (YMS-771).
- Develop carries held remix work that prod `main` lacks (e.g. the verified-entry start path). A fix in
  `remix-tools.ts` / `router.ts` / `deconstruct-source.ts` may not cherry-pick onto main: give the release captain a
  main-based port branch (off `origin/main`, tsc = base, same tests) alongside the develop branch.
- Facebook `share/v/…` and `share/p/…` links from the prod worker's IP: the share link 302s to `story.php?story_fbid=…`,
  which is login-walled ("Unsupported URL" / "only available for registered users"), while `facebook.com/watch/?v=<story_fbid>`
  reads. yobo resolves the share link first (`safe-fetch-video.ts` `resolveFacebookShare`, one GET, redirect manual,
  5 s, LIMITS row) and logs `video_fetch_fb_share_resolved` / `_unresolved`. **The User-Agent matters:** a full browser
  User-Agent gets HTTP 400 with no `Location`; `curl/8.5.0` + `accept: */*` gets the 302. `share/r/` (reels) and
  `/reel/` read as sent. `ads_gen.video_fetch_tools` has no facebook entry, so there is no Apify fallback for Facebook.
- Proving a fetch / network fix on prod (free, no data written): `docker cp` a small `.ts` that imports the shipped
  function from `/app/src/...` into the worker container, run it with `node_modules/.bin/tsx` from `/app`, then remove
  it with `docker exec -u root … rm`. A fix that passed unit tests and a fetch from a dev machine failed this way.
- A needs-list drop count over several days mixes builds: split the drops by the time the needs fix reached prod `main`
  before calling it a live cause (most "needs drops" were older than the fix).
- The needs list never marks a missing item with a bare `?`: merchants read it as broken text. The marker is the copy
  row `ads_gen.copy.remix.needs_missing.<lang>` ("Needed:").
- yobo checks on the shared mini: full `pnpm tsc` aborts (SIGABRT, out of memory) and prints NO type errors, so a grep
  on its output looks clean. Run with `NODE_OPTIONS=--max-old-space-size=12288` and count `error TS` against the base.
  The mini has no ffmpeg: `deconstruct.test.ts` fails there with `spawn ffmpeg ENOENT`; `remix-chat-ux.test.ts` needs
  `DATABASE_URL` set to any value.
- **The storyboard job uuid is `scene.storyboard.ref.jobUuid`.** The storyboard object is a strict schema
  (`ref`, `review`, `verdict`, `guide`, `redrawFailed`); `scene.storyboard.jobUuid` does not exist and reads as
  `undefined` with no error. Two R10 fixes (the [Use it anyway] re-send and the web-approval go ask) shipped green and
  did nothing live, because their test fixtures used the same invented shape. Build fixtures from the schema
  (`RemixProjectSchema.parse`) or a real stored row, never by hand.
- **A port rebase can drop commits main no longer has.** `git rebase origin/main` skips a commit as "already applied"
  when main has it by ancestry, even after a later hold-out commit on main reverted its content. Check content
  (`git show origin/main:<file> | grep <new symbol>`), not ancestry; cherry-pick again onto a fresh branch. The branch
  guard blocks a force-push of any branch whose name contains `main`: push the re-made port under a new name.
- **A yobo tsc count is only real next to its base count.** Even with the memory flag, a run can fail fast and print
  `0` (one base run took half the time of a real one). Save the output to a file, check its tail and line count, and
  compare `grep -c "error TS"` on the base commit with the branch (develop carries ~190 known errors).
- `vercel logs` filters to the CURRENT git branch by default: add `--no-branch` (and `--environment production`, or
  the dev domain) or a prod log read shows nothing.
- **Proving on the prod test org (fictional sender number):** every outbound to that number fails delivery
  (WhatsApp 131026), and a tap on an ask whose `remix_deliveries` row is `failed` is refused or re-posted. Before each
  test tap, flip that one row to `delivered` with an undo line logged first (the test org's undo file in the spec's
  `build/`), then inject the tap. Never on a real merchant's chat.
- **A polled Cadra step has no job and no callback: its wake is its only re-check.** The teardown is polled; never clear
  `next_wake_at` while it runs (prod run 836e29c2 stalled when `advance/stall-guard.ts` cleared it; fix yobo 8944fb752).
  A failed, cancelled or vanished (Cadra 404) teardown ends the poll: clear the wake, send the one refusal line.
- **Close a run's open asks when the run ends or is replaced.** Stale asks win the match for a typed reply (35 stale
  asks swallowed a merchant's typed "yes", T1c). A typed reply always resolves against the newest live run.

- yobo's delivery code posts a QA-fix batch even when the fix came back `applied: false`; marking the slides store
  stale does not silence it. A reporter for a fix that did not apply must not call the "remix applied" path.
- **Prod job and money facts beat the run narrative.** A second paid-looking job may be a free QA fix (start key ending
  `:qa-fix`, `redo_of` set), not a second final press. `credit_transactions` is the truth for what was charged.
- yobo `develop` can carry two migrations with the same number; the drizzle journal `idx` keeps them in order. Check
  the journal, not the file number, before calling one missing or duplicated.
- Merchant-facing pages (remix list, detail, review cards) never show model names, prompts, or the source ad's brand
  or product: the product named is always the merchant's own (P5).
- **yobo-owned full run (p148), where each step runs:** front (`advance/steps/front.ts`: reading → needs) → brief half
  (`advance/steps/brief.ts`: teardown, §8 brief rewrite, `beats` = the chat plan in `advance/plan-start.ts` +
  `plan-pass.ts`) → plan ask (`plan-repost.ts` `postPlanAsk`) → the go press → storyboards. A step missing from
  `brief-start.ts` `defaultBriefDeps.ported` refuses with `<step>:input_not_ported`. Before P148-1.17 no yobo run ever
  got past brief (0 of 12 dev runs had `beats`): check `remix_runs.state->project->beats` before trusting a "stuck" run.
  - Brief before beats has two gates. `briefRewriteState` covers the §8 rewrite and returns skip for a kept brief (a script run). The product-sheet refresh (`ensureProductBrief`, `productEvidenceSig` against the approved sheet) still runs for such a run. A step that starts the plan beats asks the product-brief port first and holds the beats while a refresh is out (log `remix_beats_wait_brief`, reason `product_brief`); otherwise the beats run on the old brief and run again after the refresh.
- **A key-deduped start returns the SAME applied job.** `startRemixJob` with an unchanged start key hands back the job
  that already landed, so `started:false` can mean "current", not "nothing to do". Check `jobs.applied` to tell them
  apart (the brief rewrite re-asked forever because only `pending` was checked).
- **Template runs keep scene content in the template.** `template/view.ts` `viewRunScenes` takes `text`/`kind`/`seconds`
  from the template on every read, so words saved into `remix_runs.scenes` vanish. Write content as template vN+1
  (`writeTemplateVersion`, same tx as the run state); `remix_runs.scenes` holds run state only.
- **A template run reads its org's own copy row.** `writeCopy` returns the existing row when the org already holds a copy of the breakdown. Build the source URL from that row's key, never from the donor's.
- **Asks on a yobo run are posted ask-row FIRST** (`fast-asks-wiring.ts` recordAsk + tokens, `postPlanAsk`). The
  deliver paths that post raw button ids (e.g. `plan_ready`) write no ask row, so a press has nothing to consume.
- **"The one open ask" is the newest live run's ask.** Typed yes / typed answers broke when old runs left asks open:
  close a run's asks when it ends (posted / failed / cancelled) or is replaced, and scope every open-ask read to the
  newest live run.
- **Main Chat `/chat` runs on the merchant's WhatsApp conversation**, not a WEBCHAT one: history comes from msg-api
  contact-thread, there is no live push (poll while the run is open and the tab visible), and a web tap is an
  INTERACTIVE inbound via webchat ingress → `consumeRemixTap` → owner-inbound → `tap.ts`.
- **Dev proofs:** dev has no ready ads, and the fit gate needs the same product type as the ad. Create a matching dev
  product (catalog row + photo) before a dev run.
- **Prod has what develop has only by CONTENT.** Selective prod cuts make git ancestry lie: check a commit with
  `git diff <commit> origin/main -- <file>`, never `merge-base --is-ancestor`. A main port: `cherry-pick -x`; for
  `drizzle/meta/_journal.json` keep main's and append the batch's entries after main's last idx; compare tsc errors
  against a clean `origin/main` worktree (normalise the worktree path in the messages before diffing).
- **Reading prod chats: never print sign-in links.** A `cta_url` / open-app message's `content_rich` and button URLs carry
  live signed tokens (7-day chat-entry sign-in). Select only safe columns (id, direction, kind, created_at, status, a
  text length or hash); never `content_rich`, `metadata` URLs or button payloads. A printed link = a leaked login:
  revoke the token and log it in ROTATION-LOG (2026-11-06: prod token 4795 printed from a cta_url row, revoked, #32).
- **Tool results reach msg-api inside an envelope.** A Cadra REST tool's recorded result (completion `toolResults`) is
  `{ success, data: { success, result: { … } } }`. Any msg-api reader of a tool flag must follow `data` / `result` a
  few levels; a parser that looks one level down passes synthetic tests and misses every live run. Debug: cadra-api
  records them in Redis DB 1, key `commerce:results:<executionId>`, 1 h TTL — read it from inside the cadra-api
  container (node + ioredis on its `REDIS_URL`, db 1). Build test fixtures from a real recorded row.
- **App-speaks-next.** A started `remix_start` carries `appSpeaksNext: { ref: remixId }`; msg-api drops the agent's
  own text after it only when its holding line for that execution went out (`agent_text_suppressed`; else
  `agent_text_kept_app_missing`). Refused / resumed starts carry no flag and keep the agent's words.
  **Changing (note-20261106-cf, build-53):** keeping the agent text when the holding line is missing let the agent
  promise "the breakdown will arrive here" 7 s before a file_unavailable line (prod conv 2639, msgs 82976/82977).
  New rule: after a started remix_start the agent's own text is never sent. msg-api sends `remix.reading` copy
  instead, else `chat.early_ack`, else nothing, and logs `agent_text_replaced_app_next`. The app always speaks next,
  with the breakdown or the failure line. Agent prompts backstop this: after remix_start, say nothing about what
  comes next.
- **Web chat agent = `COPILOT_TEAM_UUID` (yobo system_config).** Web-only Main Chat uses it (via
  msg-api WEBCHAT); a WhatsApp-linked Main Chat uses the WA conversation's agent. The copilot key and that agent must
  sit in the SAME Cadra org: an agent in another org makes cadra-web's stream route answer `wrong_org` → SSE 404
  "Agent run not found" on every web turn. Diff dev vs prod for this row (dev drifted to an agent with no remix tools).
- **A web remix runs in Main Chat** (rule in `engineering.md`). Entry points: `/chat` "Remix a video" → gallery, and the gallery pick (next bullet).
- **Web template pick = Main Chat, never a new side chat.** `gallery-pick.ts` starts the run in the merchant's Main Chat with `webChat` + `surface: 'web'` and the client pushes `/chat?remix=<run>`. A run started in a side chat is moved to Main Chat on purpose. `?c=` (WhatsApp open-app link) keeps the WhatsApp path. Code that still names `side-chat-open.ts` or `sideSessionUuid` is the old path: remove it when touched.
- **Only the run machine writes run state.** `run-machine-writers.test.ts` fails any other `remix_runs` writer. A
  side writer (lease, web focus) is allow-listed with a guard test, writes ONE state key with `jsonb_set`, and never
  bumps `version` (a bump makes the machine's version CAS lose mid-advance).
- **A migration file with no `drizzle/meta/_journal.json` entry is skipped silently.** Check `git diff --name-only` for the journal before the release request.
- **Drizzle journal `when` must be strictly increasing.** Two entries with the same `when` make drizzle skip one; new
  entry = `max(when) + 1000`, and recheck after any renumber.
  A new `when` must also **exceed the max `when` already in the file**: never type a made-up or round future value,
  read the file's current max and add to it, or drizzle skips the entry silently.
- **`ModelProfileSchema` is `.strict()`.** A data migration that adds a field to a stored model profile makes every
  read of that profile fail until the code that declares the field is deployed. Ship the code first, then apply the
  data migration.
- **Main ports of develop work:** develop carries features main lacks; port only the net diff of the batch, drop hunks
  for absent features, and fix main-only tests that still assert the old behaviour (baseline them on a clean main
  worktree first). mini-run vitest needs a dummy `DATABASE_URL=postgres://u:p@127.0.0.1:1/x` for files that import db
  clients; tsc needs `NODE_OPTIONS=--max-old-space-size=8192` and a grep on touched files.
- **"No ready ads for <category> yet" is an empty recommender, never a switch.** yobo `recommendFor`
  (`extensions/remix/templates/recommend.ts`) posts that line when zero cards survive. Check in this order: reviewed
  (`review_status='done'`) slides `content_items` with that `category` tag (`content_item_tags.item_id`); a saved
  `video_url` asset (`status='ok'`, `s3_key` set); bytes ≤ yobo `ads_gen.video_ref_max_bytes` (slides filter); an https thumb. Usual root cause: the Ad
  Library review backlog (few `done` items per category), not code. The other root cause is code: yobo
  `templates/ready-ads.ts` `readyAdsOf` hid an APPROVED template from any org with no `remix_source_fits` row
  (the "No ready ads for fashion" bug, 2026-11-06). A missing fit row means "not yet judged": in the org's own
  category it is offered, only a recorded misfit hides a template. Prod DB reads: vault items via `secret-run`, read-only txn.
- **A yobo press job's `runId` is the PRESS run, never a `project.runs` entry.** Only slides' `freezeRun` writes
  `project.runs`; the slides apply rule (runId must be in `project.runs` with the same inputHash) sent every yobo
  sheet / board / review / part / fix / join / export job to `jobs.stale` 'input_changed'. Yobo jobs are current on
  their own pending row (`apply-job.ts` pressRun). A start that gets an ended (stale / failed) job back refuses
  `<step>:job_dead` — re-pending it is a wait nothing wakes.
- **On WhatsApp the go approves the sheets** (slides `approveSheetsOnGo`, journey row 9): yobo's storyboards step does
  it under the consumed go press (approver = the tap message on that ask). Without it boards wait on `to_approve`.
- **Read a run's scenes only through the template view** (`template/run-scenes.ts` runScenesOf / readRunWithTemplate):
  a template run's `remix_runs.scenes` holds run state only (often `[]`), and `apply-port` isScene needs `sceneIndex`.
  A raw read drops landed boards and erases state rows; a guard test fails on new raw reads under `advance/`.
- **Every move INTO a paid phase needs a consumed press**, retries included: [Try again] on a refused part / join /
  board consumes its own ask (press-port consumeFullKeyPress `retry:<step>`) and restarts under that press run.
- **Approval artifacts are strict `{attachmentId, contentHash}`.** Copying a whole storyboard ref (+asset, jobUuid)
  into `approvals[].artifact` makes `state.project` unparseable and every reader returns null ('no_project').
- **Proving on dev:** parse the run's `state.project` inside the worker (tsx, dynamic import of the schema) when a
  step says no_project; one-row fixes on `remix_runs` CAS on `version` with an undo file first.
- **A slides chat remix that stops after its parts: read `jobs.failed` before calling it a lost join.** slides
  `autoJoinDue` logs `remix_auto_join_wait why:parts_missing` when a part never started; a `start-failed:<run>:<part>`
  entry with "needs a top-up" means the credits ran out mid-run (parts after it never start). Re-starting spends the
  merchant's credits: only on the owner's OK, and size the credits first (each part bills at least the model minimum).
- **Fast-cut ads blow up into one paid part per shot** when every scene is `per_scene` and no neighbours merge (a 57 s
  ad with 35 cuts = 36 parts, each billed at the 4 s minimum). Check `plan.groups` strategies and seconds before a
  video go on a long fast-cut source.
- **Slides prod DB has no vault key:** `vercel env pull --environment=production <scratchpad>/.env --yes` (umask 077) from
  the slides repo, read it only via `secret-run ENVF=file:<that> -- sh <script>` using `DATABASE_URL_UNPOOLED`, SELECTs
  only, delete the file after. The vault `msg_api.dev` DB is not the DB the deployed dev msg-api container writes to:
  read dev msg-api rows inside the container.
- **A new caller → new route across repos ships the ROUTE side first.** A fail-open caller hides a wrong order (it 404s,
  falls back, and the old behaviour reaches a real merchant).
- **Ad Library video = server-side copy into OUR bucket.** slides keeps the Ad Library and returns a short-lived
  presigned `videoUrl` of its own copied mp4; yobo copies the bytes once (stable key per item, existing reference
  size cap) and reads it as an `upload` source. Never store or return the slides / CDN url. A template made from that
  copy is shared (org NULL) like a public link and carries the Ad Library item id from the copy key.
- **A bare read writes no breakdown.** The deconstruct writes the ref + blueprint; `remix_source_breakdowns` (and the
  draft template) are recorded by the analyze step inside a run. Anything that waits for a breakdown after a read alone
  (e.g. a staff estimate) must not loop back to "read" — offer the run with "Estimate not available".
- **Template fit is the category key** (`categoriesMatch`). p128 `product_type` is free text, often one ad's own
  description: never use it alone as a filter or chip; group types only when several templates share one.
- **Template runs keep `remix_runs.scenes` empty** (content lives in the template head): read scenes through
  `templateView` + `viewRunScenes`, never the raw column.
- **A saved template carries none of the merchant's data:** only the ad's own kept clips are reusable; product / brand
  names become `{product}`, prices `{offer}`; storyboards, merchant clips, picked music and offers stay on the run.
- **A staff move that bumps a run's generation must also queue the advance** (`advance/wake.ts`
  `enqueueWakeAfterCommit`, after the commit). Without it the run sits `due` with nothing to wake it (2026-11-06).
- **The staff Hold cannot hold an APPROVED template** (`repository/template-review-repository.ts:62`), and approve does
  not warn on a source over 30 s: both open as YMS-779. Until it ships, do not promise staff a way to pull an approved
  template from the UI.
- **Staff template review stays open**: staff can approve any template; missing
  delivery or rights show as warning chips, not server refusals. Keep only the staff check, the gallery's
  conversation-to-org tie, and a separate press for any paid run.
- **Staff ("house") runs use the existing YoboLabs org** through the `REMIX_HOUSE_ORG_ID` env, never a new org. Its id
  differs per env — look it up read-only (by name and staff membership), never assume an id.
- **yobo drizzle `_journal.json` merges:** keep develop's entries, order and `idx` exactly; append new tags with the
  next `idx` and a `when` above the current max. Sorting by `when` or renumbering rewrites hundreds of lines.
- **A native SOURCE run starts its own analyze (yobo `steps/front.ts` autoAnalyze).** A yobo-owned run created at
  `reading` with a source blueprint has no slides to start `remix_analyze`; the front pass starts it once the blueprint
  is `done`/`failed` (failed → the one-line refusal + [Try again]) and waits while it is queued/running. Without it every
  native run sits at `reading` forever (dev 2026-11-06). A journey test must go past "the run wakes" to "analyze starts".
- **Old side-chat binding (being removed, see the web-remix rule).** A side-chat run's HOME (`state.conversationUuid`) was the side
  chat; the merchant's WhatsApp chat rides as `state.webChat.whatsApp` (nudge + final video only, `withWebSurface`).
  `state.webChat.sessionUuid` binds the run to the side session; a web card tap off Main Chat is allowed only from that
  session of the merchant's own OPEN run (`sideChatRunOf`), else 403. msg-api forwards WEBCHAT remix **button taps only**
  (typed text / photos stay with the agent).
- **A WEBCHAT turn carries NO customerRef.** The remix tools' actor (run creator, recorded WhatsApp chat) comes from the
  owner of the chat session the trusted `X-Cadra-Session-Id` names (`findSessionOwner`); without it the run has no
  creator and tap auth / deep link cannot match.
- **msg-api `contact-thread` spans every chat of the contact.** A per-chat read (side chat history) uses
  `GET /platform/conversations/:uuid/messages`.
- **That per-conversation `/messages` answers `direction` in UPPER case** (`OUTBOUND`/`INBOUND`); the contact thread
  answers lower case. `conversation-thread.server.ts mapThreadRow` lower-cases it. Without that, every side-chat row had
  no direction → `classifyRemixTurns` (outbound rich rows only) dropped every card → the SDK showed the welcome screen
  (it merges injected rows into messages, so 0 rows = welcome), and the merchant's own lines read as assistant.
- **Remix panes poll only while the tab is visible** (`useVisible` in `useRemixHistoryPoll.ts`). A background cmux tab
  never polls, so a proof sees no card: set `document.visibilityState` to `'visible'` and dispatch `visibilitychange`
  first.
- **On the product menu every catalog row starts the PAID product sheet** (`fast-asks.ts pickFastProduct → startSheet`);
  "Add a new product" (`needs:pnew`, a photo ask) is the only free tap. The web list card always shows pinned free/exit
  rows (`LIST_PINNED_ROW_IDS` in `RemixTurnCard.tsx`) and See all expands IN PLACE (never a link out of the chat).
- **One Cadra key cannot reach two orgs.** When the web chat agent lives in another Cadra org than every other yobo uuid
  (dev), the chat proxy + chat artifacts + reach checks of the chat's own uuids use `COPILOT_CADRA_API_KEY` (falls back to
  `CADRA_API_KEY`; prod unset). A Cadra key with no `created_by` sees only default-workspace agents: set the creator to
  the owner of the agent's workspace.
- **Run-state side writers need an allow-list row + a state-only guard** (`run-machine-writers.test.ts`): `web-surface.ts`
  writes only `surface` / `webSeenAt` / `webNudged`.
- **Proof runs:** drive a hidden cmux tab with the page's own `fetch` (send via `/api/v1/copilot/webchat/ingress`), never blind UI typing — a blank background
  tab sent a message into Main Chat. A background tab's `innerText` is empty; use `textContent`/aria-labels.
- **Slicing a long suite on mini-run:** a detached runner script (setpgrp + background) gets reaped; run each
  `--shard=N/4` as its own background tool call instead.
- **Start entry paths.** A run starts from four entries: the agent's start tool, a ready-ad card tap, a ready-ad list row on a run, and the gallery pick. A rule added only in the start tool misses the other three: put start-time rules in the shared start function, or wire every entry.
- **A start with no usable source does not refuse.** The start tool returns a not-started fact (reason, message, next, changed false), and the app posts the ready-ad cards itself. The shown-in-chat flag sits at the top level of that result.
- **Every summary of a run carries the run's facts.** A read without a run id takes the open-ask path, and that path must still return the latest video, the phase and the review state. An open-ask-only summary let the agent say a finished draft did not exist.
- **A Remix entry's research turn belongs to the app.** The message layer asks the app for a first-research check before it delivers the onboarding reply. When the app has posted the material ask or the cards, the agent's root reply text is dropped. A failed check is logged and falls open; the switch flips together with the agent pointer.
- **Guards keyed on the trusted customer reference miss spawned roles,** which carry none. Gate on the chat instead (execution, then conversation, then open entry). The entry gate refuses every start except a shown card.
- **Agent-facing links use entity kinds.** A link the agent gives the merchant must be a kind msg-api renders for agent replies; any other marker is stripped and leaves a dangling "right here:". Review links use the review kinds for storyboards and videos. Kind names must not start with `remix`, since the Cadra roles forbid that prefix in WhatsApp links.
- **A set-aside run takes no typed answer.** The typed-answer path skips set-aside runs, and the set-aside is written before the scratch refusal, so a later set-aside overwrites its time. To know whether a run was aside at a moment, read the tool logs, not the set-aside time.
- **`remix_asks.action` is the first button's prefix, not the card.** A list, a product confirm and a pick card can share one action. Never group or close asks by action alone: use the item key family and the explicit supersede pairs.
- **Every picked product reaches the writers.** A product row without scenes goes to the writers as "to place, at least one", listed with its row id. The beats writer names each scene's products, and the app fills only an empty scene list from that, so a photo goes only to those storyboards.
- **The needs list never waits on a product search.** An empty catalog means no product with a photo. A fresh site scan's rows show "I'll find it on your site"; a refill binds or draws them and posts at most one line after the list.
- **A catalog product with no images resolves as a name-only asset.** Anything that treats a resolved catalog asset as a picture must check its url first; the brief once failed every run on that.
- **The entry rewrites a ready-ad link to a template id before the entry card check.** Any entry rule about a merchant's link must also hold for the rewritten shape.
- **A video sent in WhatsApp reaches the run only through its stored org file.** The run takes that file's id (the attachment id is the stored artifact's id). The chat media id from the message context is not a file id.
- **Threads sources:** yt-dlp has no extractor for Threads. The post's public embed page lists the video file, and the fetch reads it there.
- **Remix replies bypass msg-api's logs.** Remix lines post from the app straight to the gateway, so msg-api's broker logs show no outbound for them. A quiet-tap or no-reply check reads the run's delivery rows and events, never msg-api outbound counts in a time window.
- **There is no source length cap.** The source fetch reads the whole video up to a fixed byte cap; over it, the first part that fits is read and the reading carries the trimmed flag. The reference byte cap sets the analysis-copy size, not a fetch limit.

- **Turn kind:** a wake (agentHandoff, automationIngress) never carries an inbound message id, on any channel. yobo treats a present id with unreadable words as her turn (turn-kind.ts merchantInboundOf), so a wake with an id takes the her-turn branch of every remix tool. When a tool acts as if she spoke on a wake, read the trusted X-Inbound-Message-Id source first.
- New data on a merchant remix run (a record, a manifest, job facts) is a sibling key of `remix_runs.state.project`, never a field inside it. `RemixProjectSchema` is strict: an unknown key fails every `safeParse` of the project (advance, apply-port), and an older build after a rollback rejects the run. Readers take `state.project` / `state.templateId` by key and ignore siblings.

## Video parts

- Any new billing or length path reuses the part-billing helper (`partBillSeconds`) and the one-second overflow trim, never the raw billed seconds. Otherwise a 15.07 s part bills 16 s, the video model refuses that duration, and every approval fails.

## Stop path

- Stop: yobo `services/video/remix/stop.ts` (stopRemixAndChat, then stopRemix, then cancelRemixRunTx via executeRemixCommand cancel). Phases in FINISHED_VIDEO_PHASES are never cancelled.

## Org lookup and shared templates

- Owner-inbound takes a chat's org from the action-token and ask rows (by conversation), not only from ad video jobs: a fast or template run has no job until its first paid step. Helper: `remixOrgIdsOfChat` in `tap.ts`.
- A merchant-RLS read of source breakdowns for a template run returns nothing. Use the guarded privileged read (`sharedTemplateCopyOf`): an approved template on that breakdown, org null, universal or own; the copy's org is the merchant.

## Job to run match

- A submitted remix part's `input` is the provider request. Its remix id lives in `target.remixInput`.
- Any query that matches jobs to a run uses `remixField('remixId')` (job-fields.ts), never `input->>'remixId'`. The latest run video lookup (steps/review-video.ts) depends on this; a wrong match sends a fast approve ask without the video.
- Make jobs (paid make, [Fix it] send-backs) are rows in yobo_jobs: job_type remix_video_make, subject_id = the remix id, attempt = 1 + send-backs, facts.sendBack = her change words, failure_code on failure. ad_video_jobs and jobs hold no row for them; read yobo_jobs for "exactly one send-back" proofs.
  - A send-back or QA bounce bumps attempt, and the take request id carries the attempt, so every paid take re-dispatches. The platform pays: the spend is recorded only in facts.spend, never on her balance. A Fix it cost estimate counts a full re-make.

## Join and keep scenes

- Keep scenes are kept clips. A path that relies on keep scenes must check that the join actually plays them: keep slots were skipped in the full path until a generation fix.

## Clip runs: the product sheet

- Clip runs (templates/clip-run.ts) send the paid product sheet (input fast sheet) as the second image, not the raw catalog or research photo. The raw photo changed the product from shot to shot.
- A catalog product with no usable photo (one the AI drew) is never sent to a part as a catalog id: the part uses the approved product sheet as the product picture. An unresolvable brand reference is dropped from the part's references and logged, never a reason to refuse the part. A product with a catalog photo keeps photo and sheet.

## Scene indices and template copies

- Every job apply drops scenes that lack a scene index, and writes the result back. Any new seed of the run's scenes must set the index, or the first job apply wipes them.
- A template run's `project.source.url` is the donor org's own copy, not the ad link. A lookup by that URL finds nothing. Find the source copy through the run's own breakdown (`findSourceCopy` falls back to it). Never treat a copy URL as a source key.
- Template copies are private uploads. The deconstruct step reads upload sources by plain HTTP, so use the stable unsigned own-bucket URL as the reference key and sign the GET at fetch time. A public URL is refused; a presigned URL as the key breaks blueprint dedupe.

## Review storyboards on WhatsApp is a link, not a reply button

- The remix role writes `[[open_app:review_storyboards:<remixId>]]`. WhatsApp sends it as a `cta_url` message and never reports a tap, and yobo has no review page-view signal. Measure delivery by the msg-api outbound kind `cta_url` with a `/remix` review destination. A watch that matches button ids finds nothing.

## Prod worker image can be replaced out of band

- A hand `docker` deploy on the prod worker host can prune the captain's staged images and keep old code. Before any "worker LIVE" claim, check the `worker-service` image tag and grep the content inside the running container. The captain's swap line alone is not proof.

## Tool results and session rows

- Cadra tool results are in `session_messages` rows with `role = 'tool'` (join on `execution_id`). `agent_executions` holds the task input and final output only; a tool-result token searched there is never found.
remix_asks keys a run by remix_id. run_id is a separate nullable column, so a query by run_id can return 0 rows for a run that has open asks. Query a run's asks by remix_id; "0 rows by run_id" proves nothing.

## Native template start dedupes per chat

Native template start dedupes per chat: an open run of the same ready ad in phase `reading` or `needs` in that conversation returns `already_started {remixId}` (`native-source-start.ts`, `sameChatTemplateRun`). `fresh:true` is read only by the agent tool (`remix-tools.ts`) and never reaches this start. A new run of that ready ad needs the agent tool path or a finished earlier run.

## Scene seeding: three paths

A run's scenes come from one of three paths: native (advance/plan-start.ts, no template), a ready-ad template (templates/project-seed.ts), or an own video (template/from-source.ts, read back through template/view.ts viewRunScenes). A change that adds a scene kind or field lands in all three, and every reader of run scenes (needs, sheet gate, beats request and check, storyboard counts, join) is checked for the new kind. Prove it with one dev run per path.

## Jobs and the board

- A job that stays "working" with no pickup: read `yobo_jobs.facts.cardMoveFailed` before the runner log. A 409 `transition_rejected:no_edge` means the Cadra job board has no path between the two lanes. The fix is an edge on the board, on dev and on prod; the runner is not the cause and sending the change again does not help.
- Stopping, one stop per thing: a new video or a waiting remix = `run/stop.ts` `stopRemix` (it also stops the open make job, after its own commit); a change = `remix_job_stop`. The owner agent reaches both through `job_update {state: cancelled}` with the job's id, the remix id or `job:<type>:<id>`. `stop_work` never stops a Yobo job.
- A fact for the owner must stand in both places she can write from: the [Current remix] block (web Main Chat only) and `openAsk.openRemixes` (`chat/result/open-runs-facts.ts`, WhatsApp and iMessage). Test one turn on each. Before you call a wrong answer a model fault, list the tools the turn had loaded and what each one answered.
- Where the result of a change lands: the job field `askedIn` (the chat she asked in); for older jobs without it, the remix's own chat. `requestedBy.conversation` of a job asked in chat is the Cadra session id, never a chat id: do not send to it and do not count with it.
- Which remix is current is read in one place, `web-focus.ts` `openRunOfConversation`: the video she just kept, then a run with an open question, then the newest pin. A change to "current" is proven on the real SQL with a second open remix that has an open question in the same chat, and on dev with that same state; a test of the pin write alone proves nothing.
- Whether a video is being made is asked of `runningVideoJobsOf` (`video-production/run/open-video-jobs.ts`): it reads both kinds of work, the make and edit jobs (`yobo_jobs`) and the remix's own steps (`ad_video_jobs`: question list, join). Never read one of the two tables alone. The chat's current video (`openRunOfConversation`) can be a delivered one: a reader that asks "is something going on" also looks at the newest job, and only working counts.
