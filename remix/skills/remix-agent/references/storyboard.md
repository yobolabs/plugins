# Storyboard (per-shot cards)

Back to [SKILL.md](../SKILL.md). Read when building, showing or checking storyboards.

Order per shot: **source frame -> line drawing -> storyboard image**. Each shot gets its OWN line drawing from its OWN
source frame (position and framing only). A master picture or set picture is a reference for one set; it never
substitutes for the shot's own line drawing. Line drawings never go to a video model alone (the old subject's shape
leaks into the new product).

**Video model: Seedance only, never Kling.** Every remix video part, draft and final, runs on Seedance 2.5. Never route drafts to Seedance 2.0: its queue stalls past the part deadline. The draft model comes from the first profile with stage "drafts" in `ads_gen.remix_model_profiles`, not from the run's chosen model. A clip of one continuous shot uses Seedance
image-to-video with the start picture as `image_url` and the end picture as `end_image_url`. A clip spanning several
shots uses Seedance reference-to-video: ordered `image_urls` (start picture first, end picture last), bound by @ tags
in the prompt. Reference-to-video takes no first/last frame field and must not be mixed with one.

**What a storyboard set must hold:** one storyboard for every clip (a clip = one continuous shot between hard cuts; a template run splits at the ready ad's own cuts, so a scene never holds two clips). A moving clip's storyboard is ONE timed keyframe sheet (first frame, every beat start, every ★, last frame); a still is one picture from its one source frame. A shot that comes back (same setup and framing) reuses its storyboard. PLUS a start and an end edge picture for every video part sent to the video model, drawn from that part's own first and last frame; a keyframe sheet is never an edge picture. The review fails a set missing any of these. (Dropping edge pictures for sheet clips, STORYBOARD-SPEC F4d, is not built.)

People who speak: one picture per shot, see `types/people-dialogue.md`. One continuous shot past several people: `types/one-take-people.md`.

**Clip requests (one rule set for every video part):**
- Each clip gets a storyboard of at least two keyframes: its first picture and its last picture. Add further keyframes only for significant moments that give the clip context.
- Send a clip only the pictures it needs. Never send every picture of the set to one clip.
- Check a clip's request against the draft model's own limits (picture count, length) BEFORE sending, and fit it in a stated order, logged. A part that needs more pictures than the model takes is split at a shot edge first; trimming is the last resort. Never switch to another model silently to make a request fit.
- Never show the same product twice in one shot (two servings, two packs side by side): show ONE of the merchant's product, or different catalog products. When the ad's idea is multiplication (rain, pile, stack, many units), keep it with many units of the merchant's one product. Storyboards and video read as real photos of the real product: the merchant's own photo comes before an AI-made product picture, and an AI or plastic look is a review fail.
- The source clip is not a visual reference. It is sent only when the part keeps the ad's audio, and then as the extracted audio track only, never the video file.
- After any edit (scene change, picture swap, plan or storyboard redo) web chat and WhatsApp show the changed image by default.
- Modes: one continuous shot with no key moment between its start and its end is an image-to-video clip. Its `image_url` is the clip's start picture and `end_image_url` its end picture, nothing else; cast and product are drawn into the pictures. A clip spanning several shots, and one continuous shot with key moments in between, is a reference-to-video clip: ordered `image_urls` = start picture, the scenes' storyboards, end picture, then only the sheets that clip needs; the prompt says "@Image1 is the first frame, @ImageN the last frame". Never mix the two modes, and never send a reference-to-video clip a first/last frame field.
- Edge pictures: a still shot's picture is also its clip's end. A storyboard drawn over a line drawing is its clip's start. A keyframe sheet is never an edge picture. Edge pictures are drawn like setup shots, from their own frame, with the scene's storyboard as look reference.
- Burned-in text: a storyboard or keyframe that shows source text fails review. Clean the text off source footage only for kept clips (cut, not generated), never for generated clips.
- Template parts: the template's prompt (preset recipe) plus this clip's needed pictures. The template panel is the script only, never a picture (`types/template-reel.md`).
- Picture request order, for a picture request: Image 1 is the colour picture being edited or continued (the approved storyboard or the previous colour frame); then the cast and product sheets; the line drawing last, labelled "framing and positions only". For a video request the order is per mode above (image-to-video: start picture, then end picture; reference-to-video: start picture first, end picture last). A line drawing is never the first or only image. A clip request with no colour picture is not sent to the video model: it has no approved storyboard yet (RULES 12, storyboard first). The fact (which clip, colour picture missing) goes to the run's owner, who draws or redraws that storyboard.
- Video words for a clip never append a scene's own text: scene text can come from an earlier pack and name a product the brief replaced. What the approved storyboard shows reaches the video as each shot's first line.

**One storyboard per shot, built from keyframes, decided.** A fast-cut ad gets one storyboard for every measured shot (20-37 on a fast ad), never one per video
part. Each shot's storyboard is ONE keyframe sheet of that shot's key moments: first frame, every beat start, every ★,
last frame. A long shot is split at a real moment (a beat start or a ★), never mid-action. It is redrawn with the merchant's cast and product. That is for any source with no speech, even when people appear in it. People-dialogue ads (people who SPEAK) use
one label-free picture per shot instead: a master per camera setup, and every other shot of that setup drawn from its
own line drawing with the master as a reference (`HOW-REMIX-WORKS.md` §A rule 7, proven on the 10-29 dialogue run).
A product sheet needs only one ticked moment, the same as the lab; there is no minimum of 3. The 4 s floor merges only video parts (`groups.ts`
buildGroups), never storyboards. Do not re-raise this as a cost question.

## Per-card fields (what the card shows and stores)

| Field | Rule |
|---|---|
| Source frame / storyboard | shown side by side; tap to compare big (WhatsApp review page first). The line drawing is not shown (see Rules) |
| Window | frame-exact start-end, **on the music's beat** |
| Windows tile the audio | no gaps, no overlaps, total = audio length |
| Type | `still` / `moving` / `keep` (merchant's clip as is) / `mine` (merchant's clip, mined) |
| Cast / set / product | named people, set picture, product refs for this shot |
| Lines | spoken lines that fit the window (speaker, ON/OFF screen) |
| Brief slice | the shot's own brief row first (`- **S<n> (a–b s):** …`, where `S<n>` is scene `s<n-1>`); the source reading line only for action and framing. The shared brief carries no per-shot rows (see brief.md) |
| Check + approval | AI/code check result; the merchant's approval (never the agent's) |

