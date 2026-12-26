# Tester rigs: driving WhatsApp and the web chat without a phone

Read when a tester run must go through a WhatsApp turn or the web Main Chat from a machine, not from a phone.
Hosts, connection ids and secrets live in the inventory and the vault. Use the placeholders below.

## Dev WhatsApp inbound (no phone)

- POST `http://127.0.0.1:3100/api/v1/webhooks/gateway/<connection-uuid>` with the header `x-gateway-secret`. Run it INSIDE the msg-api container over ssh. The yobo script `scripts/remix/e2e/driver.mjs` (`inbound()`) does this.
- The dev test line's connection uuid and the tester's dev chat (msg-api conversation id) come from the inventory, not from this file.

## Test contacts

- A fresh test contact is any fictional digits used as `phone_number`. It gets its own conversation and auto onboarding.
- Onboarding needs about 12 min of answers before a business exists: name, topics, spend, Instagram handle, website. A phone with no business answers "Can you make me a video ad?" with onboarding, not with ready ads.
- The first inbound message to a new conversation shows the business picker, and the agent does not read it. Send the test message again after the conversation is bound to the agent.

## Open remix swallows new input

- An open remix in the chat swallows a new link and "make me a video ad" (it replies "Your remix needs your OK on the draft video" with no agent execution). Test link routing on a phone whose remix is not open.

## Local WhatsApp (fake gateway)

- The fake gateway implements msg-api `gateway-client.ts`: `/oauth/token`, `/api/v1/whatsapp/send/{session,template,interactive}`, `/typing`, and answers `{provider_message_id}`.
- Inject a turn with `local-env exec msg-api --env <env> -- node <absolute-path-to-script>`. The secret comes from the env, and the script path must be absolute (the working directory is `msg-api`).
- With local Cadra off, the agent's remix tools call DEV yobo. Remixes then land in dev rows and the dev web chat. A WhatsApp turn does not exercise local yobo fixes: prove local yobo fixes in the local web Main Chat.

## Local web login

- Sign in by NextAuth credentials in the same tab: `GET /api/auth/csrf`, then `POST /api/auth/callback/credentials` with the form fields `csrfToken`, `email`, `password`, `redirect=false`, `json=true`.
- The "Continue with email" screen can hang on the auth service. Use the credentials call instead.
- Prod web rig login for the remix test org: the vault key `agent_accounts.yobo_prod_remix_rig_password` (not a `yobo_*` section), injected with secret-run into the test's env. Run `secret-run --has` on that key before reporting a missing login.
- Prod Back Office login for rigs (the agent account, which can also act for our own test businesses): vault key `agent_accounts.yobo_prod_bo_password`, passed through the secret-run env, never as an argument. Take the lock row first, note the login's current org, restore it at the end and read it back. Before you report any login as missing, run `secret-run --has` on the `agent_accounts` names.

## Side chat timing

- The web chat polls only while its tab is in front. Bring the tab to the front before waiting on a reply.
- A draft or final video that fails with a provider HTTP 400 shows "This video isn't working out" with no progress line before it. Check the run record, not the chat.
- A Theme Pack flag or finding proof runs on a FINAL: make one final from a flagged draft. Drafts never show findings (views.ts runItemView shows them on final, ready jobs only), so a draft viewer without a finding is not a FAIL.
- A Theme Pack draft renders only on the accounts in `ads_gen.theme_pack.draft_image_accounts` (no row: the default chain, logged). A no-fallback proof reads each draft item's rendered provider and attempt count; a happy-path run does not prove the all-accounts-fail path.
- A proof of a research or photo-check fix asks with new words or in a fresh conversation, then reads the new ad_requests row (created after LIVE) before counting it: a repeated ask reuses the run's open request and proves the old code.
  - A proof turn that needs no earlier history (not a remix start: a remix always moves to Main Chat): open `/chat?ui=desktop` and click the New side chat control (aria-label "New side chat"). Plain `/chat` is one thread per org and carries earlier turns and refusals into the next proof.
- A no-photo product proof names its path in the brief before any paid step: the web picker refuses a photo-less product (that refusal is the web proof); chat research fills a photo on any org with web or IG presence; the failed-tile path needs an org with nothing findable.

## Gallery use resumes runs: one open run per proof org

Before a dev remix proof, count the proof org's open runs. Run proofs in an org with one open run at a time, so a fresh proof does not resume an old run.

To judge an image-remix run, read `remix_runs.state.image` (`read.status`, `needsFill.asked`/`picked`, `adsJob`), never the `phase` column: image runs keep the same phase by design.

A proof that needs a fresh run starts from a ready ad the org never used: "Use" on an ad whose latest run is unfinished reopens that run and no new owner turn fires; when the latest run is finished, Use opens a new run. Read the run id in the database. Find unused ads by `remix_runs.ready_ad_template_id` OR `state->>'templateId'` (the column alone is often empty), then pick a card whose `?preview=` id is not among them. The row counts only when the run's created_at is after the tap.

