---
name: remix
description: "Use when working on Ad Studio Remix (spec p131): remaking an existing video ad (Ad Library ad, YouTube/IG/TikTok link or upload) for a merchant's own business, in slides, yobo, msg-api or the Cadra agent and functions, on the web or on WhatsApp. Covers the fixed pipeline, the brief, storyboards, the AI review gate, human approval, video parts, join with the ad's own music, export and post. Also use when the user mentions \"remix\", \"remix video\", \"storyboard\", \"storyboard review\", \"line drawing\", \"brief\", \"Use these\", \"go:yes\", \"needs:use\", \"join\", \"remix stuck\", \"remix journey\", or \"remix_make\". Invoked with or without an ad link: first-time setup if needed (Remix KB MCP), then open the team Remix Lab in the browser with the ad loaded, then follow the pipeline below."
---

# Remix (p131)

Remix = take an existing video ad (or a script) and make something NEW for THIS merchant. It is the main entry of Ad
Studio video; general Ad Studio video, Higgsfield routes and the editor stay in `yobo:ad-studio-video`.

**How this file is written (p152 §2a).** Principles first (why, what good looks like, the harm). State a principle
once; no case rule overrides one; every never/always names its harm. Facts and case rules live in `references/` (one
stage or ad type per file); never a brand, customer or run name here. On a miss, ask "which principle should have
covered it?" before adding a rule.

**Existing-work sweep first, before any build or answer:** run `/agent-ops:recall` on the remix roles and the area, then write `extends: <paths>` in the first report line. MUST READ: Credits: no golden page yet (`_context/yobo/_wiki/credits/how-credits-work.md` is owed by the yobo wiki owner); until it exists read `_context/yobo/_wiki/feature-credits.md` (old p10 costs) and the yobo code (`src/server/services/credits/`, `src/server/credit-api/`, `src/extensions/video-production/money/video-accounts.ts`) before any change that generates, holds, charges, releases or mentions credits. `references/code-map.md` § Roles; `_context/cadra/_specs/p152-agent-architecture/remix-editor-role-design.md` and `remix-role-split-plan.md`; Cadra KB `_memory/feedback_typing_dots_mandatory.md`. Build only what the sweep shows missing. Start apps only with the package.json scripts (`pnpm dev`), never a rebuild.

