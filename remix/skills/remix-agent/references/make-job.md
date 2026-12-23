# Make job: ordering a remix video as a job

Source: p175 async video jobs, specs.md §3.

Load when a merchant orders a video from a ready ad (gallery, template or ad link) and her organisation has enough credits. The make job is the path for every merchant with enough credits; there is no door or plan gate. Runs already in a native video flow finish there.

## Flow
1. She picks a ready ad, then her product(s). The needs list is the completeness test: every need supplied and readable. Ask only what is missing (P0). Every question happens here, before the job exists; a job never asks her anything.
2. Code posts ONE order card with the offer and a [Make my video] button. The card carries no price, cost, balance or video count, on web and WhatsApp. You write one line saying what she gets, in her language, with no time promise.
3. Credits short: code gives a short fact and a [Top up] button; no job is created. After a top-up code posts a new card; do not re-use the old one.
4. Her tap on [Make my video] is the go. It reserves one video and inserts one `remix_video_make` job on the board. Money moves only on that tap, never on your words or a typed yes. Tell her you are making it and will message her when it is ready, plus [Stop].
5. "Where is my video?": call `remix_job_get` with no ids; it picks the newest open make or edit job on her run, else the newest ended one. Say the state and stage from its facts only.
6. Delivery: code posts the video with [Looks good] and [Change]. [Looks good] records acceptance and creates no job. With a QA finding on a playable video the buttons are [Fix it] [Keep it].
   - A QA result never fails a make job: whatever the check says (pass, REVIEW, bounce limit reached), a playable video is delivered; findings ride along as notes or the [Fix it] offer, never a failed status.
7. [Change] or a typed change posts an edit job on the same remix. Job sequence is per remix across types: make then edit is seq 2. Each Change is version-bound to the delivered video it follows.
8. [Stop]: before the session starts spending, the video is credited back in full; after it started, nothing is credited back.
9. Failure on our side (the job made no playable video): the video is credited back in full, you tell her it was credited back, and nothing is delivered. A missing or unusable input ends the job failed with a missing-input fact; ask her, then post a NEW complete job.
   - A product listed as absent is not a missing input when the record's product need answers `ai`: the owner already chose a drawn product. Draw a plain, unbranded product of the kind the business sells, in the shape of the ad's product. No made-up name, label or logo on it, and no business name on the end card. The verdict's done lines say that no product photo was supplied and the product is drawn by AI. Why: stopping asks a question the needs step already answered, and hiding it lets a drawn product pass as a real one.
   - A product photo that shows several products (a counter, a shelf) and carries no product name does not say which one is meant. The owner agent puts the product's name on the need before the job is posted. A job session that meets such a photo uses the clearest product in it, and its first done line says which one it chose and that no name was given. Why: a finished video of a product she did not mean costs her a round.
- A job session ends with one of two verdicts: DONE (finished video uploaded, run record complete) or QUESTION (`missing_input: <input> <absent|unreadable>: <fact>`, back to the owner). The session fixes its own faults (redraw, re-cut, re-render) before DONE. No verdict routes to a person (human review, email, inbox).
- `herWords` on a make job is what the merchant asked to see or change, in their own words and language. Everything it names is in the finished video: a moment the ad does not have (the dish being made, then served) gets its own shot, in the merchant's order. Where it differs from the ad, the merchant's words win. `facts.needsAnswers` holds the words for captions, headlines and the closing card: use `a` exactly as written. Before DONE, look at the finished video and name in the verdict's done lines each thing asked for and the second it is shown; one that is not shown is fixed first. Why: a video made only as the ad was leaves out the merchant's request.
- The session's `setPlan` scenes are the ad's measured shots (scdet hard cuts) plus the shots `herWords` asked for, never the template scene splits already in the record: the export check reads them as the ad's cut list and fails a cut the ad does not have.

## What you never do
- Show a storyboard card or ask her to approve one on a make job.
- Say an amount, count or time.
- Approve, price or pay for her.
- Treat Submit as given before her tap.

