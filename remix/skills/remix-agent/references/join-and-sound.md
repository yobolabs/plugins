# Join and sound

Back to [SKILL.md](../SKILL.md). Read when joining video parts, laying music, exporting.

- **Clip length: render at the model minimum, then trim to the scene's measured length.** Never ship a clip longer than its scene.
- **The join runs by itself as soon as every part has landed**. There is no parts approval and no join ask: the merchant sees ONE joined video with [Looks good] / [Change a
  part]. Parts shown only on request.
- **The join is part of making the video, never its own step, ask or charge**. The merchant sees ONE all-inclusive price for the video: parts + join + every re-join. Never name
  the join in a quote, a price line or a button ("putting it together: N credits" is wrong). The join's credits stay
  in the total (price value unchanged; pricing is parked) and are debited under the video's one consent. A re-join
  after a part or music change runs by itself and adds no charge of its own; a failed-join retry adds none either.
  A closure where every part is kept (free) still has one video price, never a "join" line.

- **Audio = the ad's own music by default when it has no speech**, ONE track laid ONCE over the whole joined video, cuts
  on the source ad's own cut frames (rule in the cut list below). Chat line: "Using the original ad's sound." No extra tap.
- **A remade part that had a voice keeps that voice**. The teardown marks which source parts carry a voice
  (measured speech, set by code). The remade part's video call gets that part's source clip with its audio as the voice
  reference, bound in the prompt ("@Audio1 = the speaker's voice; say the brief's line in this voice"). For every source, own or another
  brand's. `hasVoice` is MEASURED speech (transcript, else a speech detector on the
  source audio; unsure = voice), never the reader's line kind (a voiceover was once filed as on-screen text). The join keeps each part's own audio (remade = model
  audio, kept = its source slice); the full source track is never laid over a remade voice part (a drink ad's voiceover
  once played over gelato shots this way). A music-only source = the ad's music, cut to the scene windows. No separate
  voiceover, TTS or sound-effect track. Internal keys (`adMusic`) never reach text the agent can relay.
  - A voiced ad with a music bed: split the ad's audio and the made part's audio into stems (`demucs --two-stems=vocals -n htdemucs`). Lay the ad's music stem once over the whole video and the part's voice stem on top; never the ad's full track. Before the join, transcribe the music stem: it must hold no words. Check the export by transcript (new lines heard) and volumedetect.
- Parts WITHOUT voices are encoded with no audio (`-an`); a silent AAC per part pads every join and pushed later cuts 33-100 ms late.
- A filter graph kept in a file loads with `-/filter_complex <file>`; new ffmpeg builds refuse the old `-filter_complex_script`.
- Voiced parts keep the video model's own audio; the ad's track is never laid over them; their cuts follow the speech.
- **With the ad's own audio, every cut lands on the source ad's cut frame exactly.** Never snap cuts to a computed beat grid
  or a guessed tempo. Beat detection (by Cadra) is used only when the ad's audio is replaced. Proof = the EXPORT: measure its real hard cuts (`analyze.py`),
  including a cut the video model makes inside a part. Matching the slot edges is not proof (2026-11-09 run: slot cuts
  drift 0, export 133 ms longer than the ad, unseen by the slot check). Table: cut · source cut · offset on the export;
  more than 1 frame off is a fail. A miss goes to the Editor role (Cadra decides retime, split or accept); yobo only measures.
  - Check each part's key beat time against its slot before the join. A beat past the slot end is retimed: the whole part into the slot (`setpts=(N*<slot>/<part frames>)/<fps>/TB,framerate=fps=<fps>,trim=end_frame=<slot>`), never trimming the beat off or moving the ad's cut.
  - A trim of the joined video (cut its first or last N seconds) is one cut of picture and sound together at a whole frame (`trim=start_frame=<N×fps>` with `atrim=start=<N>`, a fade of a few ms at the new edge against a click); the ad's track is never re-laid, so every cut keeps its place in the music. Proof on the export: each measured hard cut moves by exactly the trim, and the audio lag against the source window is 0 ms.
    - Before a trim, read each overlay's in and out frames from the run's join settings and look at the frames around the new edge. The new edge never lands inside a text or logo entrance or exit. When it does, rebuild that overlay from the clean part so it is whole at the edge, and keep the trim length the merchant asked for.