A proof run is found by the chat it was started in, never as "the new one in the list": read `remix_runs` of the shop by `state.webChat.startedIn` (a video asked for in a side chat lives in Main Chat) or `state.conversationUuid`. So several scripts can run side by side in one shop, each in its own side chat and tab.

A low-credit cancel proof starts from the Ad Library path (the run carries `adLibraryItemId`): its credit gate fires at reading time. A ready-ad Use in a low-credit org does not hit the gate at start and goes to needs.

On Main Chat the first textarea can be the org switcher search. Select the chat composer by a textarea whose placeholder does not match search, confirm focus before typing, and after a typed ask read `users.current_org_id` to prove no org switch.

A no-owner-wake proof counts owner agent executions linked to the run id in a fixed UTC window after the action (platform steps such as the teardown are not owner turns), plus the wake result line in the web and worker logs.

Two runs in one chat (needs-choice and multi-ask proofs): start both by typing "remix this <ready-ad source link>" in the same WhatsApp thread; a web gallery pick opens its own chat, so its asks never count with the first run's. The paid-ask and press checks count open asks per conversation.

A proof that writes data (re-read, rebuild, re-clean, teardown) records its undo ids and runs the undo before the verdict goes out when the proof fails. A code revert never reverts data: list the rows the failed code wrote and undo them.

Rig typed-word cases: before each typed line, read the chat's open asks and confirm the ask under test is the newest in that conversation (any run); otherwise the line answers another run. With decoupled input on, typed text reaches the owner agent and money rules are enforced in the press path, not the typed-yes path: prove them through the owner.

A proof that typed words never start paid work runs with exactly ONE paid ask open (the case where a paid-yes receipt can match) and again with several; a pass that rests on "several paid asks open" proves nothing.

A tap on `needs:use` submits the make and starts paid work; a no-spend brief taps `needs:change` for a free tap on a needs card.

A progress or narration UI proof runs on a turn that hands off to a child (pane open plus an edit, so the editor child runs). First confirm a narration row arrived on the stream; if none arrived, the result is "not reached", never PASS or FAIL of the drawing.

## WebKit pane and entry links

Web login for a WhatsApp test phone's own org: mint a dev chat-entry link through the msg-api caller route. A cmux WKWebView pane does not keep the entry session, so prove it in Chromium.

## Web rig: held hero ask and the button path

- Web rig, held hero ask: the buttons are in the remix pane (chat card → "Open What we need" → chip). The button path draws storyboards in the worker with no Storyboard role run; a role-speed proof needs owner handoff turns (or a local replay), not gallery runs.
- A card counts as having buttons only when each label's text node sits inside an enabled `<button>` (`closest('button')`, not disabled). Labels in prose or list items are not buttons, even when the screenshot reads the same.
- Grade a needs-question fix by behaviour: what Main Chat and the Needs page ask the merchant. A stored question's `answeredBy` is the writer's raw mark and the owner is decided at read, so a stored "merchant" is not a fail by itself.
- A rig selects a product by the card's data-remix-tap (needs:r…) or the exact product name, never by position in the button list: org-switcher entries are buttons and a wrong click can switch the shared login's org.
- A card that shows no buttons on web is read from the page's own history call (`/api/v1/copilot/webchat/main/history`): the card row needs contentRich (kind "buttons") and its remixId; a null contentRich is a payload fault, not a render fault. Report ids and keys only, never her text.
- A choice-card tap fix (for example [Make ads]) is proven from a turn that makes the agent post that card, or a stored card: a plain "make ads" ask makes the agent start the ad set itself and post no card, so the fixed tap is never pressed. Check the card is on screen before the tap.
- A proof of a button holds one run where another card is posted in a second chat between the offer and the tap: a button that works in one chat can be dead once a card lands in another. Read the action row after the tap, not only the reply.

## Theme Pack text-fit proofs need a new drafts run

A Theme Pack proof of the copy layers (headline, support, CTA) runs on a NEW drafts run, whose writer writes the copy.
A draft Edit or Vary keeps the source item's copy: her note is read into logo, text-box and picture changes only, so it
proves nothing about text fit.
A copy layer that does not fit at its floor size is left out and listed on the item's check as `textDropped` (its unfit roles). A headline-at-least-support proof needs a draft that drew the support line: a draft with support in `textDropped` proves nothing about it.

## Lane proofs read by the lane owner

- Each proof set holds one run where the thing is named as a shop would say it (by its product or what happens in it, not by its title), and one where a second thing of the same kind is waiting or being made in another chat. Read the stored rows of both after the turn, not only the reply. A proof typed with the exact title passes where a shop's own words fail.

A lane proof whose bar is a DB row or log line names who reads it before the run starts: the lane owner holds the lane DB and logs (testers cannot read them). Ask for the read with the run id and tap time.

