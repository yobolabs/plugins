# Lab: open it, drive it, who does what

Back to [SKILL.md](../SKILL.md). Read on every invocation of the skill (with or without an ad link), before the
first step. Principles this serves: P1 (the lab's defaults are the product), P3 (every step a tap; the lab is the
engine) and P6 (say what you see, never false).

## When someone invokes this skill (with or without an ad link)

When someone invokes the remix skill, with or without the URL, open the browser and load the remix site. Do this first, every time:

1. **First time?** No Remix knowledge base tools in this session (no `search` on the Remix KB) → walk the user
   through `references/setup.md` (Claude app → Settings → Connectors) (Remix KB MCP; users have no local context files, the KB is their only source).
2. **Search the Remix KB** for this ad type and any past run of the same ad (`remix-context` `search`).
3. **Open the team lab** in the user's own browser (they sign in with Yobo Connect; never ask for a key):
   ```bash
   L='https://remix-lab.yobolabs.ai'
   AD='<ad link, or empty>'                     # Instagram/TikTok/YouTube link or a direct .mp4
   [ -n "$AD" ] && L="$L/?ad=$(python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1],safe=""))' "$AD")"
   open "$L" 2>/dev/null || xdg-open "$L" 2>/dev/null || cmd.exe /c start "" "$L"
   ```
   - Text burned into the ad (a brand mark, a tagline, a price) is removed before the lab reads the ad: measure each text box on one full-size frame, run `ffmpeg -vf delogo=x=..:y=..:w=..:h=..` per box on a copy (audio copied), check one frame per box, and load that copy. The lab does not clean source text, so line drawings, storyboards and video otherwise carry the old brand; the same words come back as code overlays at the join.
     - Locked camera and text that appears partway through: take the clean plate from the ad itself. Find the first text frame by counting bright pixels in the text rows per frame, take the per-pixel median of about 25 frames before it, and copy only the text rows from that median into every frame that has text, limited to the lines on screen at that time so a hand near a later line is not cut.
     - When the camera moves (push-in, pan), the text box moves too: measure the box once per second, interpolate it per frame and inpaint only the dark text pixels inside it (OpenCV INPAINT_TELEA), then check every 6th frame. "Send the ad's own shot" passes the ad's set text and printed marks on its props (a logo on a box, a cup, a bag) to the video model even when the storyboard has none, so check each made part for it before the join. A mark that survives is removed in post on the made part (masked per frame, inpainted), never left for the merchant.
       - A mark printed on a prop that moves (a box lifted, a lid closed) is tracked by an edge of that prop found in every frame (the prop's lowest dark line, its top rim), and masked relative to that edge; a fixed region with a "dark row" test fails when another dark object (a watch band, a sleeve) passes through it. Check the mask is non-empty on every frame (log min/max mask pixels) before the join. Run OpenCV with `uvx --with opencv-python-headless --with numpy python -I <script>` (no install needed).
          - A mark on a prop that also scales with a push-in or pull-out changes size every frame: crop it from the frame where it is largest, find it per frame by multi-scale template matching (OpenCV `matchTemplate` over a scale range, keep the best score, check every score is high), mask only the dark text pixels inside the matched box, dilate, inpaint (TELEA), and check a strip of the box every ~60 frames before loading the copy.
       - Text that sits BEHIND a moving object (the object passes over the letters) takes no fixed delogo box and no whole-clip text mask: both erase the object. Build a clean background plate by inpainting the text on the last frame, then per frame replace with the plate only the darker-than-plate components that lie almost wholly inside the text box; a component that reaches outside the box is the object, keep it. Leave every frame before the text first shows untouched. Check one strip of the box region every 8 frames before loading the copy.
       - Removing an object from a plain or gradient backdrop: solve a smooth (Laplace) fill from the hole's border colours. Leave border pixels that belong to a neighbour object out of the solve (test them by colour), or that object's colour bleeds into the backdrop. When two removed things touch or nearly touch (a title above a cap), fill them as ONE mask. Check a strip of the filled plates alone, before anything is laid on top.
         - Ink printed on a coloured surface often carries the surface hue (dark olive on yellow), so a neutral-dark mask misses it. Measure the ink colour first, mask by the surface hue band inside the dilated text box (plus dark blobs wholly inside it) so an occluder of another hue is never touched, and fill from a clean plate scaled per frame to that frame's surface colour. Never inpaint whole letters: it smears dark ink into the fill.
     - Text on a surface that breaks or moves (glass, a sign that falls): follow the letters through the whole effect until no letter pixel is left, and check one frame every 0.1 s of that span on the clean copy and again on the made part.
   `?ad=` loads that ad as soon as the page opens (it survives the sign-in). A session that drives its own
   browser tab opens the same URL there instead.
4. **Drive the lab yourself**. Never hand the user a list of clicks. **Browser tool = browser-use**: the browser-use plugin's MCP tools (`browser_exec`, `browser_screenshot`).
   They drive whichever Chrome browser-use is attached to: often a separate agent Chrome window, not the one the
   user is looking at. So **in your first line say which window and tab** (the tab title starts with "Remix lab"),
   and bring that tab to the front (`activate_tab`) when the run starts so the user can watch; that is the one
   time to activate. Never Claude in Chrome, never a browser-use CLI, never install anything, never ask the user
   which tool. Open the lab with browser-use `new_tab(<?ad= URL>)`, then:
   1. wait until the ad has loaded ("Loaded: … s"); if the sign-in page shows, ask the user to sign in, then go on.
      Ad stuck (no "Loaded", the video never gets a first frame): the tab is in the background and the browser
      paused its media. Turn on focus emulation (CDP `Emulation.setFocusEmulationEnabled`) and reload the video;
      never bring the user's window to the front. Short checks (a few seconds each), never long wait loops;
      A CDN link that sends no CORS header (e.g. an Ad Library `fbcdn` mp4) fails "Couldn't read the video's frames":
      save the video file, reload the lab WITHOUT `?ad=` and upload the file (the old link stays bound otherwise). Results the page shows (sheets, videos) load through the lab Worker, never a direct browser fetch of a vendor CDN: without a CORS header the fetch fails with no error shown.
      - When the team lab already read this ad, it says "Using the reading you made earlier" / "Using the brief written earlier": read that brief (its plan section included) and edit only what this run changes; re-run the reading only when the brief does not fit this product.
        - The stored brief's § 9 (the remix plan) belongs to the run that wrote it and can name another product, even of the same merchant. Before step 3, rewrite § 9 for this run's product, then press "Work it out again" so the needs rows follow it.
   2. type the product name and its **real size**. **Never ask the user for anything you can look up**. Size, in this order: the label in the photo
      (ml, g, oz) → the user's own files (product notes, photos) → the Remix KB (product research for a known
      merchant) → the product's own listing or site (web search) → a stated estimate from a similar product. Say which source you used in one line and keep going.
      The only thing you may ask the user for is the sign-in;
   3. put the product photos into the photo box: every photo you have of it (front, side, top; up to 8), not only
      one. Files on disk: browser-use `upload_file('<selector>', '<path>')` on `#qPhoto` (it takes several). Otherwise build `File`s from
      Several products: each needs row in step 3 has its own file input (`.ndrop input[type=file]`). Set each row's photo there with browser-use `upload_file('.ndrop input[type=file]', '<path>')`, then read every row's "Have:" line (the first photo is offered to all product rows until each row gets its own). Re-query the node ids after each set; the list re-renders.
      their bytes (base64), wrap them in a `DataTransfer` and dispatch `drop` on `#qPick`. The thumbnail and file
      names appear when it worked. Brand, product, cast, look and never-list changes (flyer words, which hand holds it) go into the **Prompt** box: on template reels it is pre-filled with the panel's prompt, so edit
      that text in place; what the box says wins over the lab's own lines. The Prompt box reaches every storyboard picture, so a change about one scene goes in that scene's own words or its Redo note, never the Prompt box. Product photos are plain shots of the product only: never a finished ad frame, a competitor frame or a styled mock-up in a product row (the storyboard writer copies its composition); a look reference (box, sauce, colour) goes on its own item row, never on the main product;
      Send the base64 in chunks of about 30,000 characters per `js()` call, appended to a page variable, then decode once: one call over about 100k characters breaks the browser-use pipe (`BrokenPipeError`). The same holds for any file input (`#srcFile`, `#qPhoto`).
      - The photo box and need-row inputs accept a file only by its extension: save fetched inputs as `<name>.png` / `.jpg` (read the type with `file`) before upload; an extension-less file is refused with "Use PNG, JPG or WebP photos." and nothing else changes.
   4. press **Make the product sheet** (1 paid picture: front, three-quarter, side, back) and look at it: every side
      must look like the product (shape, label, colours), nothing from the photos' background. Wrong → press again.
      Make it refuses to start without a sheet;
   5. check fit: does this product belong in this ad's scenes? If not, say so and stop (`../remix-agent/references/review.md` § Fit: only templates the product fits);
   6. press **Check the plan (free)** and read the plan line: which parts are kept (free) and which are remade (paid
      seconds). Every Keep part must be free of the old product, including on props (flyers, posters, screens,
      clothes); if a kept part still shows it, stop and report it. Say the plan and cost in one line, then press
      **Make it**: the user asking for the remix is the go, no second confirmation;
      - Measure the ad's cuts with ffmpeg scdet before trusting the lab's scene count: the lab can read a hard cut as one continuous shot. When only some shots need the product, set "Use only from … to" to the shot that gets it, run the pipeline on that part, keep the product-free shots from the source, and join in code on the measured cut frame with the ad's own audio laid once (only the product seconds are paid, and the cut stays on the ad's frame).
   7. watch the progress line until the video shows ("Reading the prompt shown beside the ad… N s" has its own
      timer and is skipped after 90 s; a 480p part usually takes 5–8 min at Higgsfield, longer at 720p+ or when it
      is busy; tell the user that expected time once; the run carries on by itself, so never reload mid-run); look at frames across the result (product visible, real size,
      no panel, no pasted-in look) and tell the user what you see, good and bad. The lab has no frame tool: in
      `browser_exec`, seek the result `<video>` to 6–8 times spread over its length, `drawImage` each onto one canvas
      strip, `toDataURL('image/jpeg')`, save and look at it. Check the KEPT parts too: props in the background
      (flyers, posters, screens, packaging) must not still show the old product, and an ending poster must stay a poster;
      - A script that waits on the make keeps waiting while the progress line holds "Sending to Higgsfield" or "Higgsfield is making it"; the video is done when neither shows and the result `<video>` has a duration.
   8. save the MP4. **Download the MP4** is a `blob:` link: a click lands in the driven Chrome's own downloads folder,
      which your session may not be able to read. Instead, in `browser_exec`: `fetch(<the link's href>)` → `blob()` →
      `FileReader.readAsDataURL` → return the base64, decode it to a file in your scratchpad, and tell the user the
      path (a ~6 MB video passes fine). Then write the learnings note (`references/learnings.md`)
      and save it yourself with the lab's **Share learnings** box (title + text → Save).
      Storyboard pictures and video parts load from the vendor CDN: read the element's `src` (an https URL) and GET it from the session. A canvas export of CDN media fails as tainted; only `blob:` results (the joined MP4) go through `fetch` → `FileReader` in the page.
   browser-use not available in this session → say so in one line (the user enables the browser-use plugin) and
   guide click by click meanwhile.