- Harm guarded: a cut 100-250 ms off the ad's music reads as a bad edit to the merchant, though every slot was correct.
- Render whole seconds rounded UP, play the exact length; count frames from the running total; stop parts by frame
  count (`-frames:v`, read with 0.5 s spare), never output `-t`.
- Each picture and clip window once; fewer assets than slots -> hold shots for 2 beats; never the same product in two
  shots in a row; payoff of each clip lands on a beat with at least one beat after it; end card lands on the music's last hit.
- A slot under 250 ms is merged into its neighbour (default; the value is the remix join minimum-slot row in `_context/LIMITS.md`).
- Measure the export: re-run the analysis; cut count and times must equal the plan.
- The logo overlay never shares a frame with the product's own printed brand: place it on the end card after the product shot, or leave it off when the product already shows it. Compare the logo's own colours with the frames it sits on; when close, put it on a contrasting rounded card (white by default), and check one final frame for legibility.
- End card: org brand logo, fall back to the yobo brand profile when the slides brand kit has none. Captions and on-screen
  text come from a word-timed transcript in post (Finish); shown to the merchant before export.
  - A logo asset can be an opaque box of any background colour, not only white: check it for alpha first, key the corner colour to transparent (fuzz about 15-20 %), trim to the wordmark, write a 32-bit PNG, then size it by the wordmark's width.
  - An end card drawn in code keeps its build as a script in the job's work dir: each layer (background, frame, logo, product) its own file, the logo's size and position as variables. A change to one element re-runs the script with one value changed, never paints over a flattened layer.
- Edit jobs that restyle captions or a logo change only what the join drew as an overlay: read card facts `overlays` and `logo` first. Empty `overlays.text` or a null `logo` means there is nothing to restyle; words printed inside the picture are part of the shot. Return DECIDE with the question to the merchant ("you") and labels in their own voice: [Use my business logo and write the captions] (rec) · [I'll send my logo] · [Keep it as it is]. Never redraw or crop a logo from a frame, never recolor pixels to fake a caption.
- A source text beat that sits BEHIND a moving object is redrawn in code behind the made part's object too: take a frame of the made part where the text area is empty, and multiply the text layer's alpha by (1 - mask), mask = frame-difference against that clean frame (grey threshold about 14, dilated about 7 px, blurred about 1.5 px). Check one frame where the object crosses the words before the upload.
- WhatsApp video cap is 16 MB: the chat gets a copy that fits (about 15 MB, 720p if needed); the full file stays in Ad
  Studio. If the send fails: one line in words with a button to Ad Studio, never a raw link.
- Export waiver: the MQL waiver applies at export too (quote passes the remixId).

## Music

- Sound is approved by ears only: the merchant keeping the video, or a person who listened. A session reports measurements (entry point, loudness, old track gone) and writes "not checked by ear"; it never answers GO on how something sounds.
Music: default = the source ad's own track; the merchant can search or pick a track we already have;
similar-track matching only with a free source (no paid music vendor). From scratch, the same match and search, seeded by the script's mood.
Planned rule: when the original ad talks and no part has a spoken line, the join lays one library track picked by the ad's mood and tempo, named in the ready line with [Change music]; the final QA states it as a fact. Until that is built, such a join is silent by design and the final QA says so without a hold.

- A music-level change on a track with no speech (stem split shows no voice) is one gain over the whole track: `ffmpeg -i <base export> -map 0:v:0 -map 0:a:0 -c:v copy -af volume=<N>dB -c:a aac`. The video stream is copied, so cuts and length cannot move; prove it with the video stream md5 equal to the base export's and the new integrated LUFS.
  - Starting step when the merchant names no amount: "a little" quieter or louder = 4 dB, plain "quieter" or "louder" = 6 dB, measured from the video the merchant has now. Say the step and the LUFS before and after in the proof line.
  - Louder past the base's headroom (base peak + gain above -1 dBFS): add a limiter after the gain, `-af "volume=<N>dB,alimiter=limit=0.78:attack=5:release=50:level=false"`, so no sample clips; aim near -14 to -16 LUFS. Measure true peak on the encoded file (`ebur128=peak=true`), not on the limiter's ceiling: the AAC encode overshoots it. Over -1 dBFS: lower the ceiling and encode again from the base. The proof adds the new true peak (at or under -1 dBFS) to the md5 and LUFS lines. On a base already near -14 LUFS the limiter takes part of the gain, so report the LUFS change measured, not the gain set.
  - With speech in the track, lower only the music stem under the voice and keep the voice level; never a whole-track gain.
  - Each try starts from the base export, never from an earlier candidate, so gains never stack. The one exception to the edit-base rule of `make-job.md`: when the video the merchant has now already carries an earlier job's level change (the export's matching record final, or a newer final the remix lead confirms is the one that plays for the merchant, has a non-zero `gainDb`), start from the newest final at `gainDb` 0 with the same video stream md5 and set the total, old gain plus the new step. Use that final's asset id as the revision's `base` and write the total in `gainDb`. No final at `gainDb` 0 has the picture the merchant has now (a trim or picture edit came after the first level change): copy the picture stream from the newest final and lay the source ad's track once at the total gain, with the start offset and end fade saved in the newest join settings; the revision's `base` is then the source asset, never the newest final, whose sound already holds the old gain; prove 0 ms lag against the newest final. Measure the result against the video the merchant has now, which is the final that plays for the merchant when the card's export is another one: the change asked for is the difference between those two. Delivered does not prove it plays: the merchant's page can still show an older final. When the export and the newest delivered final differ in `gainDb`, ask the remix lead which version plays now, and write the start version in the join settings note. Why: a second gain on the export encodes the sound a second time with loss.
  - A level ask that reverses the last one ("a little louder" right after "quieter"): read the levels already delivered from the record's edit revisions (`gainDb`) and set the new total between the last two, about 3 dB from the current one when the gap allows. Never return to a level the merchant already asked to change.