## Rules

- A still is drawn from its ONE source frame, never from a keyframe sheet. Any reference that names a sheet, even one with a single panel, makes the model draw grids or split panels. Edge frames (single frame) render clean. Video scenes keep their sheet of every moment.
- The AI storyboard review must include the check "one picture, no panels, grid or split". Without it, split frames pass review.
- Seedance renders clips of at least 4 s. A short scene keeps the ad's cut through the preset clip recipe (render window, play the scene).
- A line drawing is an internal framing input to the picture model only. The merchant never sees one: not in chat, the review page, the album, the cards or the video. The merchant sees the source frame and the new storyboard picture. The Remix Lab is a team tool and may show line drawings.

- **Product words in every storyboard prompt come from the approved sheet**, as principle P5 in `../SKILL.md` requires.
- Add no text, captions, logos, labels, numbers or watermarks (panel labels only on keyframe-sequence frame sheets: `types/product-hero.md`). Keep the real product's own printed design exactly as the selected or approved reference shows it. Do not infer hidden packaging surfaces or physical dimensions from generated images. A merchant instruction that excludes overlays also excludes a CTA overlay.
- A scene is one continuous shot between hard cuts; a short scene keeps its own timing (a model may render longer than
  the window; the player stops at the window).
- **The global prompt reaches every storyboard picture.** It holds brand, product, cast and look only; scene beats go
  in each scene's own words. A whole-ad scene plan in the global prompt drew every beat into every scene.