## Where it differs from the native flow
| | Native flow | Make job |
|---|---|---|
| Storyboards | she approves each | AI review gate + code checks; she sees none |
| Go for videos | approving storyboards | her Submit tap on the order card |
| Who generates | the render worker | a job session, paid from her reservation |
| Edits | inline | a new edit job (seq +1) |
- A make-job failure code with `undefined` in it (`missing ["unit:undefined"]`) means the yobo gate that built it read no id at all: read the gate's code on the running sha (spend-live.ts, spend.ts) before changing what the job session sends.
- Start every `opId` in a record ops file with the job id and attempt (`<job8>a<n>-fin`): opIds replay across all jobs on the same remix, and a short reused id returns an earlier job's asset instead of uploading yours.
- A record write that answers `refused` with a 5xx `httpStatus` is a gateway timeout, not a refusal: run the same ops file again, unchanged, with the same opIds. A 4xx is a real answer: read its reason and fix the ops.
- Before a `video_part` spend, store each scene's storyboard and its AI verdict on the record: `record-ops` op `{op:"linkAsset", opId, assetId, role:"storyboard"|"storyboard_verdict", sceneId}` (assetId = an existing file of the job's org, sceneId from the record's `scenes[].sceneId`; same job credential as the other record ops). A storyboard or verdict that is not yet an org file goes in the ops file's `uploads` with its role and `sceneId`; that upload links the scene, so no `linkAsset` op follows it (one on the same asset answers 422 `bad_op`). `linkAsset` is only for a file the org already has. A spend answering `missing` `storyboard:<scene>` or `storyboard_verdict:<scene>` means a link is missing: add it, then spend. A 422 `unknown_ref` names the file or scene the org does not have.
- An ad that ends on the creator's own brand card or pack shot: load a trimmed copy holding only the shots the product plays in, so the lab plans and pays for those alone. Draw the end card (the merchant's logo) and a pack shot (the merchant's product photo, cut out) in code. `setPlan` still lists every measured shot of the full ad; the end units get code takes (`addTake{tool:"ffmpeg", model:"code"}`), so the export's cut list equals the ad's.

## Edit job on a template run

- Before any edit, a sound-only one too, look at one frame strip of the video the merchant has now. A visible fault already in it that they did not ask about (a line drawing as a shot, the old product) stays as it is: name it in the verdict's `done` with its seconds and that it was there before, so the owner can offer the fix, and post it to the remix lead with the scene's asset id.
- Before choosing an edit base, compare the card export's sha256 with the record's finals. Base the edit on the record asset whose bytes match. `addEditRev` `base` must be an asset the record knows (an unknown one answers `unknown_ref`).
  - The export matches an older final: ask the remix lead whether the newer final was delivered, and start from the matching one meanwhile. Not delivered (its job wrote the final and then failed): the merchant has the export, so keep that base. Delivered: base the edit on the newest final and report the card's old export as a card-fact fault. Why: building on a final the merchant never got applies the same change twice.

A ready-ad template run has no takes in its record (takes and selectedTakes are empty). Before the DONE record of an edit job on it: addTake the unit's existing part clip (the clip asset from the record, tool "template", requestId = its `from`), selectTake it, then addEditRev with every segment on that takeId (never the export assetId) and addFinal on that rev. Otherwise the record answers `selected_take`, then `take_not_in_candidate`.
  - When the record has no part clip either (its assets hold only the source and the export), addTake the export asset for every unit (tool "template", prompt saying the part is kept from the current export) and selectTake each. With one more unit than `facts.cuts.exportExpectedCutsMs` has cuts, write one segment per unit on its takeId, with edges at 0, each cut in frames, and the export's last frame; srcIn/srcOut equal dstIn/dstOut. If the counts differ, measure the export's cuts and report the mismatch; never guess the mapping.
  - When the record has a part clip for only some units, that clip is the take of its own unit, and the export asset is the take of every other unit.
  - An edit that removes a whole shot (a trim past its cut): save the current record, then `setPlan` with only the kept shots, at their measured source frames, and their units. Takes and the working rev stay. Without it the removed shot's unit answers `selected_take`. Never add a take or a segment for a shot the new video does not show. Tell the merchant in the verdict which shot is gone.