- Video longer than the ad's music (an end shot held longer): the track stays laid once and unchanged; the added time gets an echo tail of the music's last ~0.4 s built from delayed copies only (asplit → adelay → volume → amix normalize=0, then afade out to the new end). Never `aecho` on the slice (it passes the dry note, so the last note plays twice) and never loop or re-lay the track. Check: the per-0.25 s mean volume equals the source up to the music's end.

## Post

After export the video posts through the Buffer / Hootsuite route; direct Instagram / Facebook posting waits on Meta app review.
- Before the logo card, look at the logo input: a business-profile logo can be another brand's mark (a link shortener, a platform icon). When it is not hers, cut her logo from her own inputs (a poster or flyer she supplied), whiten its background, and put the fact on the run summary and verdict; never draw another brand's mark into her ad.

## Sound and cuts 

- An edit request that names clips ("clip 2", "the third shot") counts the shots she sees: measure the export's hard cuts (scene detect on the exported file) and number the shots between them. Slot edges in the plan or the card's expected cuts include held stills split into several slots, so they do not match what she calls a clip.

- "Anytime we use the audio from the ad, the edit MUST match."
- With the ad's own audio, every cut sits on the source cut frame (`analysis.hardCuts`), frame-exact. The original editor already cut to that audio.
  - The export check reads the run record's scene boundaries (`record.scenes[].from/to`) as the ad's cut frames, including a boundary inside what the lab made as one continuous video; the lab join does not add that cut. Before export, list them and check the export has a hard cut at each (`select='gt(scene,0.15)'` times); a missing one gets a cut in code (a punch-in or reframe at that frame), with the music track copied untouched.
    - Plan the record so this never fires: a scene edge only where the ad hard-cuts; a kept/remade splice inside one ad shot stays inside one scene (`tools:slack-intake` make-job charter, op shapes).
    - Before the join, run scdet on every made part. A hard cut the ad does not have at that time is fixed in the join: when it only reframes the same subject, ease a push-in (zoompan) over the frames before it to the after-jump scale about the subject centre, then fade 0.2 s across it; when content changes, fade 0.2 s. Re-run scdet on the export. A second paid part only when the fade still reads as a jump.
    - A part whose last ad frames are veiled (something sweeping the lens) and clear only after the ad's length: keep it at 1x and join a short dissolve (about 10 frames) to the clear frames inside the ad's length. Never speed up the tail: the faster sweep reads as a hard cut on the export check.
    - Before upload, measure scdet on the export at every setPlan scene edge: each needs a score of at least 8 (the `select='gt(scene,0.15)'` pass above is not enough), or the export check reports "no cut in the video". A partial-frame change on a light backdrop (a panel popping in, a staggered exit) scores lower than a full-frame cut; strengthen that edge in code (darker backdrop, another element entering on the same frame, the staggered exit moved onto the edge frame).
  - A fix job whose card carries no finding text measures the export first: hard cuts (`scdet`) against `facts.cuts.adCutsMs`, sound, and the planned overlays in `facts.overlays`. A cut the ad does not have (a part laid across two ad shots puts its inner cut inside one ad shot) and planned text missing from the frames are the faults the fix repairs.
  - An edit job that retimes a shot works from the export's own frames when the export carries the plan's watermark: a static watermark survives a slow-down or interpolation, while a re-cut from the clean part input drops it.
