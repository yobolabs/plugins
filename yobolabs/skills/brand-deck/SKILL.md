---
name: brand-deck
description: One link in, finished client deck out. Give an Instagram link or a website link for any business and this runs the whole job without questions - client folder, social audit, competitor check, 3-week content plan, 9 images + 3 videos (hard cap USD 10), a Yobo Slides deck in the brand's colours, published on deck.pages.yobolabs.ai, and a short report. Use when someone says "/brand-deck <link>", "make the deck for <brand>", "audit and plan page for <link>", or pastes a business link and asks for the page, the slide or the pack.
---

# /brand-deck <instagram or website link>

One link in. Out comes:
1. a client folder with what we know about the business,
2. a social audit (Instagram, TikTok, Google Maps, Yelp, ads),
3. a check against 5 to 8 real competitors,
4. a 3-week plan: 12 posts = 9 images + 3 videos,
5. the 12 finished assets, made from the brand's real photos,
6. a live deck at `https://deck.pages.yobolabs.ai/proto/<slug>` with Like / Dislike votes.

The design is the approved Indian Tapas deck. The worked example is `example/the-indian-tapas/` (brand.json, audit.json, plan.json). Read those three files first: they are the format.

All paths below are relative to this skill's folder. `<run>` means the run folder that `init.py` prints.

## Before the first run on a machine

One venv holds everything the scripts import. Build or reuse it (a no-op when ready; run it again at the top of any shell call that has lost `BD_PY`):
```bash
BD_PY="$(bash scripts/bootstrap.sh)"     # prints the venv python path (default ~/.cache/brand-deck/venv, or $BRAND_DECK_VENV)
"$BD_PY" scripts/config.py
```
Every command below is written with `"$BD_PY"`. Never run a script with bare `python` (it can be Python 2) and never use bare `pip`: both can hit the wrong interpreter or an externally managed one. If `bootstrap.sh` fails, say what it printed in the report and stop (rule 4 under "When to stop").

It shows the work folder, the client folder and which keys are set (never their values). Anything `MISSING`: stop and tell the person to follow `README.md`. Do not ask them to paste a key into the chat; keys go in the `.env` file.

