# Review (the gate before the merchant sees any storyboard)

Back to [SKILL.md](../SKILL.md). Rule: **any block is redone before it is shown; good enough passes** (see below). Then the human approves each storyboard.
The quality checks are the gate: code checks plus AI review run on every set BEFORE the merchant sees
it; a failed check is fixed and re-run, and the merchant never sees a failed set.
The AI review and code checks run on every set; "Fix it" for the merchant is a button, never an automatic retry loop.

## No refusals in review (HARD, see remix-agent § Principles)

A review or check reports a fact, a value and a suggestion. It never returns `refused`, never blocks a storyboard and never cancels a run. The owner decides the redraw and the delivery. A failing check names the issue; it does not stop the run.
- A verdict that keeps no scene routes to a full remake of every scene, never to a refusal. Check every branch that can end a run before a merchant choice for the same rule.
- A universal ready ad is ordered last for a business in another category, never dropped.
- When a storyboard role acts on a tool's refusal, the cause is the tool's answer. Read the tool answer before changing a model or role text.

## How: one review sheet

Put the storyboard NEXT TO the named cast pictures (and the set picture) on ONE image, each labelled with the person's
name. Send that image to the vision call with the shot's brief slice, the identity cards and the seat map. A review
that sees the storyboard alone against brief text passed pictures with the wrong hair, skin and seats.

## Good enough passes: the source ad is a benchmark, not a blueprint

Remix = take something that exists and make something NEW; it does not mean replicate scene by scene. The original ad is a benchmark for quality, not the exact blueprint, so thresholds are lower. (agent-architect gate-20261105-12.)

- **Every check that compares with the source ad judges the ad's job, not a match.** Drift, storyboard review, the QA
  reviewer and set/scene checks ask: does the hook still hook, is the product the hero, does the call to action land,
  are pacing, energy and quality at least as good as the original.
- **Not failures:** different people, a different set, a different scene count or order, merged or dropped scenes,
  wardrobe and prop details. Record them as info on the run; never stop on them.
- **Still block (harms the merchant):** the wrong product or a mismatched product, another brand's logo or text,
  off-brand or unsafe content, broken quality (garbled faces or text, a person who changes look inside OUR ad).
  "Block" means: not shown to the merchant, fixed once automatically (regenerate that part with the cast reference),
  then ask with buttons [Use it anyway] / [Try again]. Never a dead stop (R6, `whatsapp-journey.md` § Problem solver).
- A product swap and a template still keep the ad's own clips by design (merchant's choice); the principle governs
  what the checks treat as a failure, not which parts are kept.
- Changing a check's threshold is a behaviour change. If a counted cap changes, it still needs its `LIMITS.md` row.

These remix videos are not blueprints: judge the end goal, a good-quality video for a user who has no idea how to make one and is not nitpicky, and pass work that is done well enough. (A reviewer
failed every storyboard because the new cast differed from the source person, and failed one because the source shot
showed a hand and ours showed the hand plus part of the body.)

**The reviewer judges against the brief, never against the source frame.** Its input is built by code from the run
record (approved cast + cast sheet, the scene's beats and lines in the brief, the scene's job), not prose asking it to
remember the brief. The source reading is context only. Every finding has one verdict:

| Verdict | Only for | Effect |
|---|---|---|
| **block** | wrong product (or its shape/real size clearly wrong, or its own logo clearly unreadable or another brand's mark; small drawing differences in a script logo pass) · another brand's logo, mascot or sign · garbled or invented text, captions or logos · an extra person the brief does not have · broken anatomy (extra limbs, melted faces, a giant or tiny person) · unsafe or off-brand · a screen that is not a flat green phone screen when the scene shows one | the set is held: fixed once automatically, still blocked → shown with the shot, the reason and a way forward |
| **look** | a scene clearly shows a DIFFERENT person from the approved cast (not hair, light or angle) | waivable: fixed once, then [Keep it] |
| **pass** (info at most) | the cast differs from the source ad (that is the remix) · framing, zoom or crop differ from the source or line drawing · pose, beat or moment differ from the one source frame · seats, room details or colours differ slightly from the brief | never shown to the merchant as a problem |

A per-shot block gates the set in code; the set check alone never decides. A check that could not run is a fail, not a
pass.

Redraw keys and budget. One remake counter per scene, read by every step that redraws it: the storyboard key
(`storyboard:<scene>`) and the setup and edge keys (`setup:<scene>`, `<scene>@start|end`). A picture is never spent
under one key and counted under another. Live budget per scene is 2 paid redraws: 1 storyboard auto-redraw (`STORYBOARD_AUTO_REDRAWS`, value 1, `_context/LIMITS.md`
row) plus 1 set-check remake (`SET_CHECK_REMAKES`). Source: `SCENE_REDRAW_BUDGET = STORYBOARD_AUTO_REDRAWS + SET_CHECK_REMAKES`
at `src/extensions/remix/advance/steps/storyboard-review.ts:96` (yobo repo, origin/develop; the test asserts 2 at
`storyboard-review.test.ts:202`). A merchant [Try again] is always one more redraw and is never blocked. A set-check start key names what it checks (the batch's picture signature), never only a count: a count can fall back when a scene leaves the set, repeat an old key, dedupe onto that round's landed jobs and leave the run in review. A failed edge picture is its scene's missing picture: the line and [Drop scene n] name that scene.

## Fit: only templates the product fits

**Only suggest a template the product fits**. Before suggesting or running a template for a
product, check the product belongs in that ad's scenes and actions (category, setting, how the product is used in
the shot list). A snack tin in a fashion-bag laundry ad came out as nonsense even with size and crop right.
No fit → say so in one line and offer the forward option (a fitting ready ad, the storyboard pipeline); never run it anyway.

## Per-storyboard AI checklist (what to look at, verdicts as above)

- [ ] Right person per name vs the approved cast picture (look), nobody duplicated, no extra person (block)
- [ ] Product is the product, shape and real size right (block when clearly wrong); its own logo clearly unreadable or another brand's mark = block; small drawing differences in a script logo pass
- [ ] No drawn text, captions, logos; no old-brand logos, mascots or signs (block)
- [ ] Anatomy and scale believable (block when broken)
- [ ] Each prop is on the same hand, arm or side on every card of that person (block): the video draws both
- [ ] No motion lines, blur rings or drawn trails (block): they come out as solid shapes; the prompt says the motion in words
- [ ] Screens are a phone held by a character with a flat green screen (block)
- [ ] Feeling, room, background people, framing as the brief says (pass/info: good enough wins)

## Set check (whole set, vision)

One cast across all scenes: a person clearly becomes someone else (look), an extra person appears (block), the same
panel repeated (block). Small set or colour drift between scenes = info. (A pass once let 16 repeated panels and an
invented person through: check for repeats explicitly.)

## Code checks (deterministic)

| Check | Fails when |
|---|---|
| one scene per clip (a clip = one continuous shot between hard cuts; a template run splits at the ready ad's own cuts) | a clip has no storyboard sheet of its own, or one sheet stands for several clips |
| beats map to audio | a beat sits outside its scene; scene windows leave gaps/overlaps; total != audio length |
| sound hits vs action (each remade shot under the ad's own audio) | an ad sound hit sits more than 2 frames from its action in the part (`join-and-sound.md` § Sound and cuts) |
| every scene has its picture/clip | missing or failed storyboard |
| dialogue across scenes (one LLM pass over ALL lines in order) | contradiction, repeat, speaker change without reason, line longer than its window |
| matches the brief (vision per scene) | the brief slice is not shown |

Built in code: `scenes_match_shots`, `beats_map_audio`, `scene_has_picture` (slides `storyboard-check.ts`).
Cadra functions: `remix_storyboard_review` (v7), `remix_set_check` (v2).

Code counters on a picture (panel count, ink stats) only measure and log. They never refuse, redraw or reach the merchant, because a green screen or a reflection reads as extra panels. The vision board check owns panel and content truth.

## Known gaps (verified against slides origin/develop, 2026-11-03)

1. Per-shot review sends the whole remix brief section (`remixBriefSection`), not the shot's slice.
2. Review sends cast NAMES, not cast pictures beside the storyboard (the rule above says one sheet with cast pictures).
3. Code comment in `remix-service.ts` (~line 765) says "The check advises; the merchant decides", but the rule is
   any fail is redone before shown. Code and rule disagree; the rule wins.
4. No dialogue-across-scenes check found in code.

Close these before claiming the gate works. After the gate, test the hypothesis on the eval set: storyboard-check pass vs final video quality.

## After video: QC of every part

Second by second, never one frame per scene: 1 fps strip, source over result; against the brief row by row; cut count and times re-measured on the export (more than 1 frame off = fail); sound present; no burned text/labels; no slop (orientation, counts, hands, floating, screen direction). 1-2 bad shots: splice with the fix clip's OWN audio; most bad: remake the part.

## The QA reviewer (one AI reviewer next to the original ad)

One Cadra AI function (`remix_qa_review`) checks the storyboards, each made part and the final joined video **next to
the original ad's own frames**, so a fault the original also shows passes. The reviewer is the AI function named by yobo config
`ads_gen.remix_qa_function_key` (a function key value, not a way to disable QA; never blank it to skip QA). Order of fixes: free first (re-trim at the join,
redraw a storyboard), then ONE paid re-render of a part per approved go (our cost; the cap has a `LIMITS.md` row),
then hold the video and ask the merchant ONE question with [Remake it] / [Keep it]. A fixed video reaches the chat with
exactly one plain fix line, never a list of checks.

Rules that cost a prod incident to learn:

- **The QA record lives under `result.qaReview`, never `result.review`.** slides reads every remix job result with
  `review: string[]` and drops a result that does not parse; an object there means the part or joined video never
  reaches the remix. `review` stays the plain check lines.
- **A fix job yobo starts on its own must name what it replaces** (`result.qaReview.fixOf` = the replaced job). slides
  never recorded it as started, so without that it is stored stale, slides reports `applied:false`, and the chat gets
  nothing. slides adopts a done part that names the part's current job (same run inputHash); yobo also delivers a done
  QA fix job when slides says `applied:false` (ask → the one question; pass → ready + the one fix line; the replaced
  video is never sent).
- **Unit-green is not done: prove a fix on one real run.** Two chat fixes passed every test and did nothing live (a
  wrong field read on an invented fixture shape). One real run on the dev test chat, free (stop before any paid go),
  per fix, before the prod request.
- **A replay proof must include the consumer's read.** Replaying a gate inside the worker proves the reviewer; it does
  not prove slides parses and applies the result. Before calling a QA change proven, run the produced result through
  slides' own `RemixJobResultSchema` and `applyRemixJob`, or watch one real run reach the chat.
- **When the chat goes quiet, roll back the release, never a switch.** The captain's undo (the previous deploy) restores the old checks; fix, prove on one real run, ship through the train. Why: a switch left off makes dev and prod drift.

## Sheets are never picked by the merchant

- Once the product is chosen, Yobo makes the product sheet and one character sheet per person. The chat shows ONE confirm card, "Is it right?", with [Yes] and [Fix one…].
- Post one sheet pick at a time. Never two sheet picks at once.

## Storyboard review: fix first, then the merchant decides

For a storyboard, always try to fix first autonomously before delivering it.

- A keyframe-sheet board goes to the review with SHEET FACT: panel count, times, one continuous shot. The review never asks to remove the grid or merge panels. Edge pictures (start / end) are separate boards and get no sheet fact.

- A failed storyboard check is fixed silently before anything is shown: the set is redone automatically, once. Only sets that pass are shown.
- A failure we could not fix is shown with its own forward option. A fixed failure never shows a chat line, an ask or "problem" text on the page.
- The review page is one vertical scroll on a phone: per scene their frame and the new picture side by side, per scene [Approve], [Redo] (with what is wrong) or [Don't approve]; one [Approve all].
- Harm guarded: a merchant shown a set we could have fixed, and a board that failed a check and was delivered anyway.

## Final review and editor on every join

- The final join review runs on every run, including template and fast joins. Those joins have no blueprint, so a check keyed on a blueprint skips them and a wrong product can ship.
- A review failure holds the run. An error in the review retries once, then delivers and raises a team alert; the merchant is never left stuck.
- The editor only trims, holds and snaps to beats. The remix keeps the ad's structure.

## A check that cannot start

- A storyboard check that cannot start is not a pass and does not message the merchant. Re-run it once silently; if it still cannot start, record it as not run (no pass, no failures) and raise a team alert.
- The video gate needs only the merchant's approval, or the recorded just-swap choice.

## Own marks are not merchant faults

Before a review check becomes binding (a fail that holds a merchant step or offers a paid fix), audit what our own pipeline puts in the frames: the unpaid draft watermark, burned-in overlays, letterboxing. Give those to the reviewer as facts, and drop in code, with a log line, any finding that is only our own mark. Why: a fail caused only by our own draft watermark asked a merchant to pay to remake it.