## Who does what — users install nothing

"Users will not be installing local things" · "All the users of this remix lab … will not and should not need to
install anything locally." The lab page is the engine; a teammate's Claude session drives the page (step 4 of "When someone invokes this skill"):

| The lab page does (in their browser) | The user's Claude session does (by driving the page) | The user's session never does |
|---|---|---|
| load the ad (link or file), read it, crop, read the panel prompt, plan kept vs remade parts, cut and join (ffmpeg.wasm), every paid call (Cadra team key inside the lab's server), the MP4 download | open the lab (`?ad=`), search the Remix KB, fill the product, check fit, press Make it, watch, review the frames, download, write the learnings note | run ffmpeg or any local tool for the remix itself, call the Higgsfield MCP/API, use any Cadra key, vault or proxy, install anything (pip, brew, npm, env vars, keys) |

If a step seems to need something from the right-hand column, the lab is missing a feature: tell the user in one line
and report it (the lab owner). Never work around it on the user's machine. SKILL.md's pipeline and the stage references describe
what the lab and Ad Studio do inside; they are for builders, not steps for a user's session to run.
- The team page pays with one dev Cadra API key held as the Worker secret `CADRA_TEAM_KEY`. It has an expiry, listed in `_devtools/key-expiry-watch/keys.tsv` (a no-model check warns the chief 3 days before) and in its LIMITS.md row. Renew before it lapses: mint a new key as the dev agent account with explicit permissions (agents:read, agents:execute, tools:read, ai_function:run in the org that owns video_blueprint) and a dated expiry (cadra:credentials § Getting a Cadra API key), replace the Worker secret, vault it, then update keys.tsv and the LIMITS row. Own-key calls keep working when it lapses; team-key calls answer 401.
  - After a key renewal, prove it with the lab's free **Check the plan** on any ad: a permission gap shows there as "This key can't run …".

## The lab twin is a gate for our tests (temporary)

- Every test run (dev or prod) has a lab twin: the same source video file, product, photo and size, started at the same moment as the chat run. Tests are run by the prover session and the lead's subagents, not by builders. Some shifts ran no twins: check `twins/` before a proof line claims one. Notes go live in `twins/<run>/compare.md` (lab | chat | same? | what the chat missed). Proof lines cite the lab run id and its compare row. Rig setup: `references/tester-rigs.md`.

The lab is a gate only now, for testing.

Scope, and only for now: our own test attempts (team or agent proof runs on dev). Every such attempt runs with its lab twin, step by step. A test step is not passed, and the next paid test step does not start, until its lab twin step exists and is compared on output, skill rule, KB and screen. A twin that stops is a blocker, reported the same turn.

It never gates a merchant's run or any product code path.

## Rule 0: lab defaults are the product

The remix lab (v9.00) is the working prototype. **The team uses it at https://remix-lab.yobolabs.ai** (Yobo Connect
sign-in, no Cadra key field; how it is wired: lab manual → "Where it runs"). Never send the team the `/proto/…` link
or ask anyone to paste a key. Its defaults are the product defaults unless the owner said otherwise
and the quote is on file. A spec, story or "parity: Left" row that diverges from the lab is a BUG in the port: fix the
port to match the lab, never a silent default (that is how the ad's own music, per-shot line drawings and the
breakdown view all went missing). **It is never a question to the owner**. **Nothing is decided by
code**. What a remix does comes
from our written expertise: the principles (`HOW-REMIX-WORKS.md` §A), this skill, the lab manual and the owner's quoted
rules. Code, the lab page's code included, only carries that out. "The code does X" is never a reason for X. Where code
differs from the expertise, the code is the bug. Before filing any remix design ask, or re-filing one you inherited,
read the expertise. If it answers the question, apply it. Ask the owner only when the expertise is silent, or when someone
wants to change it. Lab manual: `remix-context` search "Remix lab — how it works"; team steps: search "Remix Lab — team how-to".