- **The product image goes only to scenes that show the product** (from the plan). Every storyboard and video prompt
  carries the real-size line. Sent to every scene, the product was pasted huge into the room, toast and presenter
  shots, and a "replaces the ad's main subject" line made the presenter hold it.
- **End cards and text masks never reach the picture model.** Drop the source's logo/end-card frames from the panels at
  read time (they came back as a model-drawn brand name), and inpaint caption masks (white boxes were copied as boxes).
- **Re-imagined scene, different business:** pick "a new set" and use the per-scene purpose check's new idea before
  any picture; line drawings of the old place (landmark, stands, logo card, captions) are framing only.
- Redo with notes = edit the last try (Image 1 = last try), change only the note. Removal notes ("remove the plate in
  - A Redo note restates the whole beat order (what each panel group shows, in time order) and then the fix. A note that names only the fault lets the redraw drop beats that were right before.
  the foreground") stick; replace notes ("make view 2 a plate") often keep the old content: after one failed edit,
  drop it and draw fresh. A fix typed in chat re-draws only
  that scene, after asking (paid).
- The merchant's instruction goes first in the swap prompt and wins over every default.
- Merchant photo marked "use my image" is used as is for that scene, not redrawn.
- Show each shot's speaker and line next to its storyboard; a picture cannot be judged without the words.
- Review & approve: ONE "storyboards ready" message with one button, not one message per storyboard. A failed one is
  named, never hidden behind a count.
- Models for pictures, which fits which job: `remix-context` search "higgsfield gotchas" and the
  type files. Prompts over 5,000 characters are refused by the many-reference picture model: fall back to each rule's first sentence.
- Never the same product twice in one shot or ad (several items in the source: show ONE of the merchant's, or different catalog items); real-photo look, merchant's own photo first (R30).
- When the new product has a different shape from the ad's product and a person holds it, draw a reference picture of the cast holding the new product first and pick it in that scene: "Put my product in the storyboard" draws from the ad's real frames, so the held product keeps the old silhouette, and redo notes do not fix held shots.
- A drawn picture can come back with a transparent backdrop that shows as black. Read its channels (`magick identify`) and flatten it on the set's backdrop colour before the review; it is not a failed draw.
- A product that lies, leans or hangs: the picture model draws its label upright again, whatever the words say. Cut the product out of the merchant's photo, turn and scale it, paste it into the scene picture in code, and send that guide as Image 1 with "change only the light, contact and set; keep the printing in this direction" and the turned photo as Image 2. Then read every printed word at full size: an end picture drawn from the start picture can lose a letter; paste the label back from the start picture when the product sits at the same place.

## Keyframe sheet

- A keyframe sheet never leaves an empty grid cell: its moments are padded to the full grid with in-between moments inside the same shot.
- A video part drawn as one clip sheet is the same picture on every member scene. Anything the review reads per scene (failures, redraws, remakes, grants, the quality-fix count) is read through the part, so a failed part sheet ends in the storyboard failure line and [Fix it] redraws the part once.

## Model fallback

- A fallback redraw on another model carries the scene's data, never another model's own variables. A variable only some board functions declare is listed as function-only and dropped for a function that does not declare it. Add a new function-only variable to that list; never copy a full per-function list, since it drifts and drops live variables.

## Numbering

- The merchant's scene number is the caption number: the ad's kept shot is Scene 1, and internal scene indexes never reach the merchant. The agent passes the merchant's number in scene operations and the app maps it.

## Safety refusal fallback (worn apparel and lingerie boards)

In testing, Flare, Sunburst, Grok 2 and NB Pro refused these boards; Qwen Image 3 Edit accepted them with the product and cast kept. On a safety refusal the draw goes Flare, then Qwen Image 3 Edit (1-3 image inputs, its own aspect list, nearest ratio, never a default 1:1), then NB Pro, then NB, skipping any model that refused that shot.

## Worn underwear photos

- Send the picture models a garment-only image, never the person or close crops of the body. Build it in code: mask the dark garment pixels, close and fill holes to get the garment area, recolour skin seen through sheer parts to light grey, set everything else to white; check the straps and appliques survived.
