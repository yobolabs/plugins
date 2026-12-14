# Ready-ad QC checklist

Back to [SKILL.md](../SKILL.md). **Never approve a template by hand** (back-office QC tab or any status write): approval follows the completed breakdown; you check and hold. One ready ad passes only when **every** check passes. **Q3 comes first**: a ready ad that is not complete fails, whatever else passes. The checks come from the team's
rules (Remix KB "product-rules" R22–R28) and the readiness check the developers run. Write each finding in plain
words; the check number goes in the Hold reason.

## Where each fact is (back office → Templates)

| Fact | Where | Note |
|---|---|---|
| Status, category | page header ("Approved · Food & drink · …"); list status words: Approved · Not reviewed · Waiting for review · On hold | "Not reviewed" = never looked at; "Waiting for review" = saved as template |
| Rights | list row chip "Rights not set" (List view); no chip = no rights warning | not shown on the ready ad's page. Match a row to its page by the row's link (it ends in the ready ad's id), never by name: names repeat |
| Original video | first video on the page; the panel may say "Not made yet" when only the source file exists: use the Source line for length | |
| Source, length | page header ("Instagram reel · 8.4 s" or "Upload · 8.7 s") + Configuration → Source | an "Upload" can still have its Instagram link: an uploaded copy of an Instagram ad is fine |
| Instagram link | "open the ad" under Original | missing = no link. A `/reels/<code>/` link opens a feed: the **first** video in it is the post |
| Kept vs remade | Assets | Assets may list "Kept as is" parts. Time not in any Assets line is also the ad's own kept footage. The header shows one chip per shot: never count chips to judge parts |
| Parts | Assets: `Part N · start–end s · Remade · 1 picture / Remade · video · N s of new video` | |
| Cuts | Configuration → Cuts | |
| Video model | Configuration → Make | absent when Settings says "Not captured yet" (saved before settings were recorded) |
| Product prompt | "Product-scene prompt" block | **collapsed**: read it with `textContent` or open the block first; `innerText` shows only the heading |

Read numbers from page text, not screenshots. One read per ready ad: the back office's staff tRPC `remixMonitor.templates.detail` (read-only) returns what Q2–Q7, Q9, Q12 and Q13 need: plan parts (bill = seconds of new video; use it for Q5 and Q12), cuts, stored parts including keep parts (Q6 compares all plan parts), readiness, card copy (no "template" or "preset"), the playable copy for WhatsApp and web, and crop (clean key, burned-text flag). The page tabs hide most of it, and scraping the page is slow and partial. The "Needs storyboards … No check ran" banner is not part of QC: ignore it.

### Frames (Q8, Q11)

The page video has no CORS header, so drawing it on a canvas throws a security error. Instead, in the page:
`fetch(video.currentSrc)` → `blob()` → `URL.createObjectURL` → a new `<video muted>` with that src → seek to each time →
`drawImage` at the video's own `videoWidth × videoHeight` (not the small on-page size) → `toDataURL('image/jpeg')` →
save → look at it. The Original is the first video on the page. A small original (under 400 px wide) cannot show small print: add ⚠ "small source" to Q8. The fetch fails too → write "could not read frames" and treat the check as not done, never as Pass.

## The checks

| # | Check | Pass when | How to check | On fail |
|---|---|---|---|---|
| Q0 | **Scene edges** | three steps in order: (1) the ad: every scene edge listed by eye from frames, hard cuts and each change of purpose or featured product inside a continuous take, with times; (2) the breakdown identifies every edge from step 1 (a hard cut, or a purpose change placed on a measured peak) within 0.75 s; (3) the template's scenes and clips split on exactly those edges, one purpose per clip. Measured cuts are hard cuts and the in-clip beats (soft cuts) of a continuous shot, from code (the reading's cut list and a pixel scene-detect on the stored copy), never from the LLM reading. A change over time inside one shot (colour change, morph, an object moving between items) is its own keyframe moment, not a merged scene | frames of the Original + Configuration → Cuts, against the template's scenes and clips. Run it on every new make and on every approved ad after any change to the reading code | a missed ad edge, a clip spanning two purposes, or an extra split (no ad edge within 0.75 s) that is a part edge, is listed in Configuration → Cuts, or leaves a part over the picture cap → Hold "Q0 scenes do not match the ad: N in the ad, M in the template" (record both counts, keep the undo id). It goes back for a re-read and is never approved as is. An extra split inside one part, not in Cuts and under the cap, is a warning ("Q0 extra split at N s inside part K, no cost, no cut"), never a Hold |
| Q1 | **Instagram link** | "open the ad" goes to an Instagram reel or post, and that post's video is the same ad as the Original: same opening shot **and** the same product in the product shots | open the link. `/reels/<code>/` → the first video in the feed is the post. Compare its first shot and a product shot near the end with the Original (Instagram shows no length: skip length). Only a login wall → "link ok, cut not compared" (pass). Cannot tell → ⚠ "needs a human look" | no link → Hold "Q1 no Instagram post". Same idea but another product or cut → Hold "Q1 Instagram post is a different cut" (approved → list for the remix lead). Fix = Make from the right post |
| Q2 | **Length** | the Source line says 30 s or less | Configuration → Source | Hold: "Q2 longer than 30 s" |
| Q3 | **Template is complete** | all five exist: a non-empty teardown brief; at least 1 need (`config.entities`); at least 1 prompt (`config.shotPrompts`); and every moment of every clip (`config.clips[].moments[]`) has both a storyboard frame (`frameKey`, the original ad's storyboard) and a line drawing (`lineDrawingKey`). The page also shows Settings (Sound, Make, Look), the merchant questions and the Assets parts. A merchant run follows this template and never re-plans | the **count query** below, for every ready ad, never the status. "Not captured yet" under Settings or the questions, or "No stored parts" → FAIL | Hold: "Q3 template not complete: <which of the five is missing>". Approved and incomplete → list for the remix lead to hold; never approve to "fix" it. Fix = run its breakdown (teardown) so all five are saved |
| Q4 | **Plan covers the ad** | every part edge sits on one of the **Cuts** (within 0.05 s), parts do not overlap, and the last part ends at or before the ad's length. Time before Part 1, between parts or after the last part is kept footage: fine when the header shows a "kept" chip | Assets vs Cuts vs Source length. A gap with no "kept" chip, or a hidden gap the page cannot show → readiness report | Hold: "Q4 part N cuts mid-shot at N s" or "Q4 parts overlap" |
| Q5 | **Video parts can be made** | every "Remade · video" part has 4–15 s of new video; its own length is 30 s or less | Assets lines | Hold: "Q5 part N too short / too long for the video model" |
| Q6 | **Stored clips match the plan** | readiness report has no `stored_parts_mismatch` | readiness report | Hold: "Q6 stored clips do not match the plan" |
| Q7 | **Product prompt** | the prompt contains `@Video1`; contains `@Image1 is <product>` (the literal `<product>` slot is correct: the merchant's product fills it); says the product photo is shown from several sides; has no word "template" or "preset" | Configuration → product prompt text | Missing `@Video1` or `@Image1 is <…>` → Hold "Q7 prompt does not name the ad clip / the product". Only the "several sides" line missing → note it, no hold (developers rewrite it) |
| Q8 | **Kept parts are clean** | no frame of the kept footage shows the old product, its logo, its packaging or its brand, including on posters, screens, clothes and flyers | frames (method above) at 2–3 points inside each kept stretch. No kept footage → N/A | Hold: "Q8 old product shows in kept footage at N s" |
| Q9 | **Fits its category** | the category in the page header is what the Original shows (food & drink shows food or drink, and so on), the category fits the product itself (a paint kit is Home, not Retail; when two fit, say both as ⚠), and the product name is a whole name, not cut with "…" | page header + Original | Hold: "Q9 wrong category" or "Q9 product name cut" |
| Q10 | **Rights** | no licensed characters, artwork or another brand's logo on every frame. The creator's own posters, text and burned-in captions are not a rights problem (Q8 covers old-product text). "Rights not set" is a **warning**, not a fail: say it, staff set rights | list row chip + frames | licensed art / brand on every frame → Not usable "Q10 licensed art or brand" |
| Q11 | **A real remix works** | one remix from this ready ad on dev (the merchant gallery) finishes: cuts on the ad's beat, the sample product shown at real size, no broken or frozen part | make one (small paid dev run; say its size first), frame strip of the result | Hold: "Q11 remix failed: <what you saw>" |
| Q12 | **Fits the draft video model** | every video part is 4–15 s of new video; Make shows Seedance 2.0 when Settings are recorded | Assets; Configuration → Make. No Make line → write "model not shown" (warning) | under 4 s or over 15 s → Hold "Q12 part N does not fit the draft model". A part showing more than 9 pictures → ⚠ "part N has more than 9 pictures: the draft will drop some" (warning only, never a Hold) |
| Q13 | **No bare links** | no raw URL (http, https, presigned or storage link) appears in the page copy, the chat text or the fallback line; each link sits behind a button or short link text, and media goes as media | page copy and the chat preview; remix journey text | Fix the copy: put the link behind a button or in words. Hold: "Q13 bare link on page or chat" |
| Q14 | **Clean model inputs (text)** | the part clips (the plan parts' stored clips, the video model's @Video1) and the teardown frames show no source text; `config.framesBurnedText` is not true, and a copy with text boxes has a clean copy (`crop.cleanKey`) | Configuration → crop + frames of each part clip (method above). Look at the part clips again after any re-teardown: a template saved before its copy was cleaned keeps the raw source clip | Hold: "Q14 model inputs carry the source's words" |

Q11 runs only when Q1–Q10 and Q12 pass (a paid run on a failing ready ad is wasted), and only in Make or when the user asks: a QC of many ready ads writes "— not run" for Q11.

- Q11 how to run: Back office -> Templates -> the row's menu -> **Test run** (works on held and draft ready ads; the status does not change). It starts one remix in your own business; finish it from Main Chat like a merchant. Pick a ready ad with no live run in that chat: a second Test run of the same ad there returns already_started and shows no run to open. Select the menu item by its exact text: "Approve as template" sits in the same menu and saves on one click. Never run Q11 from the Remix Lab: its cut detector reads different scenes than the product pipeline.
- Q11 frozen part: run `ffmpeg -i joined.mp4 -vf "freezedetect=n=0.003:d=1,metadata=print:file=-" -an -f null -` on the joined draft. Any freeze of 1 s or more that the original ad does not have is a Q11 fail. A canvas grab can draw black on the first seek: re-grab after a warm-up seek before calling a frame black.
- Q11 needs: before pressing [Use these], open each prop or place row that shows a picked file. A file of another kind (for example a video), or one file used for two rows, is set to [Like the ad]. Fix inputs before the first draw: redraws lose the line sheet.
- Q11 product: let the run ask for the product and write down whether it asked. A needs card that already counts the hero as ready with the ad's own product or an unrelated one is a Q11 finding: correct it the way a merchant would (the card's [Change], then answer), never by typing the product first.
- Q11 credits: when the test org cannot pay for a run, stop and ask the remix lead (money is the owner's call). A grant goes through Back Office -> Credits & Messages -> the org -> Grant, after the go and under a DEPLOY-LOCK row. Read the balance before and after and log the transaction id. Undo is Deduct of the same amount.
- Q11 beat: read the remix's join beat check (`state.project.join.beatCheck`). Fail when any ad cut is missing or off by more than a frame, or the video has extra cuts the ad lacks. A clean frame strip does not prove the beat.
- Q7 also fails when a shot prompt that names a hero product (merchant-supplied) describes the SOURCE product's look. Each such prompt names the product only by its @Name with action, framing and place: no colour, pack, cap, label, lettering or mark words of the source product. Check: read `config.shotPrompts[].prompt` sentence by sentence for each hero @Name. On fail Hold "Q7 shot N describes the source product's look"; the fix is a re-teardown on the current teardown agent.
- Q12 judges the parts the RUN will make: a remade whole-ad part over 15 s is split at run time at scene edges into near-equal parts (each re-split until it fits), so replay that split on the template's scenes. Fail only when a single scene alone is longer than the model max. Record the resulting part list.

### Completeness count (Q3, read-only)

Run on prod inside a read-only transaction (connection from the vault, never pasted). Complete = `brief` true,
`needs` ≥ 1, `prompts` ≥ 1, `moments` ≥ 1, and `frames` = `drawings` = `moments`. Any approved row that is not complete
is a Q3 FAIL. Drop the `where` line to count every status.

```sql
begin read only;
select t.id, t.status,
       length(btrim(coalesce(t.teardown_brief, ''))) > 0                    as brief,
       jsonb_array_length(coalesce(t.config->'entities', '[]'))             as needs,
       jsonb_array_length(coalesce(t.config->'shotPrompts', '[]'))          as prompts,
       count(m.v)                                                           as moments,
       count(m.v) filter (where coalesce(m.v->>'frameKey', '') <> '')       as frames,
       count(m.v) filter (where coalesce(m.v->>'lineDrawingKey', '') <> '') as drawings
from remix_templates t
left join lateral jsonb_array_elements(coalesce(t.config->'clips', '[]')) c(v) on true
left join lateral jsonb_array_elements(coalesce(c.v->'moments', '[]')) m(v) on true
where t.status = 'approved'
group by t.id, t.status, t.teardown_brief, t.config
order by t.id;
rollback;
```

## What the page cannot show (yet)

Q3 (plan version), Q4 hidden gaps, Q6 (stored clips) and the reading's link key (the reading must be stored under the Instagram code,
or a merchant who pastes the link never finds the ready ad) come from the developers' readiness report. Until the back
office shows them:

- Write "needs readiness report" in those cells, never Pass.
- Tell the user once: the remix lead runs the readiness report; the result belongs on the ready ad's page.

## Learnings

- **2026-11-19: 17 approved templates had no breakdown.** QC-tab approval checked only the Instagram link and the teardown never
  ran, so a merchant waited 12 min on "still reading your ad" and restarted twice. The 17 were set to held; the other 45
  were counted complete (all frames and line drawings present). The rule "incomplete template = FAIL" already stood
  since 2026-11-09 but nothing enforced it in code. So: count per item (query above), never trust status or memory.
  Code fixes are being built, not shipped: approve checks completeness and queues the teardown, the gallery shows
  only complete templates, and an unbroken template start runs the pasted-link journey.

## Report

Save one file per QC run: `ready-ads-QC-<date>.md` in the user's working folder. Show the summary table in chat.

```
# Ready-ad QC · <live or dev> · <date> · <N> checked

| Ready ad | Status | Q0 | Q1 | Q2 | Q3 | Q4 | Q5 | Q6 | Q7 | Q8 | Q9 | Q10 | Q11 | Q12 | Q13 | Q14 | Result | Fix |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| iced matcha latte (food & drink) | approved | ✅ | ✅ | ✅ | report | ✅ | ✅ | report | ✅ | ✅ | ✅ | ✅ | — | ✅ | ✅ | ✅ | PASS* | — |
| paint-by-numbers (home) | held | ✅ | ❌ | ✅ | … | | | | | | | | | | | | FAIL | find its Instagram post, make again |

✅ pass · ❌ fail · ⚠ warning · N/A · report = needs readiness report · — = not run (an earlier check failed)
PASS* = passes everything the page shows; waiting for the readiness report.

## Actions taken
- Held: <name> — <reason>
- Left for you to approve: <name>
- For the remix lead (approved but failing): <name> — <reason>
```