**Every invocation, first:** connect the `remix-context` MCP (the users' only source: `search` → `read_document`, cite
the URI; not connected → `references/setup.md`; never guess a rule from memory, it drifts from the team's record), then
open and drive the lab per `references/lab.md`. Users install nothing.

## Principles

**HARD: no refusals.** No tool, skill, role, check or step rejects, blocks or limits on behalf of the owner; code reports facts and the single owner decides. Full rule: [`../remix-agent/SKILL.md`](../remix-agent/SKILL.md) § Principles (first).

**Owner speaks.** Remix code never writes a merchant-facing sentence. It hands the owner facts, a neutral task line and the next step with its options; the owner writes the words in the merchant's language. Cards (pictures and buttons) stay yobo's. Contract: [`references/engineering.md`](references/engineering.md) § Owner wakes.

**Chat is a doorway to the web:** on WhatsApp and iMessage her ask starts the job and chat gets only a button or link to the job's page; every choice and suggestion happens in the mobile web ([`../remix-agent/SKILL.md`](../remix-agent/SKILL.md) § Principles). **Remix names video only.** Image ad work (static ads, image sets) gets its own name in specs, UI and agent wording.

P1–P6 live once in [`../remix-agent/SKILL.md`](../remix-agent/SKILL.md) (the Cadra agent body); read them first.

## The fixed pipeline (no step optional, none skippable)

1. **Read the ad**: cuts, shots, still/moving, music bpm from pixels and audio (code, never the LLM: an LLM guesses cut times and the beats drift), then one
   reading (`video_blueprint`) fed the measured cut list. The reading states each segment's PURPOSE (what it shows the viewer, which product it features). A change of purpose, usually the featured product switching, is a scene edge even inside one continuous take: the reading names the purpose, and code places the edge in time from a measured colour, region or audio change next to it, never an LLM time. Motion alone never splits. A script start skips this.
2. **Brief** → `../remix-agent/references/brief.md`. Rewritten when the merchant's answers come in.
3. **Needs / questions**: ask everything missing ONCE, filled first from what the business already has.
4. **Line drawings**: an internal framing input, position and framing only, per shot, from its own source frame. The merchant never sees one (not in chat, review, album, cards or video). Never sent to a video model alone (it copies the sketch look into the video).
5. **Storyboard images** → `../remix-agent/references/storyboard.md`: line drawing redrawn with new cast, set, product. A bad storyboard means a bad video: every storyboard is right before any video part starts (`remix-agent` § Principles P1).
6. **AI review + code checks** → `../remix-agent/references/review.md`.
7. **Human approval** of each storyboard. Only the merchant approves; the agent never does.
8. **Video parts** (draft 480p first, final on request). Type decides how: `../remix-agent/references/types/`.
9. **Join** → `../remix-agent/references/join-and-sound.md`: the ad's own music laid ONCE, cuts on its beats.
10. **Final → approve / export → post**.
Exception: "Just swap the product" (merchant's choice only) skips 2–7 → `../remix-agent/references/fast-swap.md`.

## Pick the type

Decide from the reading, before the brief: people who SPEAK -> people-dialogue; a source with no speech uses product-hero keyframe sheets, even when people appear; the merchant's pick wins.

| Source ad is | Load |
|---|---|
| people on screen, speech or dialogue | `../remix-agent/references/types/people-dialogue.md` |
| one continuous shot past several people, or a clip that goes on from an earlier one | `../remix-agent/references/types/one-take-people.md` (with people-dialogue) |
| a product moving through shots, no people speaking | `../remix-agent/references/types/product-hero.md` |
| fast cuts of stills held on beats | `../remix-agent/references/types/montage.md` |
| video and stills mixed (keep/mine clips) | `../remix-agent/references/types/mixed.md` |
| a phone / app / website screen shown | `../remix-agent/references/types/screens.md` (also applies inside any other type) |
| the ad beside a static prompt panel (template post) | `../remix-agent/references/types/template-reel.md` (also applies inside any other type) |
| a flat collage (static background, photo cut-out product, drawn hands or stickers) | `../remix-agent/references/types/collage.md` (made in code) |
| ingredients turning into the product (making-of) | `../remix-agent/references/types/product-hero.md` "A making-of ad needs a real recipe" (any type) |
| a no-footage motion ad (shapes, UI cards, text and logos morphing into each other) | see also `content-creation:motion-graphics` (built in code, no generation); this pipeline is unchanged |

## References (load at the step named; the first status line names the pages read)

| File | When |
|---|---|
| `references/lab.md` | every invocation: open the lab, drive it, who does what, lab defaults |
| `../remix-agent/references/fast-swap.md` | "Just swap the product", templates, reuse, source download, swap allowed or not |
| `../remix-agent/references/brief.md` | writing, rewriting or feeding the brief |
| `../remix-agent/references/storyboard.md` | before the first picture, in full, with the type file; and for any storyboard-stage change (with review.md and the lab manual) |
| `content-creation:higgsfield-video` | before the first video request: prompt layout, core rules |
| `../remix-agent/references/review.md` | AI review, fit, benchmark verdicts, set check, code checks, known gaps |
| `../remix-agent/references/join-and-sound.md` | before the join: parts, music, beats, export |
| `../remix-agent/references/whatsapp-journey.md` | tap ids, words, copy rows, buttons, problem solver, failure lines |
| `references/engineering.md` | builders: shipping and proof rules, who decides, budget, pricing |
| `references/code-map.md` | where each step runs in slides / yobo / msg-api / Cadra |
| `references/learnings.md` | after every finished or failed paid remix: the learnings note + Remix KB upload |
| `references/team-craft.md` | before writing stills or shot prompts and before paying for motion: craft rules the team's own builds proved |
| `references/setup.md` | first use on a machine: connect the Remix KB MCP (nothing else) |
| `../remix-agent/references/types/*.md` | the ad's own type, before the first picture |

Related: `remix:ready-ads` (team: make a ready ad, QC saved ones), `yobo:ad-studio-video`, `yobo:whatsapp`, `yobo:social`, `yobo:messaging`; KB search "p131", "remix lab", "higgsfield gotchas".

## Team and leads

- The prod watch is a standing role. The remix lead session and a prod-watch session both stay listed as leads, so cleanup never closes them; each hands over with a continuation when its context runs high.
- A prod-watch session tracks every prod remix run (real merchants first, test orgs logged too) in a dated notes file. Rules for the role: `references/prod-watch.md`. A run with no open ask and no moving job for ten minutes is stuck: the watch reports who, run, stage, cause and a suggested fix to the remix lead.
- The remix lead decides each fix. Once a fix is live, the watch rescues the stuck runs and proves the fix on a test org itself (prod-watch.md rule 7); waiting for a merchant tap is never the proof. The watch carries it out and handles the WhatsApp side for that remix, with a log row for every merchant message. Never from the watch: credits or refunds, deletes, deploys, or messages outside a remix session.
- A persistent watch arms a recurring in-session check on its first turn and re-arms its watcher when that expires; a watcher alone times out and the session goes cold. The chief's sweep acts when the watch's last report is older than thirty minutes.

## Lead: prod-watch alerts via a one-shot watcher

The lead watches the prod-watch alerts log with a background job that exits on the first new filtered alert, and is re-armed after the lead handles it, with its seen and offset files beside it. Never use a Monitor for it: every empty Monitor expiry wakes a full-context turn.

## Live proof on dev: a quiet chat only

- A dev proof rig never switches the org of a shared dev account. The current org is stored per user, so every session on that account moves. Use a business that account already acts for, or a dedicated rig account; if a switch is unavoidable, record the previous org and restore it before the rig ends.
- A proof of a finding or Fix it on a Theme Pack item runs on a final: drafts show no findings by rule (the draft is the draft). Read `check.verdictNotes` on the draft for the stored fact; the merchant-visible half needs one final.

  - A short-credit proof (paywall, top-up line) needs a test org whose balance is below the ad's cost. When no rig login sits on one, switch a rig login's current org through the app (org-switch mutation, then refresh the session) under a DEPLOY-LOCK row; restore the previous org and read the stored current org back before releasing the row.
- A proof that needs a fresh run starts from a ready ad the org never used: Use on an ad whose latest run is unfinished reopens that run; a finished latest run gets a new run. Confirm the page opened a new run id before counting it; when the test org has used every ready ad, ask for another org or a new ready ad.
- Before any proof on the shared local lane, read the lane's deploy-live line for the web and the worker and compare its sha with the change; a pushed commit is not on the lane until that line names it. A run started before that time is not evidence.
- When only one dev login is available, run every proof on it as ONE rig, steps in order. The login has one Main Chat and one current org, so parallel rigs post into each other's chat and one rig's org switch breaks the other's proof.
  - Main Chat keeps one thread per user and org with no new-chat control, so earlier proof turns stay in the agent's history. Run a proof whose bar depends on the merchant's own words in an org whose Main Chat has no related earlier turn, or name those earlier turns on the proof line.
- A run-page proof (Keep it, Fix it, any card button) runs as a member of the run's org (an org_members row). A non-member login is a viewer: the page drops every open ask, so a missing button there is access, not a finding. Read the login's membership before carding a missing button.
- A change-a-finished-remix proof (edit job, lab load) runs on a run made by a make job; a run with no make job takes the older path, and its pass says nothing for new runs. Name the run's make job (or none) on the proof line.
  - An edit-job proof taps Keep on the delivered card first and reads the job's accepted fact before typing the change. A version still in the merchant's review (card open, not kept) takes the change as a send-back of the make job: correct behaviour, and it proves nothing about edit jobs.
- Read each log line by the turn's executionId or conversation, never by time alone: shared dev and prod logs interleave other orgs' turns in the same second.
- An ad-path proof (remix_start, discover_ad_sources, the static offer) runs in an org past onboarding: an org still in onboarding answers with setup steps and never calls those tools. Check the org's onboarding state before the first proof turn.
- Before counting a dev proof turn, read the root's `agent_executions.agent_version_id`; it must equal the served release. Web Main Chat keeps one Cadra session per user and org pinned to the release it started on, so a turn on an older release is not evidence.
  - After each rig send, read for its root agent_executions row within 3 minutes. No row means the turn was lost (often a dev deploy window): stop, report it, and resend in a fresh conversation once runs are created again. Never count or wait on a turn with no row.
  - A rig turn acts on the run the chat is pinned to, which can differ from the remix in the page URL. Count a root only when its remix tool calls' `inputs.remixId` equals the target; send from the target remix's own pane in a fresh conversation.
  - A change with no merchant-visible behaviour (a move, a refactor) needs no rig of its own: ask the session holding the dev login for the first remix_* exec id after your LIVE time (tool, returned or error) and use it as the proof.

Run a live proof only in a chat nobody else is using. Check the chat is quiet first, and never tap a confirm card in a shared chat. If a tap may have started another run, report it to the lead at once.

- A paid prod proof brief opens with the standing paid-test OK (golden wiki `ad-studio-video/product-rules.md` row R16: paid test generations on our own test businesses, drafts, finals and image edits, are pre-authorized, prod included): a chief or lead clearance alone reads to a tester as no consent. Remix and Theme Pack cards carry no price by rule (`remix-agent` § No price in chat or on cards): a card with no cost is correct, a card with a price is the finding.
  - No per-run owner yes for any paid test generation on our own test businesses; real merchants' money and customer messages keep their own rules.
  - The read-the-cost-before-tapping rule applies only to a tap cleared up to a credit cap.
- A "card never reached the chat" finding is re-read at least 10 minutes after the ask (delivery row and chat) before it is carded; a late card is a latency finding, not a missing one.

- A rig that sends a turn and then taps the new card takes its set of existing buttons only after the thread stops loading, and picks the new card by an ancestor holding that card's own text, never by "not seen before" alone: history rows that render late look new. Read the card text before any paid tap.
- An edit-job proof answers the job through the merchant surface (the job card's button or her typed reply in the remix chat). A board-side answer as the jobs account is a different path and does not prove the yobo answer flow.
- Right after writing your lock row for a shared dev login, re-read STATE.md: another unreleased row for the same login means a race; release yours as void and wait. Turns from two rigs in one window are void for both.
- A rig prompt template never states tap or paid permissions itself; it says "taps and paid steps only as the brief allows (default none)". A template line overrides the brief and the rig proves nothing.
- Before a tap rig, read the run's stored chat (state.conversationUuid) and its msg-api status. A closed stored chat means the run pane shows dead cards; Main Chat shows buttons only on the newest remix card, so the target card must be the newest at tap time. No tappable card → no tap, report the surface fact.
- A dev Back Office config write without a browser pane: Playwright channel 'chrome', credentials from secret-run env (never argv), the two-step sign-in (email, Continue, password, Sign in), the row's own Save, then a read-back after reload. The shared dev rig login needs its lock row first and never switches org.

- A rig that copies an earlier rig's script takes its file prefix for screenshots and query files from the new rig id (argument or env), never the prefix left in the copy. Proof files are evidence, and a reused name silently overwrites the earlier rig's proof.
- A web journey rig uses its own test merchant with no WhatsApp or iMessage chat bound: a web action on an org bound to someone's real chat posts its cards into that chat.
- Before calling a remix step a dead end, read its run steps and asks (`remix_run_steps`, `remix_asks`) for the run: a needs job still running or an ask opened after your last screen means the step was loading. Report the job and ask times on the proof line.
- Proof rigs that write data, type words to the owner, or check narration follow `references/tester-rigs.md` (undo before the verdict, one paid ask vs several, narration row first).

## Fast Swap proof source

For a Fast Swap proof, use a real dev ready-ad clip with a visible product, scaled to the target size. A synthetic test pattern may get no Just swap offer, so the proof cannot start.