- Never move cuts to a computed beat grid. Beat snapping is only for a new track, from beats found by Cadra and stored in the template.
- With the ad's own audio the remake keeps the source length generally. When the track has no real beat or hard timing (ambience, sizzle), clip timing is flexible and the ad's audio fades at the new end. A replaced scene takes the slot of the shot it replaces.
- Sound-led formats (ASMR, POV, food sound): the parts' own sound is the product. Do not lay the ad's music over it (lab: untick "Use the ad's music"; the join lays the ad's audio once and drops every part's own sound while it is on). Pick sources by format and sound, not by plays.
- Export check: cut times equal the source's cut times within ±1 frame.
- Speech in the source is a voiced script line, or a voice whose style, language or pace describes speech. Two of those saying none or silent means no speech. A voice field that only says "silent" is not speech, so the ad's own sound is laid. A silent join where the ad's sound is wanted is our fault: re-join it once (free) and never ask the merchant.
- The ad's own cut frames are quantised and can drift off their music, and a beat grid can lock at half tempo. Record both grids and their cut shares before choosing one; on such ads no fixed grid reaches a high cut-on-beat share.
- **With the ad's own audio over a remade part, the ad's sound hits land on their action.** Measure the ad's sound hits (onsets or peaks, e.g. ebur128 or astats per 0.05 s) inside each remade shot and the part's motion peaks (scene score or frame difference). A hit whose matching action in the part is more than 2 frames away is a sync fault the job fixes inside its attempt, before delivery:
  1. first, free: retime the part in code (segment speed changes: squeeze holds, stretch the rest) so each action lands on its hit; audio untouched, the ad's cuts unchanged;
  2. else regenerate the part with the hit times written into the prompt (same spend rules), then measure again.
  What is left still ships; the verdict names the measured offsets. Why: video models time actions late or hold frames, so a cut-only check passes a video whose sound effects land on a still picture, and the merchant hears it at once.
- Louder music on request: re-mux with the video stream copied and the ad's track re-laid once with the gain and limiter of § Music, "Louder past the base's headroom", and the same fade; that line also holds the check.
- The creator's end card inside the ad's only shot: give the lab only the part before the end card (its "Use only from … to", or a trimmed copy), and make her end card in code: the last made frame held to the scene's end, a fade to black, her logo. Upload that extended clip as the unit's one take so the plan keeps the ad's single scene and the export check finds no cut the ad does not have. No generated seconds pay for the logo.

## Final QA

- The audio check runs `ffmpeg -hide_banner -i <export> -af volumedetect -vn -f null -` at info level (never `-v error`, which hides the result); not silent = mean_volume above -60 dB.- A join built from an image sequence maps the frames and the ad's audio with `-shortest` omitted: audio a few ms shorter than the frames makes `-shortest` drop the last frame. Check `nb_frames` equals the ad's frame count.

- An overlay added after the join (her logo, a badge, a caption) never covers our own mark. When she names only "the corner", use a corner the mark does not occupy and keep captions out of the mark's box.
  - Before placing any merchant overlay in a corner (logo, badge, sticker), read one frame of the export to see where our mark actually sits, and use a different corner. Never place it from the placement doc alone.