On the local lane keep the run page open until the job ends: the lane reads a finished job back only on a page read, while prod reads it by itself. A job that stands at working after its session said DONE is that, not a fault, until the page has been open for a minute.
- A look at what a worker writes (list, script, video) counts only for a run started after the captain's workers line, not after the web line: the two can be 15 minutes apart, and the old worker's text looks like a failed fix. Name both times on the proof line.
- A new button is proven by a real tap answered by the served agent, on the lane, at least twice. Tests call the tool the author had in mind; the agent may answer the same tap with `press_button`, `remix_job_post` or `remix_set`, and one of them can still follow an older rule. The test table holds the tap through each of them.
- A FAIL on an old lane run names the row that caused it. Before it holds a cut, check two things: the current code can no longer make such a row, and a read-only count of that kind of row on prod. Both clear and the change itself passes: the cut goes, and the leftover is its own box. Rows on prod, or code that still makes them: it holds.

## Grading an ad ask

- Find the `ad_requests` row created after the ask time, and check that each job's request id matches it. A repeated or reworded ask in the same chat can reuse an older staged request and start paid work without a Make ads tap.
- To test the photo judge as down, use a unit test or code-level fault injection. A system_config key cannot do it: an unknown function key still runs the judge, and `ads_research.photo_qc_timeout_ms` is read only by tests.
- A static-ad text layout proof reads the stored item, no rig: `ad_set_items.layers` gives each text element's bbox, fontSize and backing; pad each box by the pill pad from its config row (`ads_gen.theme.text_pill`), report every pair's intersection in px, then view the stored picture (download inside a child, never print the URL). A natural or earlier test job after LIVE serves; no new paid draft is made for it.
- A proof about words, logo or product on an ad opens the finished picture and compares it with what the chat said: a card that names her words proves nothing about the picture. In a chain of small changes open the picture of every step, because one step can undo the one before while each reply says done.
- A logo or layout placement bar is read on box crops of the rendered picture (the @box from check.layout against the drawn mark), not only on the checker's layoutOutside fields: the checker misses partial overflow. Record both on the proof line.
- A logo change is proven on the kinds of files merchants upload, not only on the one that broke: flat coloured square, flat black, mark on a white sheet, thin wordmark on white, transparent light and dark wordmark, photo, gradient icon, round tile, small rough jpg. Each on a pale, a busy, a dark and a same-colour picture, and every cell is looked at.

- A paid step on a run belongs to the person who started it or an active owner or admin of that shop. For a proof on our own test shop, one agent login adds a second one as admin on the Back Office page, the second presses once, the first removes it; a login cannot remove itself. Read the member list before and after, and list what stays (a sign-in record, a login role, a member row marked removed). Never on a real merchant's shop.

## Name the target row first

- Before a proof turn that names a video, read the shop's runs from the database: the name must fit exactly one run, and that run must stand at the step the story is about. When it fits several, or the run was thrown back by an older fault, choose another run or shop. A turn that landed on another run is a finding about naming, not a verdict on the story.
- Before a proof stops, changes or deletes a row, the brief names who made the row and in which chat it lives, read this turn. Only rows made by the rig login itself are targets; a row a person made stays untouched, in a test shop too.
- A stop is proven on the run row, not in the reply: 90 seconds after it read phase and `updated_at` of every run made in the minute around the stop. A start that was under way can make its run after Yobo answered that the work is stopped.
- A question asked twice on WhatsApp: read the run's delivery steps (`remix_run_steps`) before you call it a fault. A made-up number never receives (`yobo:messaging` `references/message-rules.md`), and Yobo asks again after a failed delivery. Repeat it on a number that can be reached, or on the web.
- A proof line that names no video ("make the music quieter in my video") runs on prod only in a test shop whose remixes were all made by the rig login. In a shop shared with people every line names the video.
- Before you take over a rig login, wait for the earlier rig's RELEASED row: its clean-up sets the stored shop back and moves yours too. Read the session's shop right before each send, and count a row only when it is still yours.
  - Before a rig switches shop, close every other tab of its browser context: an open page of the old shop pulls the login back. Switch, then read the shop on the row the first action made, not only in the session.
  - A browser helper is ended after 60 minutes and does not come back under the same name: every call then ends with "received SIGTERM". Give `BU_NAME` a new ending each half hour; the signed-in pages stay. A Chrome slot nobody used for 40 minutes is quit and its contexts are gone: sign in again.
- A PROD test shop without credits is never replaced by a new shop made for its free credits. Ask the chief; with a yes, add them in Back Office as the agent account, with the reason, and write the transaction id in Reports.
- A proof by numbers is followed by one sheet of all pictures, looked at whole. What looks wrong and has no number gets one before the proof is called met.
- A proof that a change starts from the version she names runs on a video with at least three delivered versions, names a middle one, and compares the base asset of the new job (`facts.exportAssetId`) with that version's file. Stop the change after that read: no finished edit is needed.
