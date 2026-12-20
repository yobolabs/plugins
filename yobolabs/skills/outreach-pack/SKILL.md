---
name: outreach-pack
description: Use when the runner works an outreach_pack job card (p193 outreach job board) — takes the merchant's Instagram or website link from the job inputs, runs the yobolabs brand-deck skill end to end inside the job session (audit, 3-week plan, 9 images + 3 videos, published deck), spends credits through yobo's spend step, and hands the live deck url to yobo's draft route. Never sends, never moves the card. Triggers include "outreach_pack", "outreach job", "outreach deck", "outreach page", "draft the outreach", "/api/v1/internal/outreach".
---

# Outreach pack v4 (runner skill, p193 OUT-B)

One card = one target merchant. In the job session you run the team's **brand-deck** skill
(`yobolabs:brand-deck`) on the merchant's link. The skill's `scripts/shell/` is the approved deck design, so
there is no template copy and no slot filling any more (v3's prepare / content / publish page calls are gone).
Yobo's draft route is the only thing that moves the card. **You never send a message and never move the card.**

## Env — only what the job session has

| What | Where | Use |
|---|---|---|
| Job credential | `<job dir>/job-credential` (0600; expiry in `job-credential.expires`) | The only credential. brand-deck's scripts read the file themselves; never print, echo or copy the token. |
| Yobo base | `<job dir>/job.json` `base` (the task also names it as `yobo_base`) | origin of every yobo call: `<yobo base>/api/v1/internal/outreach/jobs/{jobId}/…` |
| Intake helper | `job-intake.sh` (tools skill slack-intake `scripts/`; the task names its path; `job_intake.py` run alone cannot import its modules) | `outreach-inputs` and `outreach-draft`: they use the job credential without the token reaching your commands. |

No base in `job.json` → stop with the verdict `no_yobo_base`. Never guess a host. A 401 `credential_expired`
means the job is no longer open: stop, do not retry. `{jobId}` is this card's job id; never put another job's id in a path.

**No keys in the job env.** No slides key, Apify token, Higgsfield key or internal key. brand-deck calls slides, Apify and
generation through yobo's job-credential proxy, driven by these env vars. **job-intake sets them before the session starts
(OUT-BT): read them from the env first** and only when one is absent derive it as below:

| Env var | Derived when absent |
|---|---|
| `BRAND_DECK_PROXY_BASE` | `<yobo base>/api/v1/internal/outreach/jobs/<jobId>/proxy` |
| `BRAND_DECK_JOB_CRED_FILE` | `<job dir>/job-credential` |
| `BRAND_DECK_WORK` | `<job dir>/brand-deck` (runs, ledger and spend facts live here) |
| `CSM_ROOT` | `<job dir>/clients` (client folder; not a shared drive in a job) |

```bash
export BRAND_DECK_PROXY_BASE="${BRAND_DECK_PROXY_BASE:-<yobo base>/api/v1/internal/outreach/jobs/<jobId>/proxy}"
export BRAND_DECK_JOB_CRED_FILE="${BRAND_DECK_JOB_CRED_FILE:-<job dir>/job-credential}"
export BRAND_DECK_WORK="${BRAND_DECK_WORK:-<job dir>/brand-deck}"
export CSM_ROOT="${CSM_ROOT:-<job dir>/clients}"
```

**Find brand-deck's SKILL.md** by the newest plugin cache path, not by a fixed version folder (the cache path changes on every
plugin version), and **Read it** with the file reader. Do not call `Skill()` for it:

```bash
BD_SKILL="$(ls -t ~/.claude/plugins/cache/*/*/*/skills/brand-deck/SKILL.md 2>/dev/null | head -1)"   # newest by mtime
BD_DIR="$(dirname "$BD_SKILL")"                   # <brand-deck>: every "scripts/..." path is under here
```
Empty `BD_SKILL` → failure `audit_failed` with the reason "brand-deck skill not found in the plugin cache".
Set `BD_SKILL` and `BD_DIR` again on every RUN, a send-back included, and prefer the brand-deck and job-intake paths the attempt's prompt file names: a send-back can name a newer plugin version, and only its scripts carry the fix. A path kept from the first attempt runs old scripts.

Higgsfield MCP is not used in the job: images and videos go through brand-deck's `scripts/gen.py`. The proxy renders and
hosts video (`POST {proxy}/higgsfield/generate` kind `video`, model `magi-2`; `GET {proxy}/higgsfield/jobs/{id}` until
`completed`; the mp4 url is public https), so the job makes the skill's normal 3 videos.
A video model reaches the proxy through `outreach.higgsfield_models`. When its `ads_gen.video_accounts` account has
another name, the entry is an object `{"kind": "video", "account": "<account id or model>"}`; an account missing from
`ads_gen.video_accounts` refuses the take with `video_account_unset`.

## Steps