What this skill needs from the agent platform it runs on:
- **Shell + `python3` 3.10+** (`scripts/bootstrap.sh` makes the venv and installs `requirements.txt` into it), and `ffmpeg` on the path (videos only).
- **Image and video generation.** Written for the Higgsfield connector (GPT Image 2.6 for images, MAGI-2 for clips). If Higgsfield is not connected, use whatever image tool the platform has, with the same method in step 6. With no image tool at all: use the brand's real photos with the headline set in type, make no videos, and say so in the report. Frames from the brand's own Reels count as real photos (`videoUrl` in the audit's `ig_raw.json`; one ffmpeg frame per eighth of the clip); pick frames with no burned-in text, or crop it away with `--ay`. Before `typeset.py`, crop the brand's own printed text (poster title, caption band, name tag) off the full-size original: typeset.py darkens only the lower part, so text at the top stays visible beside the new headline.
- **A browser tool** to look at the built page (step 7). With none, rely on `deck.py`'s own checks and say the visual check was skipped.
- **Web search / fetch** for the competitor and calendar research.

## Job mode (an outreach job session)

When `BRAND_DECK_PROXY_BASE` and `BRAND_DECK_JOB_CRED_FILE` are both set, the skill runs inside a yobo outreach job and holds no keys. `"$BD_PY" scripts/config.py` says "job mode". Then:
- Slides upload and publish (`publish.py`) and Apify (`run_audit.py`) call the yobo job-credential proxy with the job credential. Nothing else changes.
- Higgsfield is not connected. Every image and video goes through `"$BD_PY" scripts/gen.py <run> image|video <id> --prompt-file F ...` (see its header), which runs ledger `can`, the yobo spend step, the generation and ledger `add`, in that order.
- Every paid call asks the same check first (`spend.py`, `gate()`): `gen.py` for each image and video, and `run_audit.py` for the audit collect (it asks the audit take itself; asking first with `"$BD_PY" scripts/spend.py <run> audit 1.7 "social audit"` is harmless, the same take is charged once).
- A spend refusal is a fact for the report and a stop for that one take. `gen.py` exits 1 and `run_audit.py` exits 3 without any paid call, each printing one `SPEND REFUSED` line (take and reason, also in `<run>/spend-facts.jsonl`). The deck goes on with what needs no paid call. Never run a paid step by hand after a refusal.
- Audit refused (unfunded job): read Instagram and Google Maps for free, signed out: `references/unfunded-free-read.md`.
- Hosts can be set with `BRAND_DECK_SLIDES_BASE`, `BRAND_DECK_LIVE_BASE`, `BRAND_DECK_APIFY_BASE` (defaults are today's hosts). See `scripts/seams.py`.
- **Videos: make the 3 videos (step 6.6) through the proxy.** It renders the clip (MAGI-2) and hosts the mp4 on a public https link. Per video:
  1. the 9:16 start still: `"$BD_PY" scripts/gen.py <run> image v1-still --prompt-file F --aspect 9:16 --ref <photo url> ...`, then `finish.py image` with the logo as usual (a 9:16 still stays 1080x1920). `publish.upload()` the finished still: its link is `--start`. Logo against a push-in, sound on the clip, a clip that does not play: `references/audit-notes.md` § Clips.
  2. the clip: `"$BD_PY" scripts/gen.py <run> video v1 --prompt-file F --start <https still link> --duration 5`. It runs the ledger and the spend step, then polls until the mp4 is ready (each poll can take a minute; a clip takes 2 to 8 minutes, so work on other steps meanwhile) and saves `<run>/gen/raw/v1.mp4`.
  3. host: put the `result url v1:` link gen.py prints in `brand.json` `assets` for the video key (yobo already hosts it; do not run step 6.7's Higgsfield upload). Make the poster with `"$BD_PY" scripts/finish.py poster <run>/gen/raw/v1.mp4 <run>/gen/v1.jpg`.
  Only a refused or failed clip (gen.py exits with the reason) falls back to its poster image as the asset; say which and why in the report.
  deck.py counts only `.mp4` assets as Reels, so a poster-still Reel slot shows as an image: start that post's title with `Reel:` so the plan still reads 9 images + 3 Reels, and say in the report the Reels are stills.
- **Slug: the merchant's, from the job inputs.** `init.py` and `publish.py` read `<job dir>/outreach-inputs.json` (or `BRAND_DECK_INPUTS_FILE`): the slug is `inputs.slug`, else the slugified merchant name. Write that same value as `brand.json` `slug`; `publish.py` refuses any other (a `-2` suffix is allowed). Never a contact's or person's name. `--name` is the merchant (business) name.

## Ground rules

- **No questions.** Decide, go on, and list every assumption in the final report. Stop only for the cases under "When to stop".
- **Running this command is the approval** to publish the deck page and to spend up to USD 10 on generation for this one brand. It does not cover sending anything to the customer, posting in Slack, or changing any other system.
- **Spend cap: 9 images + 3 videos per run, never more than USD 10.** `ledger.py` enforces it: `can` before every generation, `add` right after. If `can` says STOP, do not generate; finish with what exists.
- **Real products.** Every image starts from the brand's real photos (Instagram or website). The real logo is pasted on after generation, never drawn by the model. No invented dishes, products, people, prices, offers, addresses or opening hours.
- **Words.** Plain language, short sentences. No em or en dashes anywhere (the build stops on them). Say "repeat customers", not "returning". Yobo drafts, the customer posts: never write that Yobo posts or schedules for them.
- **Language.** Write the deck in the language the brand posts in. An Indonesian brand that posts in Indonesian gets an Indonesian deck, in natural everyday Indonesian.
- **Customer-facing page.** No internal notes, credits, costs, "to confirm" lines, creation dates or team signatures on the deck.
- **Secrets.** Keys live in `.env` or the environment. Scripts read them. Never print, paste or log them.
- **Links.** Only a `deck.pages.yobolabs.ai` link may go to a customer. Never a link on another pages site.
- Facts in the client files carry a source tag: `[Web: url]`, `[BQ]`, `[Chat]`, `[Inferred]`. Unknown stays "Unknown".

## Steps

Keep a task list as you go. Run independent research in parallel.

### 1. Identify the business
From the link, find: brand name, Instagram handle, website, city and country, what they sell, category. An Instagram link gives the handle; open the profile for the name, bio and site. A website link: fetch it and find the Instagram link in the header or footer.
- Market: `ID`, `US` or `Other`. Category: `F&B`, `Beauty & Clinic`, `Health & Wellness`, `Apparel`, `Services` or `Other`.
- Status: `Paid User` or `MQL` only if an existing client folder or your data says so, else `Prospect`.
- An existing client folder names a different handle than the brand's own site: trust the site, and note the change in `05_Creatives_Assets.md`.

### 2. Folders
```bash
"$BD_PY" scripts/init.py --name "<Brand>" --ig <handle> --site <site> --market US --category "F&B" --status Prospect
```
It prints the run folder, the client folder and the audit root. An existing client folder is reused and nothing in it is overwritten. If one exists, read its files first: they hold what we already know.

### 3. Audit
Write a one-row `<run>/brands.csv` (columns as in `scripts/audit/brands.example.csv`; `maps` is the place name plus city, `yelp` the Yelp page link when there is one), then:
```bash
"$BD_PY" scripts/run_audit.py <run>      # Instagram, TikTok, ads, Maps, Yelp + score + phone cards (about USD 0.10 of Apify)
```
It prints the audit folder. Check the Maps match is the right place. Open `story.json` there; if it lists `todo` stats, fill them from the reviews in the raw files and run `"$BD_PY" scripts/run_audit.py <run> --visual` again.
- **Fewer than three phone cards** (no Yelp, no TikTok, common in Indonesia): build the third panel from what you can read, for example the booking or ordering path: is there a link in bio, do captions ask for a booking, how fast is the reply promise. Use a screenshot of their own latest post as its image.
  - Job mode, Maps and Yelp skipped on a proxy 524 or 502: re-run only those once with `"$BD_PY" scripts/audit/local_collect.py <run>/brands.csv --out <audit root>`. Still failing: build the third panel as above from the brand's best post and list Maps and Yelp as not verified in the report.
  - Job mode with Maps and Yelp not collected (refused or failed take): read the Google Maps place page in a headless browser for the star rating, website and hours rows only (it shows no review count). Do not try Yelp or Google search: both answer bots with a wall (403, blank page, captcha). With no competitor number readable, leave the diagnostic and market numbers out and list them as not verified.
- **Online-only brand (no shop to visit)**: in `brands.csv` write `none` in the `maps` column so no place or Yelp lookup runs, and `website` in `sell_dest` (the allowed values are `website`, a marketplace name, or delivery apps such as `gofood;grabfood`). Its three panels are Instagram, TikTok, and the shop: product page rating, review count, price, offer. Build the shop phone image from the real product page.
- **Logo is an SVG or only on the pack**: take the wordmark from the site header or favicon, make it a transparent PNG, and check it reads on a dark page.
  SVG to PNG: `magick -background none -density 400 <run>/photos/logo.svg -trim <run>/photos/logo.png` with absolute paths and no `PNG32:` prefix (the venv has no cairosvg); check alpha with `magick identify -format '%[channels]'`.
- Crop the 9 current posts to a centred square before shrinking; Reel covers come in mixed shapes.
- **Hidden likes**: when most posts hide likes the audit marks engagement as unknown. Show it as hidden with no target, and compare on posting pace and booking wording instead.
- **Collab posts**: count posting pace on all grid posts, and show "N of 12 from their own account" as its own row.
- **Maps matched the parent or sister business**: accept it only if their bio or site ties the two together, and say so in the source line.
- **Maps or Yelp found by name alone**: after the collect, check the Yelp and Maps names and city match the brand. A mismatch is dropped from every panel and noted in the source line. When the city is unknown, write `none` in the `maps` column.
  - The Maps leader and nearby rows too: a chain's leader can come from another district. One outside the matched store's city is dropped from every panel and noted in the source line.
- Several stores, an ads row that reads 0, Chrome that cannot start in a job, a wrong pack label: `references/audit-notes.md`.
- On Windows set `PYTHONIOENCODING=utf-8` before running any script that prints captions.
Then:
- Copy the three most telling `phone_<key>.png` files to `<run>/shots/`.
- Download the latest 9 Instagram post images to `<run>/photos/today-1.jpg ...` (the CDN links expire in days) and shrink them to about 720 px wide. Save the profile picture as `<run>/photos/avatar.jpg`. Get the logo (website or profile picture) as a PNG with a clear background if possible: `<run>/photos/logo.png`.
- Download the 10 to 15 best real product photos (sharp, well lit, product fills the frame) to `<run>/photos/`. These feed step 6. Instagram numbers that `facts.json` lacks (following, category, HD profile picture, carousel images) are in `ig_raw.json` in the audit folder.

### 4. Market
Find 5 to 8 real competitors the buyer would also consider: same category, same area for local businesses, same shelf for online brands. For each: name, where, two comparable numbers (Google rating / reviews and Yelp rating / reviews, or followers and typical likes), and what they are in 3 to 5 words. Every number needs a source you opened today. No number found: write `-`.
For a big account, compare engagement with 5 to 7 peer brands and use the best peer's rate as the target, not a flat 2%.
Online brands: pick 5 to 7 peers on the same shelf and price, read their Instagram with one extra Apify profile call, and compare followers and median reactions per post. A peer that hides likes goes in the table as "likes hidden" and stays out of the bars. Guessed handles are often wrong: open each profile before using its numbers. The engagement target is the next best peer's rate, never a flat 2% when the brand already beats its peers.

### 5. Write the three data files
Copy the shape of the example files exactly.

**`<run>/audit.json`**
- `headline`: two parts. First the truth about their customers, then the problem (shown in the accent colour). Example: `["Guests love the food.", "Instagram went quiet."]`.
- `panels`: exactly 3, each `{title, meta, phone_img: "shots/phone_instagram.png", rows: [3 rows]}`. A row is `{state: "ok"|"bad"|"unk", value, target, label, note, word}`. Only rows with a `target` count toward "N of M targets met". Use `word: true` when the value is words, not a number.
- `diagnostic`: `{headline, cols: [3 column heads], unit, bars: [{name, stat, value}], cards: [4 x [icon, big number, one line]], source}`. One bar's `name` must equal the brand name exactly: that bar is highlighted. Card 2 is the highlighted one, so put the sharpest gap there. Keep card numbers short and the middle column head to about 5 letters (`Fans`, `Stars`): a longer one runs into the third head.
- `market`: `{headline, cols: [5 heads], rows: [[5 cells]], insights: [3 x [icon, title, one line]], source}`. The brand's own row uses the exact brand name.
- `source`: where and when, for example "Instagram, Google Maps and Yelp, read 15 December 2026."
Leave `diagnostic` or `market` out only if there is truly no comparable data; the slide is then skipped.

**`<run>/plan.json`**
- `start`: the next Monday on or after today (ISO date). `days`: 21. `month`: the month name of `start`.
  A plan that crosses two months: use a season or occasion word for `month` ("Winter", "Holiday", "Lebaran").
- `posts`: 12 items `{day, asset, title, caption, short}`: 9 images and 3 videos, 4 a week, none on Mondays (Monday is the review). `title` is the line on the post. `caption` is 1 to 2 sentences. `short` (2 words) labels the first week's posts.
- Every post has a job tied to what the audit found: what to order or buy, a reason to come this week, a dated moment, proof from customers.
- `moments`: real dated events in those 3 weeks for this market and this audience (public holidays, festivals, paydays, sports, local events). Check the dates by search. `legend`: one line that explains the marked days.
  If a month honestly has only two or three, list those. Never pad with made-up or irrelevant dates. For Indonesia use the year's official holiday list (SKB 3 Menteri) and write moving dates as "sekitar <day>".
- `strip`: 3 chips `[icon, bold, small]`, for example images, Reels, posts a week now and after.
- `weekly.now`: one tile from the audit, for example `["ph-heart", "0.9%", "engagement now", "target 2%+"]`.
- `next`: the two months after the plan, each `{month, items: [{label: "Event name <day>", by: "post by <date>"}]}`, 5 to 7 real dates each. No assets needed there.
- `extend_pill`: `Runs <b>January 1 to February 28</b> if you extend with Yobo.` with the right dates.
- `fixes`: 3 rows `[icon, problem, fix, how we track it]`, straight from the audit. 2 or 3 words each; long ones break the slide.
- `cover_sub`, `cover_lead`, `headline`: one line each, about them, in their words.

**`<run>/brand.json`**
- `name`, `slug`, `ig`, `location`, `category_label`, `bio`, `website`, `posts`, `followers`, `following`, `market`, `category`, `status`, `tags` (3 hashtags they would use).
- `lang`: `"id"` for an Indonesian deck. It switches every fixed label, day and month name and the date order. Leave it out for English. The words you write in the three files are yours to write in that language (Indonesian numbers too: `12,2 rb`, `1,1 jt`, `4,5`).
- No website, only a WhatsApp link: leave `--site` empty in step 2 and put the `wa.me` link in `website`.
- No logo: leave `logo` out and skip `--logo`; put the handle on the image instead.
- `theme`: `{neutral: "warm"|"cool", accent, display, body, upper, display_weight, logo_invert}`. `accent` is the brand's own main colour, taken from the logo or packaging, bright enough to read on a near-black page (lighten it if needed). `display` and `body` are Google Fonts close to the brand's own type. `upper: true` only for poster-style brands. `logo_invert: true` when the logo is dark.
  The body font must have weights 400 to 800 (a narrow or display-only family does not: pick a close full family). A dark brand colour (brown, navy, black) cannot be the accent: take the lighter colour they use for type or packaging.
- `location` for an online brand: the site address.
- `assets`: `{key: "gen/p1.jpg" | "photos/today-1.jpg" | url}`; `posters`: `{video key: poster key}`.
- `logo`, `avatar`: asset keys or paths. `cover_fan`: the 4 best finished images. `feed_today`: the 9 current posts. `feed_makeover`: 9 keys in the order the new grid should read. `highlights`: 4 x `[key, label]`.
Icons are Phosphor names such as `ph-star`, `ph-instagram-logo`, `ph-calendar-check`, `ph-trend-up`.

### 6. Make the 12 assets (USD 10 cap)
Budget on Higgsfield: image 1.25 credits, video still 1.25 + 5 second clip 12.5. The full set is about 53 credits, about USD 3. The cap is 166 credits. On another image tool, enter its real cost in USD divided by 0.06 as "credits".
```bash
"$BD_PY" scripts/ledger.py <run> can 1.25 "p1 office party"     # exit 1 = stop, do not generate
"$BD_PY" scripts/ledger.py <run> add 1.25 "p1 office party" <job_id>
"$BD_PY" scripts/ledger.py <run> status
```
Method (reference-pack):
1. Layout reference: the brand's own best-performing post. One idea per image, always with a headline.
2. Give the model the reference first, then 1 to 5 real product photos (GPT Image 2.6, high, 1k, 4:5). Describe the product in words too. List every text block word for word. Ask for an empty zone for the logo. No hands, no people unless the brand's own photos show them.
   Packaged goods carry the brand name on the pack, so the model will draw it: compare every pack label with the real photo, letter by letter, and redo if it is wrong. Put the pasted logo where the brand's own posts put it (`--pos bc` for bottom centre).
3. Make all 9 in one visual style (same type, same colour, same crop) so the grid reads as one brand. Send the 9 jobs together, then wait.
4. Look at every result. Wrong text, garbled label or a product that no longer looks like theirs: fix the prompt and redo once (check `can` first). Still wrong: use the real photo with the headline set in type instead.
   **People are the product (makeup artist, salon, clinic, trainer, tailor): do not generate the images at all.** Models redraw faces, and a redrawn client is not her work. Set the headline in type on the real photo instead:
   `"$BD_PY" scripts/typeset.py <run>/photos/work-1.jpg <run>/gen/p1.jpg --label "SOFT GLAM" --head "Lembut dan rapi," --sub "tanpa berlebihan" --handle "@brand" [--before <run>/photos/before.jpg] [--font <run>/fonts/Head.ttf --font2 <run>/fonts/Script.ttf]`
   Download two Google Fonts that match their feed into `<run>/fonts/`. The same tool is the fallback for any image that came back wrong twice.
   On a square source photo `--ay` does nothing (the photo fills 4:5 by height), so printed titles stay. Crop the clean area first; when it is wide, place it near the top of a 4:5 canvas filled with the post's own background colour (sample a corner pixel), then typeset that. Check every result for leftover printed words.
5. `"$BD_PY" scripts/finish.py image <run>/gen/raw/p1.png <run>/gen/p1.jpg --logo <run>/photos/logo.png --pos br` pastes the real logo and exports 1080x1350.
6. Videos: make a 9:16 still the same way, then a 5 second clip of it (MAGI-2: slow push-in, steam, pour, product motion without hands). No music. Then
   The three start stills cost 1.25 credits each. A clip can take 2 to 8 minutes: keep working on other steps while it runs.
   Clips of real people drift: use a slow push-in only, compare the last frame with the first, and trim the clip where the face starts to change. If it changes within 2 seconds, use the still as a poster instead.
   `"$BD_PY" scripts/finish.py video <run>/gen/raw/v1.mp4 <run>/gen/v1.mp4 --logo <run>/photos/logo.png --end "<one line>"` and `"$BD_PY" scripts/finish.py poster <run>/gen/v1.mp4 <run>/gen/v1.jpg`.
7. **Host the videos.** The Slides upload takes images only. Put each finished mp4 on a public https link and write that link in `brand.json` `assets` for the video key (keep the local path under `video_files`). With Higgsfield: `media_upload` (video/mp4), `curl -X PUT` the file to the upload link, `media_confirm`, (the PUT must send the headers `Content-Type: video/mp4` and `If-None-Match: *`), then use the returned link. No way to host a video: use its poster image as the asset and say so in the report.
8. At the end, compare the ledger with the generation tool's own usage list. On a shared account count only this run's jobs.
Higgsfield tip: reference photos can be uploaded with `publish.upload()` and passed to `media_import_url` as links.

### 7. Build and check
```bash
"$BD_PY" scripts/deck.py <run>            # preview build; stops on dashes, missing fields or files
"$BD_PY" -m http.server <free port> --bind 127.0.0.1 --directory <run>/out     # then open http://127.0.0.1:<free port>/index.html (8793 is often taken by another job)
```
Check on desktop and on phone size (375 wide): every slide fits, no broken images, every calendar day opens its post with the right caption, videos play, text is readable on the accent colour, the brand's own row and bar are highlighted. Do not press Like or Dislike while testing: it writes to the real votes sheet. Fix and rebuild until clean. Stop the preview server you started.
To capture slide i in a browser: `p = document.querySelector('section.s').parentElement; p.scrollTo({left: i*p.clientWidth, behavior: 'instant'})`.
Check at 1440 x 900, at 1024 x 768 and at 375 wide. Screenshots can lag behind a slide change: wait a second, or measure positions instead of trusting one screenshot. To capture each slide, set the slides' parent `scrollLeft = i * clientWidth` (behavior `instant`) in one JS call, wait a second, then capture: arrow keys and the next button scroll smoothly and lag, and each slide's own "N / M" counter is static, so it cannot tell which slide shows.

### 8. Publish
```bash
"$BD_PY" scripts/publish.py <run> --dry   # shows what will be uploaded
"$BD_PY" scripts/publish.py <run>         # uploads, creates the deck on the deck site, publishes, verifies, copies files to the client folder
```
It prints `published and verified: <url>` only after the public link really opens. If it adds a NOTE that the page is not on the deck site, `SLIDES_ADMIN_KEY` is missing: report the link as internal only. To change a live deck later, edit the JSON and run `publish.py` again; it updates the same deck.
Before the first publish, open `https://deck.pages.yobolabs.ai/proto/<slug>`: a live page this run did not make means the slug is taken (the dry run does not check). Set `brand.json` `slug` to `<slug>-2` and publish that.

### 9. Client files
In the client folder write these if they do not exist yet (if they do, add to them, never overwrite):
- `01_Business_DNA.md`: who they are, what they sell, who buys, brand, competitors, marketing today, pain points, Yobo fit, sources.
- `02_Account_Status.md`, `03_Interaction_History.md`, `04_Next_Actions.md` (max 3 actions, each with a number, an owner and a date).
- `05_Creatives_Assets.md`: the deck link, the 12 assets with their job, the votes sheet link, credits spent.
On the Ops shared drive, follow `_build/TEMPLATE.md` there. Copy the 12 finished assets to `assets/`. Sign the files "CEO office".
Votes from every deck land in one sheet, with the deck slug in the Deck column and the image link in the Post column: https://docs.google.com/spreadsheets/d/13f9DGSds4MDIsy4PfAaBgcFqadcbqf5ZQUytpgWpGQY

### 10. Report (in chat, short)
Bottom line first: the live link. Then: client folder path, the headline finding with its number, what was made (images, videos), credits and USD spent, the assumptions you made, and anything missing or not verified. Remind the person to look at the deck before it goes to a customer. Nothing is sent to the customer; say so.
If the assets show real people (clients, staff), add one line: consent for reusing or animating those photos is not known; the owner must confirm before posting.

## When to stop
1. The link does not lead to one clear business (dead link, private account, several brands). Say what you found and ask for the right link.
2. `ledger.py can` says STOP. Finish the deck with the assets that exist, real photos for the rest, and say so in the report.
3. `publish.py` says the slug already exists and this run did not make it, and `<slug>-2` is taken too. Do not overwrite. Report it.
4. A key is missing. Say which one (by name) and point to `README.md`. Same for `bootstrap.sh` failing (no `python3` 3.10+, or the install fails).

## Gotchas
- In a job session, give image commands (`magick`, PIL scripts) absolute job-dir paths, or `cd <job dir> &&` in the same command: a relative path resolves against the session's start folder, which sits inside the vault, and the media guard refuses it. Parse a fetched Instagram page with a script that writes only its og meta to json, then delete the html: the page holds a token the secret guard will not read.
- Instagram CDN links expire within days: download photos in step 3, never hot-link them.
- An Instagram image or video URL on a regional fbcdn host (`instagram.<pop>.fna.fbcdn.net`) that will not connect: keep the path and query, swap the host to `scontent.cdninstagram.com`, and download again.
- A save to the Slides API can land even when the call times out. `publish.py` checks what the server holds before retrying; just run it again.
- A page's site can only be set when it is created. `publish.py` does that with `SLIDES_ADMIN_KEY`. A page made without it lands on the default site and cannot be moved: delete the `id` in `<run>/deck.json`, publish again, then unpublish the old copy.
- The deck falls back to an empty phone when a panel has no image, and `publish.py` refuses to publish with warnings.
- Do not edit `scripts/shell/` by hand; it is generated from the approved deck design.