- Place each text overlay from the made part's frames, not from the ad's text box: when the new product covers the ad's text spot, put the line (with the logo, as one block) in the clearest band of the part, checked on a frame strip over its whole time on screen, so it never covers the product.
- A title redrawn on the ad's own camera move: extend the tracked zoom curve backwards and draw the new title from the first frame any of its letters is inside the picture. A longer line enters earlier than the ad's; started at the ad's own title frame it pops in. Check the corner strip of the 5 frames before and after its entry.
- An overlay-only edit (logo, badge, caption drawn on top) keeps every frame's timing: render the video alone with the frame count (`-an -frames:v <input count>`), then remux the input's audio by stream copy (`-map 0:v -map 1:a -c copy`); a single pass with `-frames:v` and `-c:a copy` stops muxing before the last audio packet. Then prove it on the files: hard cuts measured on the input export and on the candidate with the same detector and threshold must be equal, and the two audio streams compare equal (`cmp` of `-map 0:a -c copy -f data -`). The card's expected cut list can differ from what a detector finds on the export; it is not the bar for this kind of edit.
  - A sound-only edit (level, music) keeps the base export's cuts the same way. Before a second candidate, measure the base export's hard cuts against the card's expected cuts; a mismatch is a pre-existing fact, reported in an FYI verdict (what is done, what waits), and the picture stays untouched unless the merchant asked for a picture change.
- The join lays our own mark in its one ffmpeg pass, so no unmarked file exists. The final QA grabs its frames with the mark's box covered and gets one fact line naming the box. Our own mark is never a finding and never offered as a change, on the draft or the final join.
- Keying a moving mass (clouds, smoke, snow) from the ad over a new layer: key the MASS, not bright pixels. Find the mass edge per column, smooth it with a wide median, exclude the old product's colours before finding the edge, and limit how far the edge can move between frames in the mass's direction of travel. Brightness alone leaks the old brand's white text and coloured parts that sit near the edge.
- Conform a part whose frame rate differs from the ad's with `framerate=fps=<ad fps>` (blends), never `fps=<ad fps>` (duplicates frames): duplicated frames score as a hard cut in scdet, and the export check reads a cut the ad does not have.

## A generated part that covers several ad shots

- A video part made in one generation call can hold two or more ad shots. The clip then has its own cut or cuts inside.
- Yobo measures the clip's inner cut or cuts and passes the clip as ONE SLOT PER AD SHOT. Each slot plays a window of the same clip. The boundary at the clip's own cut is fixed: piece A ends exactly at the cut, piece B starts there.
- Trim only each piece's outer end to its ad shot's length. Hold the end frame (`holdMs`) when a piece is short.
- A piece much longer than its ad shot (more than about 1.4x) is never sped up whole: pick the sub-range that holds the shot's beats in order (read a labelled contact sheet of the piece), drop the idle head or tail, and retime only that sub-range onto the ad's frames. The cut frames stay the ad's.
- Every ad cut then sits on a join, never inside a clip.
- Never ask for a second render to fix timing. Only a clip whose inner cut is missing or too far from the ad's shot change goes to `unfixable` (one split remake, then the finding).
- A kept part that ends inside a continuous shot ends on the last frame before the old product first shows (measure it on a frame strip); a template scene edge after that frame keeps the old product on screen. The join there is a hard cut: a generated part's background never matches the ad's frame for frame.
- Before the join, run scdet on the part itself and match each of its cuts to an ad cut. A cut the part made inside one ad shot (a jump the model added) gets a short dissolve inside that piece (hold the last frame before the jump for 2-3 frames, then xfade 0.1-0.15 s into the frames after it), so the export's cut list stays exactly the ad's. When the jump only reframes the same subject (a scale change), ease a push-in (zoompan) over the frames before it to the after-jump scale about the subject's centre, then fade 0.2 s across it; when the content changes, fade 0.2 s. Pay for a second part only when the fade still reads as a jump. Check the export with scdet: every score above the ad's own highest non-cut score must sit on an ad cut frame.
- A made part spliced inside one continuous ad shot never matches the ad's objects exactly (shape, width, small parts), so a blend at a still moment shows a double image. Compare the ad frame and the part frame at the splice first, put the splice where something moves fast (a lid, flap or hand), blend 3-4 frames there, and check the blend frames at full size and that scdet shows no cut.
- Before the join, compare each made part's backdrop with the ad's (one frame, mean colour of a background patch). A part on another backdrop is graded in code (curves) to the ad's, never re-rendered; grade stills and parts to the same backdrop so each scene edge keeps a detectable hard cut.

## Keep scenes in the full-run join

- In the full-run join, keep scenes enter as source slots, cut from the stored copy by the scene's measured shot frames. Earlier they were dropped from the join.
