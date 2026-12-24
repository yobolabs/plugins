# WhatsApp journey

Back to [SKILL.md](../SKILL.md). Read when adding, changing or debugging any chat step of a remix.

## Principle

Chat is a doorway to the web ([SKILL.md](../SKILL.md) § Principles). On WhatsApp and iMessage a remix question is the owner's words plus one button into the matching mobile web page (run page, gallery, pricing). Choices (products, packs, ads, Looks good / Change, Make it) are made on the page, never as buttons or a list in the chat. The owner posts the exact webLink marker its fact carries and names no button: a gate-owned `open_app` kind, never `[[open_app:path:…]]` (notify-only; msg-api drops path markers from owner replies, `onboarding-app-link.ts`). Proof: one WhatsApp turn with one button, tapped, page loads. Web Main Chat keeps its cards. Rows below that describe in-chat choices are the old journey.

Fixed actions are deterministic and bypass the agent. A button tap is routed by msg-api to yobo, which moves the remix
on itself (an idempotent advance of the run). The agent (one general chat agent) only handles free text and questions,
via typed remix tools (`remix_start/get/set/scene/make/approve/edit` + payment tools), never a free-form `call_tool`
for remix writes. Tool arguments: ids come only from a tool result or the merchant's message; `answers` is ONE JSON
string (an object whose keys contain ':' broke every "Use these").

### WhatsApp first (SKILL.md P3 + P6)

- Every step is a **button tap** in the chat (msg-api reply buttons -> yobo `tap.ts`), never the agent, never typing,
  never a required web page. A web link is an optional extra.
- **Every line remix posts itself speaks in the agent's Instinct persona** (p126, Yobo KB `yobo-agent/_specs/p126-instinct-persona/skill/persona-rules.md`). Copy rows and code
  fallbacks are written in that voice and scored with the Jev voice scorer (precedent YMS-490). Never a machine line
  ("That button cannot do this now").
- Every failure is **ONE plain line** in the chat's language saying what happens next, with a button when there is a
  next step. Never silence, two lines, or a contradicting line. The line names the step, the part when known, the cause in
  plain words, and what each button does; an unknown cause is said as unknown. Never the bare "That step didn't work".
- A merchant stop ends the run itself and every other live remix in that chat, never a finished video (joined, final, exported, posted). Its one line comes from the stop result's run field: only an ended run says stopped.
  - A reply that says a remix is in progress reads the run phase first. A cancelled run is said as stopped with its real reason; a resume after top-up is promised only when the run state shows a resume path.
- The agent handles free text and questions only, with typed remix tools. It never presses Approve, never states a
  price, never promises text/logos drawn by AI. Detail: below.

### Words the merchant sees

- **Say "Remix", never "Remake"** (UI copy, routes, code names, docs).
- **Never call the source ad "your ad"**. The merchant's ad is the remix; the one being copied is "the original ad" (id "iklan aslinya", es "el
  anuncio original") in every line, copy row and prompt the merchant sees.
- **The shared source assessment (why it fits) is model text in no stated language.** A non-English chat does not get it in its own language until a translation step exists.

## Tap ids

| Prefix | Meaning | Examples |
|---|---|---|
| `needs:` | answer the questions step | `needs:use`, `needs:change`, `needs:ai` |
| `go:` | answer a recorded go ask (`make:<what>`) | `go:yes`, `go:change` |
| `make:<what>` | what a go starts: `storyboards`, `videos`, `join`, `final`, `cut` (approve + export), `export`, `redraw` of named scenes, `remake` of a named video | |
| `go:post…` | post the finished video (NOT a go ask) | `go:post`, `go:postlater`, `go:postinstagram`, `go:postfacebook`, `go:postthreads` |

A go binds to an open ask, never to a stray "yes". A tap with no handler falls to the agent: that is a bug.