0. **Bootstrap brand-deck's python (first step, every job).** Bare `python` on the job Mac can be Python 2 and bare `pip` is refused
   (externally managed). Build or reuse the one venv, and run every brand-deck script with it:
   ```bash
   BD_PY="$(bash "$BD_DIR/scripts/bootstrap.sh")"   # prints the venv python path; idempotent; re-run it in any shell call that lost BD_PY
   cd "$BD_DIR" && "$BD_PY" scripts/config.py        # must say "job mode"
   ```
   `bootstrap.sh` failing (no `python3` 3.10+, install error) → failure `audit_failed` with its last stderr line as the reason.
   Never `pip install` anywhere else. Call the intake helper through `job-intake.sh`, never `python3 job_intake.py` directly.
1. **Read inputs.** `<job-intake.sh> outreach-inputs <job dir>` writes `<job dir>/outreach-inputs.json`
   (`{targetOrgId, merchantName, slug, website, instagram, dna}`). Read only; never write to the target org.
   Take the merchant link: the `instagram` handle (as `https://www.instagram.com/<handle>/`), else `website`.
   No link of either kind → failure `no_merchant_link` (see On any failure). Business DNA (`dna`) is a source for the
   brand's name, logo, category, city and menu: tag those "Business DNA".
2. **Run brand-deck end to end** on that link, following its SKILL.md (Read it from `$BD_SKILL`; job mode section) with **no questions**, every script via `"$BD_PY"`: its
   ground rules, steps 1 to 10 and its ledger cap (9 images + 3 videos, USD 10) apply unchanged. The deck slug is the
   merchant's: `inputs.slug` (empty: the slugified `merchantName`), never a contact's or person's name. Pass it as
   `init.py --slug <slug>` with `--name <merchantName>`, and write the same value as `brand.json` `slug` (init.py and
   publish.py read the inputs file in job mode and hold to it). The 3 videos are made through the proxy too
   (brand-deck job mode: `gen.py ... video`, the mp4 link it prints is the asset); a poster stands in only for a clip
   that was refused or failed.
   - An `inputs.slug` that does not come from `merchantName` (a contact word or a person's name): publish with it anyway
     (init.py and publish.py accept no other), never rename the deck by hand, and add the verdict line
     `inputs slug looks contact-shaped: <slug>` so the inputs route gets fixed.
3. **Spend step before every paid call.** Every audit run, image and video is charged in credits.
   `"$BD_PY" scripts/spend.py <run> audit 1.7 "social audit"` before `scripts/run_audit.py`; `gen.py` calls the step for each image and video itself
   (route: `POST …/jobs/{jobId}/spend`, one debit per take, idempotent on the take id; OUT-B3).
   **A refusal is a fact, never a stop, and the refused step does not run**: `SPEND REFUSED` (for example 409 `payer_unset`, or the route does not exist
   yet) goes into `<run>/spend-facts.jsonl` and into the verdict. No paid step runs on a refused take: skip `run_audit.py` (no Apify collect) and every
   further `gen.py` call (gen.py exits on a refusal). Keep every free step and say in the verdict what the audit lacks. The brand-deck ledger cap still stops generation.
   - After the audit, before any generation: when the bio or the newest posts say the business closed or was sold, or the
     newest post is over 12 months old and the website does not resolve, stop with failure `business_closed` and the
     evidence in the reason.
4. **Publish** with brand-deck's `publish.py` (through the proxy). In a job it publishes the deck as a Slides landing page
   through yobo's page route (`POST …/jobs/{jobId}/page` prepare → content → publish), never as a Slides app. Use only the
   url it prints after `published and verified:` (also `deck.json` `url`). An unverified publish, or a page step that
   fails, is failure `publish_failed`; never hand that url over.
   - After `published and verified:`, fetch the url and compare its `<title>` and meta description with
     `<run>/out/index.html`. Template text there still hands over, with the verdict line
     `page title/preview shows template text: <title>`, so the reviewer sees it before Approve. A url path that shows the
     template page name (`/outreach-deck-template`) gets the verdict line `page path shows template name: <path>` too.
   - The deck site follows the job's environment (the proxy decides which Slides it reaches): prod jobs
     `deck.pages.yobolabs.ai`, dev and lf jobs `deck.pages-dev.yobolabs.ai`. Set `BRAND_DECK_LIVE_BASE=https://<that host>`
     before `publish.py`, so its verify checks the site the deck lands on.
   - `publish.py` says the slug already exists and this run did not make it: never overwrite. Set `brand.json` `slug` to
     `<slug>-2` (the one suffix publish.py accepts), publish again, and add the verdict line
     `slug <slug> already live from an earlier run; published as <slug>-2`.
   - Moving an existing deck (the merchant already has a built deck page or prototype, or the owner says reuse: never rebuild): no audit and no generation. The proxy refuses reading a
     prototype this job did not create (409 `deck_not_created`), so fetch the published html from the deck's public page and
     check it has no external script src. `publish.py` `main()` always rebuilds from `brand.json`: run `init.py` first
     (`--slug` from the inputs), save the fetched html as `<run>/out/index.html` and `<run>/out/published.html` (`copy_to_csm`
     copies `published.html` and reads `run.json`; `publish_job_page` writes only `deck.json`), then call
     `publish_job_page(<run>, <html>)` directly (scripts dir on `sys.path`, job env set), then `copy_to_csm(<run>, {"slug": <slug>})`, and hand over
     the url it returns (step 5). The verdict names the source deck and that the html came from its public page.
5. **Hand over the deck url.** Write `<job dir>/draft-body.json` = `{"kind":"deck_url","url":"<the url publish.py printed>"}`,
   then `<job-intake.sh> outreach-draft <job dir> <job dir>/draft-body.json` (`POST …/jobs/{jobId}/draft`; OUT-B4).
   - 200 `{state:"qa"}` → done, go to step 6.
   - 200 `{state:"working", next:"retry", code}` → yobo took the fault as ours and asks for ONE more try: redo the step that failed (re-run publish.py for `publish_failed` or a page step, else repeat the same call) and post again once. Never a third try.
   - 200 `{state:"needs_input", attentionCode}` → yobo parked the card for the team: stop and write the verdict naming the code. A send-back that moves the card to ai_outreach resumes the same job from the failed step; nothing is charged twice.
   - 409 / 422 `{error: <code>}` → yobo refused the url (wrong host or path, another card). Report the code as the failure; do not post another url.
   - 502 `card_move_failed` → yobo recorded it; stop, do not retry in a loop.
    - 502 with no `error` code → the call did not reach the draft route (tunnel or host down). Check `<yobo base>/api/health`;
      when it answers 200, call outreach-draft once more. Still failing → the verdict names the status and the card stays; never loop.
6. **Write the verdict** (markdown, in the job dir and in your last message), so the reviewer can check before Approve:
   the deck url; merchant and link used; images and videos made (counts) and any video that is a poster only; credits
   per the ledger (`ledger.py <run> status`) next to the spend facts (accepted / refused, with codes); the
   brand-deck assumptions list; anything not verified; a source tag for every figure on the deck (brand-deck's tags).
   Never claim a spend was recorded when a fact says it was refused.
   - A take whose spend was accepted but whose generate or poll failed has no asset (gen.py debits before it generates):
     list its take id in the verdict as `debited, no asset (refund)`.

## On any failure

- Spend refused on the first take with `payer_unset`, or 409 with no error code (`error: null` in spend-facts): treat the whole job as unfunded. Make all 12 assets with typeset.py on the brand's own photos (crop text-free areas from their posts when clean photos are few), put the 3 Reel slots in as poster stills, and name the skipped takes in the verdict.
- A failed page step (prepare, content or publish answers non-2xx, e.g. 502 `slides_error` with a step name) or a 403 on the deck create, after every upload succeeded, is the proxy or Slides refusing, not a network fault: retry once, then post failed `publish_failed` naming the step and status. A second posted failure answers `needs_input`: stop and park. Uploads are recorded, so a send-back only re-runs publish.py.
`<job-intake.sh> outreach-draft <job dir> <body.json>` with `{"failed":{"code":"<snake_case>","reason":"<one plain sentence>"}}`.
Codes: `no_yobo_base`, `no_merchant_link`, `business_closed`, `ig_unreadable`, `audit_failed`, `publish_failed`, `deck_url_refused`, `ledger_stop_no_deck`.
The card shows it as `failure_code`. A spend refusal alone is not a failure.
A posted failure gets the same two answers as step 5: an our-side code first answers `next:"retry"` (one more try), then `needs_input`.

## Proving an outreach job on prod
- The page merchants get is the job's microsite (`facts.micrositeId`, read by `readPage`), never `facts.deckUrl`; a `/proto/<slug>` page is a prototype and is never approved or sent. An old per-merchant site moves to the one deck site at `<deck host>/<slug>` by `outreach.repointPage({jobId})` on the qa job (admin, idempotent), never by editing `deckUrl`.

A proof counts only for the plugin version the job session loaded. A session loads plugins when it starts, so read
the yobolabs cache version from the brand-deck path the job session read; a job started before the fix's version was
installed proves the old text, and the proof waits for a new job. Never update the marketplace from the job or the
proof session: the install job does that.

Prod targets exclude every test org (`outreach.excluded_org_ids`; the targets route answers 422 `not_qualified` for one), so a prod proof plan that names a test org cannot run. The first prod card needs a real qualified merchant picked by the outreach stakeholder (the business owner, through their desk), asked before the prod cut; the deck stays internal (card to QA, nothing sent).
An org that already has a target is also not qualified while `outreach.cooloff_days` holds that target inside its window, and always when the row is blank (`cooloff`): pick an org with no prior target.

## Never

- Send anything to the merchant (WhatsApp, email, SMS). Approval and send are human lanes (OUT-S3a/S3b).
- Move the card or call Cadra transitions.
- Use any key other than the job credential, or call slides, Apify or Higgsfield directly. Put no key in the env or on a command line.
- Edit brand-deck's `scripts/shell/` by hand, or raise its ledger cap.
- Invent a number, rating, review count, competitor, address, price or date (brand-deck's real-products and source-tag rules).
- Hand over any url other than the one `publish.py` printed after `published and verified:`.
- Write to the target org's data, or put an org id in the draft body (422).
- Print, log or paste the job credential.
