# Brand Deck skill

Paste one Instagram or website link. Your agent audits the business, plans three weeks of posts, makes 9 images and 3 videos from the brand's real photos, and publishes a deck at `deck.pages.yobolabs.ai/proto/<brand>`.

A run takes about 30 to 40 minutes and costs about USD 3 (hard cap USD 10).

## Install

**Claude (desktop app, Claude Code or claude.ai)**
- Claude Code or the desktop app's Code tab: unzip, then put the `brand-deck` folder in `~/.claude/skills/` (for you) or in `<project>/.claude/skills/` (for one project). Restart the session.
- claude.ai or the desktop chat: Settings, Capabilities, Skills, upload the zip. This needs code execution turned on, and the run needs internet access to Apify and slides.yobolabs.ai, so Claude Code or the Code tab is the more reliable place.

**Any other agent (Cursor, Codex, Gemini CLI, your own)**
Unzip anywhere the agent can read and run files. Tell it: "Read `brand-deck/SKILL.md` and follow it for this link: <link>".

## One-time setup (about 10 minutes)

1. **Python 3.10 or newer**, then in the `brand-deck` folder:
   ```
   bash scripts/bootstrap.sh      # makes one venv (~/.cache/brand-deck/venv) and installs requirements.txt into it; prints its python path
   ```
   Use that python for every script (`"$(bash scripts/bootstrap.sh)" scripts/config.py`). Plain `pip install -r requirements.txt` also works on a machine whose Python is not externally managed.
2. **ffmpeg** on your path (needed for the 3 videos). Windows: `winget install Gyan.FFmpeg`. Mac: `brew install ffmpeg`.
3. **Google Chrome** installed (the audit draws its phone cards with it).
4. **Keys.** Copy `.env.example` to `.env` (in the `brand-deck` folder, or in the folder you run your agent from) and fill it in:

   | Name | What it is for | Where to get it |
   |---|---|---|
   | `APIFY_TOKEN` | Reads Instagram, TikTok, Google Maps, Yelp | Apify console, Settings, API and Integrations. Ask your lead for the team token. |
   | `API_KEY` | Uploads images to Slides | CRM (crm.yobolabs.ai), profile menu, API Keys |
   | `SLIDES_ADMIN_KEY` | Creates the deck on the deck site and publishes it | Same place. The key needs the app (prototype) and site permissions. Ask your lead if yours cannot see sites. |
   | `BRAND_DECK_SITE_ID` | The deck site a new deck is created on (deck.pages.yobolabs.ai) | Ask your lead. Not needed inside an outreach job: the job sets it. |

   Never paste a key into a chat. Never commit `.env` to git.
5. **Image and video generation.** Connect Higgsfield in your agent (Claude: Settings, Connectors, Higgsfield). The skill uses about 50 credits a run. No Higgsfield: the agent uses whatever image tool it has, or real photos with the headline in type and no videos.
6. **Ops shared drive (optional).** If Google Drive for desktop is running and you can see `Shared drives/Ops/CSM`, client folders are written there. If not, they are written to `brand-deck-work/clients/` in the folder you run from.
7. Check it:
   ```
   "$(bash scripts/bootstrap.sh)" scripts/config.py
   ```
   Every key should say `set`.

## Use

```
/brand-deck https://www.instagram.com/<handle>/
```
or just: "Make the brand deck for https://<their site>".

You get the live link, the client folder, the headline finding and what was spent. **Open the deck and look through it before it goes to a customer.** The agent does not send anything to anyone.

## What you can change

- A live deck: edit `brand.json`, `audit.json` or `plan.json` in the run folder and run `python scripts/publish.py <run folder>` again. It updates the same page.
- Votes: every Like or Dislike on a deck lands in one shared sheet with the deck name and the image link:
  https://docs.google.com/spreadsheets/d/13f9DGSds4MDIsy4PfAaBgcFqadcbqf5ZQUytpgWpGQY

## Limits to know

- The Slides upload takes images only. Videos are hosted on the Higgsfield media library; how long those links last is not confirmed.
- The deck design is fixed (the approved Indian Tapas layout). Colours and fonts follow the brand.
- Tested on a US bakery first; treat a new kind of business as a first run and check it closely.