**msg-api forwards only ids matching `^(needs|go):[a-z][a-z_]*(:[A-Za-z0-9_-]{16})?$`** (`msg-api`
`remix-tap-forwarder.ts` `REMIX_TAP_ID`, dev + prod since 2026-11): lowercase + `_` after the prefix, plus an optional
16-char action token. Any other id silently goes to the agent. A new id must also be added to yobo
`REMIX_TOKEN_ACTIONS` (`extensions/video-production/chat/input/token-actions.ts`), or it goes out bare and a yobo-owned tap answers
"That button is old". (Corrected: this line used to say `[a-z]+` only.) It also forwards a WhatsApp photo with no tap id
(`nativeReplyId: null`, `photo: { attachmentUuid, mimeType }`, caption in `text`) — see *Needs list and chat photos*.

A tokenless tap has two exits. On a run with no jobs it goes to the agent. On a run with jobs, a bare paid go gets a bare-tap fact and the agent answers; nothing is pressed. Some live buttons are tokenless by design (`needs:pick_ad`, `needs:try_anyway`, `needs:add_none`), so a scan for bare taps must filter to paid go ids.

## Steps as buttons

link/ad pick -> "studying it" -> breakdown (one short message) -> needs list (one message, everything missing, own
catalog products by name, chat's language, at most one short question per message) -> [Make storyboards] -> "Storyboards
ready: N" (the pictures first, then the ask) + [Approve all] / [Change one] -> [Make the video] -> parts render and
JOIN BY THEMSELVES -> ONE joined video + [Looks good] / [Change a part] -> [Make the final] -> finals joined by
themselves -> [Approve it] -> "Your video is ready." + the MP4 -> [Post it] / [Not now] ->
"Posted: <link>". [Approve it] (`make:cut`) is ONE tap = approve the cut + start the export on that same go (the web
"Approve and export" button); there is no separate [Get the file] step. [Try again] (`make:export`) appears only when
the cut was approved but the export did not start.
**The merchant gets the assembled video, never the parts**. When every part has landed, the join starts by itself: no parts
approval, no join ask, no web-only review step. The ad's own music is laid once, cuts on its beats. Part clips are shown
only after [Change a part] (one button per part). A web link is an optional extra under the video, never the only way on.
Failure of any step: ONE line + [Make it again] / [Try again]. A photo sent in chat binds to the product row it
answers; the matcher never swaps products.

## Needs list and chat photos (front)

- **No placeholders, ever.** Square-bracket placeholders (`[your product]`, `[your website]`) lost merchants at the
  needs list. Two layers stop them: the Cadra `remix_needs_writer` prompt forbids them (it once *instructed* them —
  check a function's own system prompt before blaming the model), and yobo `needs-message.ts` fills them from the
  org's data or strips the brackets in rows/questions and DROPS any suggestion that still holds one.
- **A found catalog product shows by its own name** (the row's pick label), never the writer's "your product".
- **At most one question WITHOUT a suggestion per message.** Suggested answers all show (the [Use these] tap saves
  exactly them, `needsSuggestionsById`); extra unsuggested questions are held (log `remix_needs_questions_held`,
  LIMITS row). Duplicate rows/questions are dropped.
- **Logo is optional, asked once** when the writer's logo row is missing or the org has no logo anywhere
  (`needs-facts.hasLogo`).
- **Ask a need only for what the agent cannot find or decide itself (P0).** A needs or plan confirmation folds into the
  next real step, which the merchant can still Stop or Change; it is not a separate "shall I" message.
- **Chat language is stamped at the start, never looked up later.** msg-api `by-execution` maps a run to its chat only
  WHILE the run is live; a needs list lands minutes later and read null → English in non-English chats.
  `stampRemixChat` stamps `reply_language` on the analyze job with the chat; delivery, the tap and the needs writer
  (variable `language`) read that stamp. `ad_video_jobs.reply_language` defaults to `'en'` NOT NULL, so `'en'`
  cannot mean "unknown" — treat non-`'en'` as stamped.
- **Matcher: the best NAME wins, a photo only breaks ties** (`needs.ts` `nameScore` = shared tokens / union, short
  tokens kept). Preferring "any described candidate with a photo" swapped look-alike products. A generic product row
  (no name words) still takes a pictured catalog product.
- **A merchant photo is kept on a run only while that run collects photos.** That is phase `needs` with no ask open, or an open ask that takes a photo (needs, photo, product, plan, sheet cards). In any other phase or ask the photo is stored as an org file only and the owner gets it as a fact; the owner adds it with `remix_set { photoFileId }`. At needs, photo, product and plan asks a photo that arrives WITH words (its own caption, or an earlier unanswered message of the chat with words) is not kept by code: the owner gets the photo and the words as facts and keeps it when the words say it is for this video. Code never guesses what the words mean. A photo with no words is kept. msg-api's stand-in text for a captionless photo ("Customer sent an image") is system wording, never the merchant's words.
- **A photo sent in chat** (no tap id) is forwarded by msg-api to `owner-inbound` like a tap. yobo `chat-photo.ts`
  decides the row from its own DB (msg-api waits 5 s): caption says logo → logo; missing product row or a
  photo-less catalog product → product; the logo the list asked for → logo; else the main product row; past the
  needs step or no list → `handled:false` (agent). After the response: resolve msg-api's stored key (the bytes are
  still `pending` at forward time → retry, LIMITS row), product → org File (`agent_artifacts`, channel `whatsapp`,
  idempotent on the attachment uuid) + slides `remix_set { needsPick: { rowId, assetId, from: 'whatsapp' } }`;
  logo → `saveMerchantLogoLink` (org `brand_assets`, stable public URL — the end card stores the URL in its
  snapshot, so a needs-row pick alone is not enough) + the logo row's pick. One line back, or one "send it again" line.
- **A typed answer to a choice ask counts as the choice.** A held list is released by every path that promises it: a typed change at a breakdown choice is the choice, and the list no longer waits behind an unanswered one.
- **"Add another product" lists close when the needs list is used.** A press already on such a list is answered first, never dropped.
- **A typed decline reaches the leave-out check for needs questions as well as rows.** Otherwise it is saved as the answer and echoed back.
- Every needs object (product, person, place, text) stays overridable by the merchant at any stage, not only while the needs are open. The message that offers a fix for a defect on our side says the correction is free and states no fee.
- Who answers a needs question is decided by naming only what nobody but the merchant can know (price, offer, code, dates and times, the product's physical facts, whether to drop the ad's core idea, confirming the product); every other question is the agent's, filled from the business facts with a suggestion. A contact detail is the agent's only when it is stored, else the merchant's. Never decide by matching words of the agent-owned kinds (copy, call to action): each new wording slips past.
- **Plain text caps at 4096 characters and an interactive body at 1024.** Split a long plain list at 4096 rather than sending it as many messages, and keep interactive bodies within 1024.

## Getting the ad in (front entry)

- **The app speaks after a start, the agent does not.** A started remix posts its next line itself (the breakdown,
  or one failure line), and that line can land before the agent's reply. The `remix_start` tool result tells the agent
  to end its turn with no text; any agent "I'm studying it" contradicts a failure line. Stop narration in the tool
  result, never only in the agent prompt.
- **A link that is not one video is refused before any job,** in one plain line asking for a post / reel link
  (profile and channel pages: `profileLinkOf`). A failed fetch never says "try again" without saying what to send.
- **Too long = use the part we can and say so.** The source is cut to its first (cap − 1) s and the breakdown line says
  how much was read (`trimmed` on the analyze result → `breakdown_trimmed`). Only an uncuttable source fails, with the
  too-long line, not the "couldn't open" line.
- **Ad Studio screen remixes do not chain.** `moveChatRemixForward` is chat-only; a step a screen remix must take
  without a click needs its own server trigger (the needs list: `screenNeedsOwed` on the analyze landing + every
  `getRemix`).
- **Writers get one retry on bad OUTPUT** (Cadra `OUTPUT_INVALID`), never on bad input; a second failure is the job's
  one failed-step line.
- Fetch detail (yt-dlp sections, byte caps, YouTube from a datacenter IP → Apify tool): `remix-context` search
  "higgsfield gotchas remix front entry".
- **A pick tap is checked against msg-api facts, not only the entry.** yobo `remix-entry.ts` accepts a tap only when
  the facts' `customerRun` names this run and generation and its source message is the tap. A refusal returns
  `selection_required` with a `reason` (`no_inbound`, `id_mismatch`, `facts_unavailable`, `run_mismatch`,
  `generation_mismatch`, `not_a_current_pick`) and logs `remix_selection_refused`. Read that reason before
  guessing. A turn that never records `customerRun` refuses every tap (the YMS-750 incident).
- **A refusal's fix names the next tool when the merchant is waiting on an answer.** After the material ask, the fix says to read the recommended view in the same turn. "End the turn" is wrong there: it leaves a tap unanswered.
- **Re-showing cards already in chat sends nothing.** The same picks under the same idempotency key are a msg-api
  `duplicate`. The entry tool therefore does not re-post cards shown by an earlier run. It returns `alreadyInChat` and
  tells the agent to ask, in one line, for a tap on the cards above. A refused tap tells the agent the same and never
  to claim a start.

- **The same chat, execution and source starting twice returns the first run** (already started), and a set-aside run runs no pass.

## Go-ask rules (back chain)

- Typing a visible forward button's exact title (`go:*`) taps that button on the newest card. A typed go never reaches the paid step (`go:yes`). A typed "Change" still goes to the agent.

- **Who records the ask:** the delivery that shows the step records it, as that event's own run (`joined:<job>`,
  `failed:<job>`, `redo:<job>`, `exportfail:<msg>`), so the merchant's tap (run `tap:<msg>`) can answer it. Which ask
  a join records depends on the parts it joined: all final → `make:cut`, else `make:final` (yobo reads the part jobs'
  tier from its own DB).
- **One open go ask per chat session.** Recording a new one replaces the open one, so offer one next step at a time; a
  failure's retry wins over an optional redo.
- **A retry repeats the same tier:** a failed FINAL batch records `make:final`, never `make:videos` (that re-makes
  the drafts).
- **Reply buttons and an `[[open_app]]` link never share a message.** A message that needs the Review link keeps it;
  the redo offer goes in its own message with the button. No recorded ask → link instead of a button.
- **One press = one line.** A start the start route announces (videos, join) gets no line from the tap; a press
  that started nothing (`started: 0`) gets one plain failure line.
- **A refusal the merchant must hear is never HTTP 409.** The tap path reads a slides 409 as "this ask was already
  answered" and stays silent; refuse with 412 (or 400) and the tap posts its failure line.
- **A tap that posts nothing is never silent (R10).** Every tap outcome that leaves the chat without a new line
  (`not_blocked`, a ready re-send that did not go out) logs on the run (`remix_tap_posted_nothing`) and posts ONE plain
  line with the next button. A re-send through `remixApplied` must name its own post key (`resend`), or deliver
  refuses it for having no message key.
- **The last storyboard approval starts the videos (P0).** Its message shows the video cost and [Stop]; no separate
  video-go ask follows. The web review page is the path the ready line's link offers. Until the code follows P0, the chat
  ask `sb_approved_go` ([Yes, go ahead][Not yet], once per storyboard set) is what runs.
- **A stale or already-used button re-posts the live ask.** Under "That button is old" / "already used", post the
  remix's newest OPEN ask again with fresh tokens; nothing open: the line carries [Pick a ready ad]. "Open" = the
  remix's newest post with stored buttons (`remix_deliveries.payload_ref.repost`) with no tap on this remix after it
  (`remix_events`). Button tokens are NOT an answered signal: most taps never consume theirs.
- **"Newest" resume means an ask newer than the one pressed, never an older open ask.** Every posted ask stores its question text. [Keep it] after a draft resolves through `keep_draft_line`.
- **No part ask while the auto-join runs.** A QA LOOK verdict on a part is info (logged on the run); when every part is
  made and the join starts by itself, post no [Approve / Make it again] ask and no QA words ("source cuts").
- **Several failed storyboards** redo on one ask (`make:redraw` + every failed scene). A failed video redoes one at a
  time (`make:remake` + that part); more than one failed video keeps a typed note.
- **A typed yes is stale only when the run has moved on, never by its age.** The run moved on when a newer ask carries a yes (open or closed) or the run has ended. A generic yes is gated by that check; a tap or an exact title presses at any age. Only a fresh start starts a new run. A wall-clock cut-off drops real yeses on runs that have not moved.
- **A stale or already-used list tap is reopened while the run is still at that step.** A tap is stale only when the run has moved past that ask's step or the ask was answered. A closed, unanswered ask of the current step reopens and the tap applies. Every list carries its own way out ([Just this one] / [Skip]) and is offered once per run.
- **A press on a run's ask from a WhatsApp turn goes to the ask's own chat,** the chat the run lives in, never the turn's chat.
- **At the final stage only the cut approval and the export charge the export.** Other gos at that stage are free.
- **A change ask's forward option is paid (keep the plan) only at the brief.** Every later full-run phase offers a free [Looks good] instead. A go that cannot act gives the agent a fact and posts one line, never silence.
- **A merchant's time maps to scenes on the cut timeline.** "From 13 s onwards" is `from`/`to` relative to the first scene, never summed render seconds. A time answer keeps the waiting note; never ask "which scene?" for a time. Labels use merchant numbering; every scene in a multi-scene change carries the note.

## Problem solver: fix → ask → stop well (SKILL.md P6)

When the agent finds a problem it continues, asks, and deals with it instead of erroring out. This is a core principle: the agent is a problem solver.

**Every check fixes or asks. No check ever stops a remix as its first answer.** This holds for every gate in the
pipeline (swap fit, product fit, drift, source length, QA, credits, needs) and for the agent's own turns:

1. **Fix it yourself, once.** Feed what the check found back as a correction and re-run that step ("keep the same
   people as the ad, add nobody"; "show it at 90 ml next to the hand"). Then run the check again.
2. **Still failing → ask ONE specific question with buttons** naming the problem and the choices
   ("The new plan adds a person. [Keep original people] [Allow new person]"). The answer carries the run on from
   the same step. The merchant never retypes what they already gave.
3. **Stop only when nothing is left to try**, and even then say why in one plain line with the next button.
   "I couldn't…" / "I'm looking into it" with no reason and no button is a bug.
4. **Log every fix and every ask on the run** (which check, what it found, what was tried), so a stall is never
   a mystery.
5. **Effort has an end.** Per check: one self-fix, then one
   ask, and keep going while each attempt changes something. Stop on JUDGMENT, not a count: the same refusal again with nothing
   changed, a block the remix cannot fix (Higgsfield down, the nsfw filter refusing the theme, an unreadable source), or
   a requirement only someone else can meet (no fitting product, no credits and no payment). The code records these
   signals on the run; the agent judges from them. On stop: tell the merchant ONE line with the way forward
   ("This video isn't working out. The team is looking at it. Meanwhile:" [Pick a ready ad] [Try another video]),
   and alert the team once (the run lands in the back-office Remix monitor "needs help" queue + one team post with the
   remix, the signal, and what was tried). Giving up at the first refusal is as wrong as looping. Never loop, never re-ask the same question, never spend more after the stop.

**A video answers to every name the merchant has read for it** (page title, card, label, the ad it follows). Code that decides whether
their words name a video reads all of them from one list; a name two videos share asks them. The question "which video do you mean" is
always shown, also while another remix waits for an answer.

A new check, gate or refusal is not done until it has its fix step and its question. Reviewers block a gate that
only stops.

**Every choice or stop has a forward option** (agent standard R6): the merchant can always move the
work on without fixing anything themselves: [Continue] / [Keep it] / [Use your best pick], with the change option
BESIDE it, never instead. A message whose only button is [Change more], [Try again] or "tell me what to change" is a
bug. When the run truly cannot continue, the forward option is another way: [Pick a ready ad], [Try another video], a
simpler version, or "the team is on it". Passes: [Keep original people] [Allow new person]; [Keep it] [Remake it].

**Where it lives in Cadra.** Three parts, per
the Cadra standard (root prompt = routing, voice, hard rules only; feature behaviour in the role's skill + reference
files):

| Part | Holds |
|---|---|
| **Intent** (the remix role / skill template, first line) | The mission: this merchant gets a finished video they approve. Every turn is judged by whether it moves the run toward that. |
| **Troubleshooting reference** (a reference file of the remix skill, read on demand) | One row per refusal code: what it means, the fix the agent tries, the question + buttons if the fix fails, which tool applies the answer. |
| **Accommodating tools** | A refusal is never a bare error: it returns `{code, reason (plain), fix, ask: {question, buttons}}`. Anything a check can ask to change has a tool that changes it (cast, people kept, product, size, trim, scene, route), so the answer to a question always has a way to land. |


## Forward option on every stop (R6) — how it is built

The rule is "Every choice or stop has a forward option" in § Problem solver above (SKILL.md P6). How yobo enforces it:

- **ONE table.** `extensions/remix/advance/forward-options.ts` `STOP_FORWARD` maps every stop kind to its forward
  button; every sender builds its buttons with `withForward(kind, changeButtons, titles)`. The contract test
  (`advance/__tests__/forward-options.test.ts`) runs over every kind (≥1 forward id, ≤3 buttons, ids tokenized +
  msg-api-valid) and scans the senders: a file that builds `CHANGE_MORE` / `TRY_AGAIN_BUTTONS` without `withForward`
  fails the build. A new stop = a new `STOP_FORWARD` row first.
- **Never put the forward button first** when other buttons exist: the ask row's `action` is derived from the FIRST
  button (`remixAskActionOf`), and handlers route on that action.
- **Forward ids:** `needs:readyad` [Pick a ready ad] (lists through the one recommender, any run state),
  `needs:another_video` [Try another video] (any ask), `go:continue` [Looks good] / [Continue] / [Keep it] (ask items
  `{resume: <askId> | 'newest'}` → that ask's buttons again as a NEW ask row, else ONE line), `go:keep_draft`.
- **Ad options = the ad's Instagram link, never a picture** (every path: picks, scratch, [Pick a ready ad]). One link-preview message per option (the instagram.com URL in a text message with preview on, since button, list and CTA messages never draw a preview; WhatsApp draws the post, a tap plays the original ad), then one picker message with the buttons. Never a still, thumbnail or picture card, never the video file, never the Ad Library URL. An option with no Instagram link: find its IG link first; none found → it is not offered on WhatsApp. A library slot with no IG link is refilled by the next IG template; answer only when there are zero IG options. A picture shows the merchant a blurry frame instead of the ad they are about to remake. The "Use ad N" number is the card's position in the picks list: every path that posts picks resolves a tap by it, so never reorder the list after numbering. A run from a ready ad never asks the merchant to approve the reading: its plan is fixed, so it goes straight to the first real question.
  `go:yes` never counts as forward on its own (it is [Try again] as often as [Yes, go ahead]).
- **The advance loop answers a forward press FIRST,** whatever the ask's action: an action-specific handler drops
  unknown buttons (a `front_retry` ask returned `front_idle` = silence).
- **A forward press is "done" only on a post msg-api took** (`sent` / `duplicate`); any other status posts the ONE
  line and closes the unposted row — never silence.
- Titles from copy rows in the chat's language (`ads_gen.copy.remix.<copyKey>.<lang>`), ≤20 chars, English fallback.

## Storyboard stop (one open stop per remix)

Both owners' storyboard stops reach the chat through yobo `deliver.ts` `storyboard_check_failed` (slides sends key +
English text only), so the rules live there, once:

- **One open stop per remix, claimed before the post** under a per-remix `pg_advisory_xact_lock` and ordered by the
  JOB's `created_at` (never by delivery order): a newer stop replaces the older ("Update: …", its ask closed); an older
  stop arriving after a newer one posts nothing; a redelivery repeats its text with no second alert.
- **Promise only what is true:** "The team has been told." only when the team alert really went out for this remix
  (once per remix); never "I'm looking into it and will message you here" (nobody owns it).
- **No internal words** (cast sheet, set picture, set check, beats) — replaced with the merchant's words, the article
  consumed with the term. The added prefix / told line come from copy rows in the chat's language.
- A provider render failure is not a merchant stop (it retries) — that is decided at the source (slides set gate),
  because yobo receives no typed reason.

## Web chat on a phone

- A remix started on WhatsApp moves to the Yobo web Main Chat after the link ("Set up your remix in Yobo chat.", [Continue in Yobo]). The merchant sees it inside WhatsApp's in-app browser: a top bar with Done, the domain and a menu, plus a bottom toolbar (about 114 pt + 80 pt). That page is the main remix chat surface. Design and audit it at 390 px inside that frame, not in the desktop app.
- WhatsApp gives the business no event when the merchant taps Done. The page sees only `visibilitychange` (hidden) and `pagehide`. Any "after Done" WhatsApp line goes through yobo `web-surface.ts` `webAway` with the nudge-once claim.
- A typed or tapped pick in web chat is the answer. The card shows the pick and the thread posts no echo bubble.
- A WhatsApp- or iMessage-bound run's web chat mirrors the chat thread, whose cards are words plus one web link with no buttons. Web pages draw the run's own choices (Fix it / Keep it, approve) from the run itself; never hide them on the assumption that a chat card carries them.

## No bare links to a merchant 

- A merchant never sees a raw URL: not in web chat, WhatsApp, or anywhere else. Links go behind a button or a short link text.
- Media is sent as media, never as a message holding a presigned URL.
- Fallback text for a channel without buttons uses words, not URLs.

Run links: the agent ends a reply that points at a run with the `link` its remix_get call returned (link, openRunLinks[].link). No context block or prompt carries a pasteable open_app marker. msg-api drops a remix-run link on any turn that called no remix_* tool, so a pasted marker shows in the stream and then disappears.

## Owner files and copy

| What | Where |
|---|---|
| Tap handling, go asks | yobo `src/server/services/video/remix/tap.ts` |
| Post taps + "Posted" notice | yobo `.../remix/post.ts`, routed in `src/app/api/v1/internal/owner-inbound/route.ts` before `decideRemixTap`; notice runs on the credit-sweep tick (worker-service) |
| Deliveries to chat | yobo `.../remix/deliver.ts`, `deliver-export.ts` |
| Needs list message | yobo `.../remix/needs-message.ts` (deliver.ts delegates); matcher + writer variables `needs.ts` |
| Chat photo → needs row / logo | yobo `.../remix/chat-photo.ts` + `chat-photo-deps.ts`, routed in `owner-inbound/route.ts` before taps; slides `remix-tools.ts` patch `needsPick` |
| Start a remix, profile-link refusal, start summary | yobo `src/server/tools/remix-tools.ts` (`remix_start`, `remixStartSummary`); `.../video/safe-fetch-video.ts` (`profileLinkOf`) |
| Source fetch, cut, too_long | yobo `.../video/deconstruct.ts` (worker); `.../remix/analyze.ts` (`trimmedOf`) |
| Screen remix needs start | slides `src/lib/video/remix-move-forward.ts` (`screenNeedsOwed`), `src/extensions/video-ads/remix-service.ts` (`startScreenNeeds`) |
| Chat language stamp | yobo `.../remix/chat.ts` (`stampRemixChat`, `remixChatLanguage`) |
| Chat copy | yobo `chat-copy.ts`; seeded rows `ads_gen.copy.remix.*` (en + id at least) |

New copy key = English fallback in code + a `remix_copy_row_missing` log + a seed migration row. Pricing: never add/change;
never say price, credits, "free" in agent text, relay payment tool results only.
Fast-ask copy rows sit under the fast prefix (`ads_gen.copy.remix.fast_<key>.<lang>`); part-copy rows have no such prefix. A sweep or migration that drops the prefix reports false gaps or writes dead rows. Every live line needs en, id and es rows, and the copy-row guard test fails when one is missing. New copy migrations insert only missing rows, and their rollback deletes only rows still equal to what they inserted.
Copy with `{placeholders}`: `ads/config.ts` `fillTemplate` THROWS on any var not passed, so a line reader that pre-fills
with `{}` silently falls back to English. Read the raw row (`getAdsText`) and fill your own vars.
Social post: reuses the existing yobo social publish path through Buffer / Hootsuite (`yobo:social` → dev.md "Other
callers of the publish path"); connect = the p130 connect-menu Buffer/Hootsuite rows (signed-in link); direct IG/FB
behind Meta review; no TikTok through Buffer/Hootsuite.

## Ack timing and ask closing

- msg-api waits about 5 s for yobo on a chat inbound. A yobo handler acks inside that window and does slow work (store, provider calls) in `after()`; otherwise msg-api also hands the turn to the agent and the chat gets two lines.
- A tapped ask closes on every posted outcome, including the photo-asked outcome. Otherwise the advance loop replays it each tick and later steps (fast sheet, go ask) never run.
- **A silent end (the agent posts no text) is only for a live job that will post by itself:** queued, rendering or finalising. With nothing running and no open ask, the agent gets the fact (the failed step and its cause, or that no button is open) and speaks. A live job whose finish never posts is a stage bug, not a reason for an age cutoff.

## Go record on a photo answer

- A photo that answers a paid-step ask records consent to the requested generation. Consent to generate does not approve its future result.
- Show the generated merchant-photo or product reference before its first downstream use. Bind approval to the exact shown artifact (its id and content hash), never to the go.
- Offer the original-photo path and the plan-change path next to it. A replacement artifact needs its own approval.

## Long render ETA

- A long render (a 15-second draft part can take about 17 minutes) says so in the making line: it carries an estimate in minutes (fast_video_eta). A silent wait is not allowed.

## Undeliverable recipients (131026)

- A send that gives up with 131026 (`Message undeliverable`) writes a fact on the run: `remix_recipient_unreachable {code, sends, connection}`, named in the team alert. No merchant message is sent, because the merchant cannot receive one.
- Retrying a 131026 never helps: the failure is on the recipient side. Do not retry it.

## Storyboard set on the ready line

- The storyboard set posts in one notify call: every picture, then the "Storyboards ready" line, then [Approve all] and [Change one]. Never split the set across calls; a split races on the outbound queue and loses order.

## Known gaps (not built)

- **Typed messages during a change request.** While `state.awaitingChange` is open, every typed message counts as the change, including "Stop this remix". `runChange` ignores the run's phase, so an ended run still takes messages. Approved fix, not built: classify typed messages first (stop, new ad, change) with Jev and act at 0.60 or above; stop takes the stop path; ended runs are ignored.
- **Video go reserves funds for the whole video.** Today a go can start some parts and then refuse the rest (`credits_short`). Proposed, not built: reserve for the whole video, and a `credits_short` refusal offers the payment path, not [Try again].

## Paid steps need her own tap

A paid step (live price above 0, or a price that cannot be read) starts only on the merchant's own tap of that run's button. Her typed yes never spends: the press answers `needs_her_tap` and yobo re-posts the priced card for her tap; tell her the card is there. This check runs in the owner-inbound typed path before the decoupled hand-off to the owner, so prove it with the owner making no tool call. A free step (price 0) still goes ahead on her typed yes. When her tap could fit more than one run, the press returns a needs-choice fact and the owner asks which ad.

## Re-sending a stored ask

Before any path re-sends a stored ask card, check two things. (1) Did she tap it? A tapped ask is closed: never re-post it, never force it. (2) Is it already in her chat? A web-only row with a stored web copy counts as delivered. If it is already there, return a fact with a force option for her explicit "send it again". Ignore force on a turn with no message from her. Why: a repost without these checks produced duplicate cards, including one after her tap.

## Web-only rows are the design

- With `phone_chat_on_chat` on (prod default), remix cards (needs, sheets, storyboards, priced go) post to the web stage page; WhatsApp gets one line plus `[Continue in Yobo]`. A WhatsApp delivery row `SKIPPED web_only` is expected.
- Prove a remix step on the path merchants use: the WhatsApp line, then the merchant's tap on the web stage page.

## Feed pictures and tool errors

- Feed pictures are made on the web: send the merchant the Make ads link and say that making them inside WhatsApp is not supported yet.
- A server error from a tool is never told to the merchant as "the service is unavailable". Say the step failed, and flag the run to the owner with the error type.
  - The agent never says a capability is unavailable, or promises the team will make it by hand, without a tool result that says so. After a prompt fix, test in a fresh conversation: old replies in the chat history repeat the error.
- Words that change a video and fit several remixes: the one with a finished video is meant when there is exactly one; several finished ones or none get one question with a button each. The remix she stands on stays the one meant when her words fit it. Why: "my video" is the thing she can watch, and a change stored on an unfinished remix looks done to her while her video stays as it was.