## Driving a web remix in a cmux pane

- Match lab buttons by a short stable prefix of their label (`startsWith('Put my')`), never the full text: labels change between steps, and a full-text match finds no button and the step stops with no output.

- A deep link lands on Main Chat. Stay in Main Chat.
- Enter in the textarea does not send. Click "Send message".
- A cold `next dev` routes take 20–120 s. Auth can time out and taps fail: retry the tap.
- Headless browser: the lab's ad preview loads only on a visible page. If `document.visibilityState` reads hidden and the step line stays "Wait for the ad to load.", send CDP `Page.bringToFront` and `Emulation.setFocusEmulationEnabled` (enabled true), then call `load()` on the preview `<video>`; it then shows "Loaded: … s".
  - Do both before the upload, not after. When the page then stays on "Finding the scenes" for more than 20 s, reload the page, do both again and upload again; `load()` does not free it. A wait loop prints the page's status line and ends after 30 s without a change. On step 2 the Next button opens only after "Read the ad" is pressed.

## Lab traps seen 2026-11-06 (fast-cut food montage, KB note 2026-11-06-fast-cut-food-montage-lab-misses-8544)
- Kling O3 without a reference video turns a multi-panel storyboard into a cut montage. For a one-shot scene use Kling O3 + video (Send the ad's own shot on) or Seedance; measure the part with scdet before the join.
- On a music-only ad the lab writes the song's lyrics as "Spoken: …" into the scene words: delete it (write "No one speaks; music only.") after every rebuild of the words and before any paid part.
- Changing a needs photo and walking forward from step 3 clears the approved storyboard (the redraw is paid). Settle the photos before the storyboard; to change only the video model or the ad's-own-shot switch after approval, set `#vmodel` and `input[name=useAd]` in place (change event) and stay on step 6.
- **A storyboard grid sent to the video model carries no panel labels.** Captions like "1 · 0.1 s" on the grid were
  drawn into the Seedance 2.5 video (top-left). Send the grid without labels, and the prompt says to ignore panel
  layout and to put no text on screen (text rule: `../remix-agent/SKILL.md` P5).
- Several products in one take: tick one storyboard panel per product (at its highlight) before the first draw and rename every photo distinctly (same-name photos merge). The ad's frames still leak its products' look; after 2 redraws, record the leak as a finding instead of a third draw. "Only my images" removes the storyboard, so never use it for a ready-ad test.
- One lab run per browser at a time. Parallel runs in one shared browser cross-write each other's tabs (all lab tabs share one origin): product name, photo, IG link and Prompt box land in the other run. Run them one after another, or give each its own browser.
- **Publish the lab only from the live page or the newest `remix-lab.vNNN.html`.** The working file `remix-lab.html` in
  the p130 spec folder went stale (v8.76 while v9.14 was live). Publishing from it would drop every later fix (v9.15
  label-free model grid, YMS-777). Copy the newest version over it before you edit, and keep an undo copy of the live
  prototype (`undo/prod-proto-<id>-before-vNNN.html`).
- **The cut detector misses fast warm-tone cuts:** about 20 hard cuts were read as 2 scenes. Check the scene count
  against the ad by eye before the plan; too few scenes = wrong plan. For a template ad, compare the measured cut list with the reading's scenes, and start a lab run only when they agree.
- **Keep the lab tab alive while it renders:** a hidden cmux tab reset the lab mid-render and lost the job ids. Use
  focus emulation (see Usage step 1), never reload during a run.
- A script that closes a lab dialog removes `.modal:not(#busy)` only. `#busy` is the lab's own progress box; without it every Make fails with "Cannot set properties of null" before anything is sent. After a failed Make with an empty `req`, read the page's request list for a run call: none there = nothing was submitted, and the one real press goes out under the same allocation.
- Step 6 quality "Final" sends 1080p on Seedance 2.5 and "Draft" sends 480p; the Fast Swap box's "Final (720p)" is a separate setting. Read the resolution in the Make confirm line first, then call the spend gate with that same resolution.
- A drawn picture that shows hands can be marked as a person (`personSheet`): the lab then drops it from the scene's picks and sends every such picture to every scene. Before Make, read each scene's "Sends to" line. When it lists "team member" or a hand role, set `personSheet = false` on those `__lab.picked` items, call `__lab.setCast('<role>', [])` for each hand role, pick the scene's pictures again, and read the line once more.
- **No status evals while the lab renders or joins.** A browser surface is reloaded when an eval waits too long on a busy page, and every in-page state is lost, including paid parts not yet saved to the run. Press Make or Make the MP4 with ONE eval, then poll the run row (`remix_lab_runs`: assets, final_key, status) in the database.
- **Recover a paid part the page lost from the video model's job status by its request id** (the lab's own status tool through `execute-direct`, then read the execution's output video link) and load it as the scene's "My own clip". Never re-render a part that already finished.
  - Keep the lab tab in front for the whole render: periodic `js()` reads do not stop the tab suspender, and a suspended page loses the job (recover it as above).
- A video file that will not load after an upload (readyState 0, no error): load it by https link instead, in a fresh tab. A stuck player stays stuck.
- Product rows with the same name merge into one product, so a meal photo (bowl, box) then appears in scenes meant for one item. Name rows distinctly, or draw a reference of that item alone with "Draw it" and pick it per scene.
- Back then Next resets every scene sheet and its words (picks persist): finish the lab's steps 3 and 4 before drawing any sheet.
- The Choose… buttons are not in scene order: check the picker's "SCENE n" title before ticking.
- In step 5 tick only the product in each scene's Choose…; a person drawn or uploaded for a role reaches the storyboard through the step 4 cast. Ticked in a scene too, the person is sent twice and is described as a product.
- Split or join scenes before drawing any storyboard: a split resets every scene's idea, words and storyboards, approved ones included. After any split, read each scene's step 6 words (SCENE CONTEXT, CAMERA, ACTION TIMING) and rewrite a block that is empty or holds another scene's beat before Make.
- A storyboard draw that fails in seconds with `HTTP 400: Bad Request` on Flare or Sunburst is a prompt over about 5,000 characters, not a bad picture: keep the step 3 "What should change?" box to one line (the Prompt box and Redo notes count too), then draw again. Read the length on the failed execution (`/cadra/api/v1/executions/<id>`, `input.context.parameters.prompt`) before switching model.
- On the storyboard path, step 3 has its own "What should change?" box (`#prompt`), separate from step 1's Prompt box (`#panelPrompt`). Fill it with the product change in the brief's words; Next stays blocked until it holds text.
  - That box (`#prompt`) also reaches every storyboard picture: name only the product swap there. A new person goes through the needs row and step 4 cast, never this box; named there, the person is drawn into product-only shots.
- Scenes step, "Put my <product> in the storyboard": its confirm row has its own picture-model select, which can default to Nano Banana. Set it to the model step 3 chose (Flare) and read the confirm line before pressing Yes; Nano Banana loses the sheet's shape.
  - After the swap, compare the product's label with the merchant's photo panel by panel: the swap can carry the old product's printed art (patterns, flowers, colour bands) onto the new label. Redo once with a note that describes the label as it is (colour, logo position, what is not on it); never pass a storyboard with a foreign label, since the video copies it.
  - Nano Banana Pro scene pictures come back square (2048) for a tall ad: crop 9:16 around the product before use. Where text was inpainted out of the input, the redraw can keep a faint smear: rebuild that band from the clean rows above and below before the join.
Scenes step, before the first storyboard draw: read each scene's words. A trailing `On-screen text: …` or `Spoken: …` on an ad with no speech (often a song lyric the reading heard) asks the models for drawn text and a voice; replace it with "No on-screen text and no speech." Text comes back as an overlay at Finish.
- Paid buttons ask Yes/Cancel while step 3 "Paid steps" is on "Ask me before each paid step" (the default): a driven run either selects "Go ahead" in step 3 (a make job: the merchant's Submit tap was the go) or clicks Yes after each paid button, and reads the row's model and cost before it does.
- Scenes step: the storyboard sheet is a fixed grid (a 9-moment scene draws on 3x4). The lab does not pad the moments, so the picture model repeats panels out of order in the spare cells, or leaves them blank when told not to. Before "Put my <product> in the storyboard", add in-between panel times inside the shot with the "time s" box until the ticked count equals the grid's cell count, press "Redraw storyboard (free)", then draw (`../remix-agent/references/storyboard.md`: no empty grid cell).
  - Read which panels the lab ticked before the first draw: a default that fills the grid with near-identical hold frames and leaves fast action beats (launch, impact, ignition) unticked under-draws the hook. Re-tick so every action beat has a panel and a hold keeps two or three, the count still equal to the grid's cells, then Redraw storyboard (free).
  - Set panel ticks from a script by setting `checked` and dispatching input and change events on each box, then press Redraw storyboard (free) and read the "N of M ticked" line and the grid picture: a click on the label can leave the old ticks in place.
- Worn product (watch, jewellery, clothes): the scene words and storyboard note name the wearer as a life-size figure and the product small at true size on the body part; otherwise the picture model draws the product as the figure. In step 6 read the Make words before Make: ACTION TIMING must carry every beat line (it can arrive with place and cast only), and the product reference line must say where it is worn, not that it "replaces the ad's main subject" (`../../remix-agent/references/storyboard.md`). When the product carries its own print, replace the words' "plain clothes" line with one that keeps the product's print exactly as in its photo and allows no other logos; the default line tells the model to blank the product.
- "Cut the ad (free)" re-encodes the trimmed ad in the browser, often far larger than the source; over 14 MB the reading refuses ("Reading takes videos up to 14 MB"). To use only part of an ad, trim it with ffmpeg (`trim=end_frame=<cut frame>`, crf about 23, audio copied or aac) and load that file with the "Use only from … to" boxes empty.
- Make says "<model> is not reachable with this key" for every model: read `#keyStatus`. A Cadra 5xx there (524, 502) is a failed key check, not a key without access: fire the key check again (`change` event on `#key`), wait for "The video tools are ready", then Make with the model the brief names. Never switch to another model on that message alone.
- Before Make, read each `@ImageN` line of the words. A photo of the same product (a pair, a second angle) bound as `PROP` becomes a second object in the video: rewrite that line to "the same <product> as @Image2; the ad shows it <N> time(s)" with the count from the storyboard.
  - Step 4 (Character), when she keeps her own photos and draws no sheet: the forward button reads "Skip · use my photos", not "Next" (no "Next" shows until a sheet exists).
  - A new person (her need answer "AI makes it") needs a picture first: draw it with step 3's "Draw a reference picture", then pick it in step 4 for the role. The Make words then bind it twice (as a PROP and as the PERSON): rewrite the PROP line to "the same person as @ImageN, one person only", or the video gets a second person.
  - Read the @Image2 PRODUCT line and the PRODUCT rule in the words too: the lab can name the wrong replaced object (a set prop instead of the ad's product) and count a plate of several items as one item. Rewrite both to name what she replaces and the plate as it is. A product of several parts (a dish cut in half, a plate with a side cup) gets both lines naming every part and saying none falls off: the words assume one whole object that never splits. A product the action cuts or breaks (a knife slice, a bite, a pour) gets a PRODUCT rule that it splits only where the action splits it, into the storyboard's number of pieces.
- A make-job session that needs a picture of the local job page takes it with the browser-use CLI on its own Agent Chrome slot. Headless Chrome `--screenshot` can hang on that page; the job page's `{"status":"serving"}` line is the open proof, and a missing screenshot never holds the verdict.
- Scripted edits in a scene card select each textarea by what it is, never by index: the Redo note by its placeholder ("What's wrong, what to change"), the beat words by their content (they start with the first beat time). Opening Redo inserts the note box before the beats box, so an index read before Redo points at the note after it.
  - In step 3 the photo names (placeholder "What is it?") and the answers (placeholder "Your answer") are text boxes with no id: select each by its placeholder. A loop over all boxes without an id renames the photos and breaks the needs rows; type the names back and pick each row again.
- Make step: read the scene's Length select and the Make button's seconds before pressing Make; they can disagree (select 4 s, button 6 s). Set the select to the seconds the spend gate was called with, then press Make.
- Make step, an ad where more of the product enters the shot (a wall, a pile, a crowd of the product): the Make words' core rules say the product never duplicates and the product count stays the same. Before Make, rewrite the PRODUCT line (the hero stays identical; the extra ones look like the same product) and the OBJECT PERMANENCE line (the only new objects are the products that visibly enter, at the storyboard's time), so the words match the storyboard.
  - An ad whose set already holds many of the same product (a heap, a shelf, a pile that stays still) gets one line in the Make words beside the PRODUCT rule: the heap is a still prop of the same product, its count never changes, and the product is the one item the action picks out of it.
- Make step, a scene with several picked images (product plus a prop or person): read ACTIVE REFERENCES in the Make words before Make. The lab folds every picked image's name into the PRODUCT line and writes the person line as a full person with a face. Rewrite each @Image line to its own image and role (storyboard, product, prop, person), keep "replaces the ad's main subject" on the product only, and say what of a person is seen (a hand and sleeve, no face) when that is all the shot shows.
  - A service ad has no product: the lab still binds the first picked picture as PRODUCT and calls every cast member the ad's main person. Before Make, rewrite each @Image line to one named person with their place in the frame, drop the PRODUCT line and rule, and state the exact number of people.
- Make step, one continuous shot whose camera moves after the first beat: the CAMERA block can hold only the first beat's camera ("static, never moves") for the whole shot. Before Make, rewrite CAMERA as one line per beat time (still, tilt, push-in), matching the storyboard panels, so the core rule that the camera obeys the words does not freeze the later moves.
- Make step with "Send the ad's own shot" on: the video keeps the ad object's pose and proportions (standing, lying, facing) over the storyboard's. When the product's natural pose differs from the ad object's, choose before the storyboard: keep the ad's pose in the storyboard (no Redo spend), or turn the ad shot off and let the storyboard set the pose.
  - The video also copies the ad's effects (how glass breaks, smoke, a pause before a fall, text on moving pieces), not only the figure's motion. When the brief wants a different effect, change it in the motion video before Make, or fix the part in code after; words alone do not override it.
  - Every scene, static shots too: the Make words can garble the beat lines (a beat time loses its leading digit, "same; N" fragments) and, on a static one-beat shot, write "the camera moves smoothly between these" into CAMERA. Before Make, read SCENE CONTEXT, CAMERA and ACTION TIMING and rewrite any garbled line from the scene's beat words: one line per beat with its full time span, and a static shot's CAMERA saying the camera never moves. Also drop stray fragments (a lone number, a line that starts with a pipe or dot) and write beat times relative to the part.
  - An ad whose hook is a transformation (a print turns real, an outfit changes) is forbidden by the core rules (object permanence). Before Make, add one line under the core rules that names that one change, when it happens, and that nothing else appears or vanishes.
  - An ad with no speech: the Make words' voices line still says the voices speak exactly the lines. Before Make, replace it with "Sound: <the action's own sounds> only; no music, no voice" (the ad's music is laid at the join).
  - An ad the lab read as one scene while scdet finds hard cuts: before Make, rewrite SCENE CONTEXT, CAMERA and ACTION TIMING as one SHOT line per measured shot, each ending "HARD CUT at <t> s", and delete "one unbroken take / never cuts / no cuts". Otherwise the core rule that the camera obeys the words tells the model to drop the ad's cuts; with the cuts written, the part cuts near each one and the join places each piece on the ad's cut frame.
- Storyboard Redo replaces the scene's picture; earlier versions are not listed. Save each version's https src when it lands. To approve an earlier one, set the scene's storyboard state (`__lab.scenes[<i>].sw.url` and `.req` from that draw) in one eval, press Approve, and check the shown picture.
  - New set, new cast, one calm action per shot: draw each cast member and the empty room first, then each shot with "Draw a reference picture" and all of them ticked (who is where, what the hands do, the exact number of people, which part of the frame stays empty for words). Upload it by the attachment route and set it as the scene's `sw`; the words then call @Image1 the first frame, not a panel sheet. No ad frame goes in, so nothing of the old place leaks.
  - When each version has some right panels and a wrong order in others, do not redraw again: crop the best panel per beat from the saved versions, align the subject's height inside each row, and paste them into one label-free grid. Upload it from the lab page through its own attachment route (`/cadra/api/v1/attachments/upload-url`, PUT, `/confirm`, then GET with `includeDownloadUrl=true`), and set `__lab.scenes[<i>].sw = {state:'done', ok:true, url:<downloadUrl>, att:<attachmentUuid>}`; the Approve button does not mark a sheet set this way. Press Back, then Next, so the Make words are rebuilt for it, and only then edit the words.
- A storyboard that keeps an extra product piece in a few panels after one Redo (her photo shows the product in parts): stop redrawing. Approve the best version and write in the Make words' PRODUCT line the exact piece count, where each piece is at 0 s, and "panels <n>-<m> of @Image1 wrongly show an extra piece: ignore it". The video model follows the words; check the part's frames for the count.
- A scene's storyboard picture can carry another scene's set in its first panels (more panels than the scene's ticked moments). Before Approve, count its panels against "N of N ticked" and check every panel shows this scene's place; on a miss, Redo with a note that names the panel count, "this scene only" and the other scene's set to leave out.
- To see what Make will really send, for free (a script start, or a storyboard set by script: the step 6 text can describe another picture): call spend first, wrap `window.fetch` so that a POST whose body holds `image_urls` is logged and rejected, press Make and Yes, and read the logged prompt, picture links, length and size. Compare each link's file name with the approved pictures. Then take the wrap out, close the box and press once more under the same allocation: nothing was sent the first time.
- Before Make, read the Make words' @Image2 line: it names the ad's own product as the thing replaced, never a prop or set piece it sits on or in. Fix it in the words box; a wrong replaced object makes the video swap the prop.
- A worn product (lingerie, swimwear, any garment on a body) goes into the product row as a product-only cut-out from her photo: mask the garment by its own colour, drop skin-toned parts, and set skin seen through sheer fabric to light grey. A photo that shows the body gets the storyboard picture refused as unsafe content on every picture model.
  Also when the ad shows the garment printed or displayed (a poster, a sign, a screen): an on-model photo puts the model's body into the print. Make the cut-out before the first storyboard and name the print as the garment alone, no body.
- A product photo that shows a whole shop counter or shelf (each product a few dozen pixels wide): cut each product you will use out on white, enlarge it, and put each on its own need row. Then use step 3's "Draw a reference picture" once with all cut-outs ticked; the words name each product left to right and say to keep its shape, colours and pattern and only make it sharp. Compare the result with the photo before you use it.
- "Draw a reference picture" needs no ad and no reading: on a freshly opened lab fill the name and the description, then Draw it. Its shape follows step 6's aspect select. Use it when the ad is built in code and only one picture is needed. A make job calls the spend gate (`storyboard_image`) before the click and marks it submitted after.
  - The step buttons stay disabled without a reading. From a script: add the photos with `upload_file('#files', <path>)`, hide the other `section.screen` elements and show the one that holds `#refBox`, tick the photos in the `#refPick` dialog, set `#picModel`, `#aspect`, `#refName` and `#refDesc` (input and change events), then click `#refGo`. The lab renames the photos: read their names in the dialog and use those in the words. The finished picture is a `blob:` image on the page; read it through `fetch` and `FileReader`.
- A part whose "Check again" answers 404 or vendor_unavailable failed in the status poll, not the submit: the vendor holds its request id and may still render and bill it. Save each request id shown under the part, send them to the remix lead, and retry only after one free Check again passes on any part; each retry is another billed submit.
  - A storyboard that repeats the action (an entrance drawn twice) is the same fault. The Redo note says "EXACTLY <N> panels in a <cols>x<rows> grid, one single pass in time order", then one line per panel with what it shows.
- A storyboard draw that ends "The run failed: [vendor_unavailable] …" drew no picture (unlike a part poll failure, nothing renders later). Retry the same scene once after about a minute; on a make job, call spend again with a new takeId before the retry, since the failed allocation already reads submitted. A second failure is a vendor fact for the remix lead, not a reason to switch picture model.
- Eval rigs: probe every arm's key with one minimal request before the run (a credit refusal means a top-up ask, not a model result). The eval Higgsfield vault key is a different account from prod's Cadra Higgsfield tool: an out-of-credit eval key says nothing about prod renders (read prod Cadra executions for that).
  - A model eval compares finished ads: every arm's picture goes through the prod overlay step (text layers and logo stamp) at the same resolution, shown beside its bare picture. A raw picture beside a finished prod ad reads as the model dropping words and logo.
- The make words copy the ad's whole-ad LIGHTING line into every scene. When scenes have different light, rewrite that line in each scene's words to that scene's light only, before Make.
  - On a new-set run, grep the make words for the source ad's place, cast and clothing words before Make: the LOOK, LIGHTING · SOUND · STYLE and VOICES lines are built from the reading, not the rewritten brief. Replace each with the new set and cast.
- "Whole ad" make mode still makes one video per scene on an ad with hard cuts (2 scenes = 2 videos of at least 4 s each). A job session plans one record unit per scene before the video_part spend; the ad's cut then lands exactly on the join.
  - A voiced ad (measured speech) runs Make in Whole-ad mode, and Whole-ad does not take a kept clip: set every scene to Moving before Make. To keep a product-free shot, set "Use only from … to" to the product shot before Next, so Whole-ad makes only that shot; keep the other shot in the join in code on its measured cut frame. The record has one unit per shot: the kept shot's unit takes the ad slice as a clip with `addTake{tool: "ffmpeg", model: "code"}`.
- Check the plan answers "Not a swap" for a product seen only in a reflection (mirror, window): take the storyboard path (Next) and use one "Put my <product> in the storyboard" picture from the ad's real frames, so the mirror, light and angle stay the ad's.
  - After "Use this idea" on the scene purpose check, the scene's beats become the idea's single product moment. Before "Put my <product> in the storyboard", write the ad's whole beat order into the scene's beat words (what each time span shows, product only from its own beat), then Update the words; otherwise the storyboard draws the product in every panel and the Make words start it at 0 s, and the hook is lost.
- A food photo shot on a plate: Flare copies the plate into the storyboard instead of the ad's serving piece (board, tray, box). When the ad's piece must stay, write it in the scene words and the Redo note ("straight on the ad's wooden board, no plate").
- Split-screen ad (several panels stacked in one frame): measure each panel's rows and appear frame, crop the panel that shows the product into its own clip (labels removed first) and run the lab on that clip only. Keep the product-free panels from the cleaned ad, then rebuild the full frame in code: the made part cropped back to the panel's ratio and overlaid at the panel's rows and frames, panel labels drawn as overlays, the ad's audio laid once. Only the product panel's seconds are paid, and every panel reveal stays on the ad's frame.
  - When every panel shows the product, build one reference clip in code with each panel cropped to 16:9 as its own shot (labels removed), in story order, and load that into the lab: still panels come back as pictures, only moving panels are paid videos. Rebuild the frame in code at the ad's panel rows and appear frames.
- A short clip read as two scenes with a last fraction-of-a-second "logo bumper" scene: check scdet on those frames; no hard cut → press Join with the next scene in step 5 before any storyboard, so one continuous shot stays one video.
- A text-cleaned re-encode can lose a hard cut in the lab reader: compare its scene count with scdet on the original. After splitting a cut back, rewrite the words of every scene from that cut on from its own frame: they come from the merged reading and describe the neighbouring shot.
- A storyboard whose beats land earlier or later than the ad's: the Redo note names each phase by its panel numbers and seconds (from the panel list under "More"), e.g. "panels 1-4 (0.1-1.2 s) still covered; panels 5-8 (1.5-2.6 s) revealing; clear from panel 9", plus "keep everything else". The video follows the panels' timing, so fix it here before Make.
- Redo starts from the scene's last picture, so an element the note forbids (an extra person, a prop) can survive it. When a picture holds something that must go, press "Don't use it", fix the words, then "Put my <product> in this photo" for a fresh draw from the ad's frame.
- A still scene's "Put my product in this photo" paints the whole product in and ignores the scene's words. For a state of the product the photo does not show (empty, finished, closed), draw it with step 3's "Draw a reference picture" (tick her photo, describe the state, the set and the angle) and pick it in the scene with Choose….
- The step 3 drop box adds an item that every needs row is offered and that step 6 sends to the video model as one more Image. Drop only pictures meant for the video; remove any other item (its ×) and read step 6's "Sends to" line before Make.
- "Put my product in the storyboard" on a scene card is the optional real-frame swap: the product takes the old subject's place and size in the ad's own frames, and every scene gets it (Choose… offers no "no product"). With a new set, a product much smaller than the old subject, or a scene with no product, make the storyboards from step 6 "Make the missing storyboards" instead, and approve them on the Scenes step.
  - The ad's object has two parts (a cap above a covered body) and the product is one piece: write in the Redo note, before the panel list, that the product is the whole body and as wide as its cover, which part of it shows before the reveal, its width to height, and the count of each layer or part. Otherwise the first draw puts the whole product in the place of the upper part.
  - A product whose outline differs from the ad's product (a short block in place of a long tube), on a static-camera shot: before loading the ad, warp a copy of it so the old outline becomes the new one, taken from the merchant's photo. Measure the old outline's corners on a clear frame, map them to the target shape at the same centre and tilt, hold the frame border still, and apply one fixed smooth warp (thin-plate spline) to every frame, audio copied. Check four frames, then load that copy. A Redo note alone keeps the old outline. Lay the ad's audio and measure cuts from the original ad, never from the copy.

- A picture added through the general "Drop anything here" box is matched into the product row, so a styled or posed reference (the product in a hand, a look) becomes a product photo. Add those with "Draw a reference picture", and read every row's "Have:" line after an upload.
- Going back from step 5 (Scenes) to step 3 or earlier and forward again drops every storyboard, approved ones too, and resets each scene's words; scene splits and joins survive. Draw every reference picture and set every need in step 3 before the first storyboard; if you must go back, save the approved storyboards' words and redo notes to files first.
- A scene's "Only my images" removes that scene's storyboard, so a make job loses its storyboard contract. Fix an old product leaking from the ad's frames with a reference picture and redo notes instead.
- In a headless Agent Chrome slot, call `activate_tab` on the lab tab before every long wait (storyboard draws, video makes): polling alone does not stop the tab suspender, and the lab saves a run's plan only from Make onward, so a suspended tab loses every unsaved pick, word and storyboard.
- The Make length can round up from the container duration (a longer audio track). Read the video stream's frame count with ffprobe; when frames/fps is a whole second, set Length to that and call spend with the same seconds.
- Real-frame swap on a scene whose product appears only after a prop action (a pin, a knife, a key) can put the product in the hand in place of the prop. Read every pre-reveal panel; on a miss, Redo with one line per panel range: "panels <a>-<b>: NO <product>; the hand holds the <prop> exactly as in the ad", then the reveal panels, and "one <product>, never held".
- A product photo that is a sheet of many small pictures (several items, people, frames of one clip): open it before step 1, pick the ONE picture that shows the product best for this ad's action, crop it out, enlarge it and use only the crop. The whole sheet is a grid and brings other items and people into the storyboard. Name the picture you used in the verdict's done line.
- A hand-gesture ad moving to a new place: before the lab reads it, build its motion clip in code. Paint out the words and logos, cut the hand out per frame, lay it at the wanted size on the new scene picture (drawn once with the product, once without the person), and load that clip as the ad with "Keep the ad's own set". Correct the brief's look line after the reading: it can call the composite an animated collage. In the redo note, say per panel range what the hand does and that the product is "never held, never touched".

## The lab keeps every video (v9.17–v9.18)

Every video made with remix is stored in context.
- **The run record starts when the ad loads**, not at the first paid output (v9.12 "no empty runs" is replaced). The
  ORIGINAL ad is copied to our S3 at load (`saveSource` → `remix-lab/<org>/<run>/source.mp4`, `source.key` on the run):
  an uploaded file directly, a link through the same URL the preview plays (Instagram links expire). Paid outputs
  (`saveAsset`) and the final (`saveFinal`, on join) were already saved as they land.
- **A failed save is ONE line on the page, never a block** (default open).
- **The prototype page on `*.pages.yobolabs.ai` saves nothing** and says so with a link to the team lab. Never answer
  CORS with credentials for `*.pages.yobolabs.ai`: any author's prototype JS runs there, and the sessionless origin is
  the tenant boundary.
- **Own Cadra key on the team page:** optional field, held in a page variable only (never localStorage, the store, the
  snapshot or logs). The page sends it as `X-Lab-Own-Key`; the Worker uses it instead of the team key for that call and
  logs only `paid: own|team`. The snapshot records `paidBy`.
- **Test runs:** mark them (`config.test: true`, status `failed`, title `test: …`) through the store PATCH. Never delete.
- **Where every video is listed:** `_context/slides/_specs/p131-remix-in-ad-studio/videos/INDEX.md`, rebuilt daily by
  `_devtools/remix-video-index/build.py` (read-only, prod + dev; keys not links; lost originals named by run id).
  Get a file through the back-office page in the row, or presign the S3 key.
- **Reuse a past run's outputs** (a model test, a re-make): "Your saved runs" (`#runsBtn`), then Show on a row lists that run's saved outputs (pictures, storyboards, parts) as presigned links valid one hour; download them at once. The source ad is not in that list: presign the run's `source.key`.
- **Backfill a link-only original free first:** `yt-dlp` the post link, then store it through the lab store
  (`upload-url` → PUT → PATCH `source.key`). Apify only after asking.

## Upload to template: the path

- Load the file with browser-use `upload_file('#srcFile', '<path>')`. The run id is in localStorage `remixLab.run.file:<name>:<size>`; the source is stored at load (`source.key`).
- Back office `app.yobolabs.ai/backoffice/remix-lab/<runId>` → Save as template. Save reads the stored copy through yobo (house org), then builds the breakdown and the draft template.

## Proof runs are fresh

Before a dev proof, query `remix_runs` for open runs on the ready ad and pick one with no run yet, so "Use" creates a run after the deploy. A reused run carries needs, asks and pins written by the old code and proves nothing about the fix. Record the run's `created_at` next to the deploy time in the proof line.
