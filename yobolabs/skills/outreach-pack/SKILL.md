---
name: outreach-pack
description: Use when the runner works an outreach_pack job card (p193 outreach job board) — builds the merchant's page under `<slug>.<pages domain>` in the YoboLabs org, writes the outreach brief, and hands both to yobo's draft route. Never sends, never moves the card. Triggers include "outreach_pack", "outreach job", "outreach page", "draft the outreach", "/api/v1/internal/outreach".
---

# Outreach pack (runner skill, p193 OUT-S2a)

One card = one target merchant. You build a page and a brief. Yobo's draft route is the only
thing that moves the card (F4). **You never send a message and never move the card.**

## Env

| Env var | Purpose |
|---|---|
| `YOBO_URL` | yobo origin (dev or prod app host, from the runner env) |
| `INTERNAL_API_KEY` | sent as `X-Internal-API-Key` to yobo's internal routes |
| `SLIDES_API_URL` | slides origin |
| `LANDING_PAGES_API_KEY` | slides key bound to the **YoboLabs org** (D5: YoboLabs owns the page) |

## Steps

1. **Read inputs.** `GET $YOBO_URL/api/v1/internal/outreach/jobs/{jobId}/inputs` →
   `{targetOrgId, merchantName, slug, website, instagram, dna}`. Read only; never write to the target org.
2. **Screenshot Instagram** (`instagram` handle) for the brief and page imagery. No handle → use `website`.
3. **Create the site with subdomain = slug.** `POST $SLIDES_API_URL/api/v1/sites {name: merchantName, subdomainLabel: slug}`.
   - **409 on the label:** `POST …/jobs/{jobId}/draft {subdomainConflict: "<label>"}`. Yobo answers:
     - `{next:"try", label}` → retry step 3 with that label (`<slug>-2`, `<slug>-3` …).
     - `{state:"failed", failureCode:"subdomain_taken_by_merchant"}` → the merchant's own site holds it. **Stop.** Never claim it.
   - Remember the label you actually claimed; it is the one you post in step 7.
4. **Stamp the target** on the site: `settings.outreachTargetOrgId = targetOrgId`. Without it the draft is refused
   (`site_target_unstamped`).
5. **Duplicate the outreach template into the new site** (slides duplicate route, OUT-S4, with `targetSiteId`), then
   `PATCH content` with the merchant's name, DNA and imagery (read → mutate → write, see `landing-page`), then publish.
6. **Write the brief** (markdown): who the merchant is, what the page shows, the opening line for the owner.
7. **Hand over.** `POST …/jobs/{jobId}/draft {siteId, micrositeId, subdomain, briefMd}`.
   - 200 `{state:"qa"}` → done. Stop.
   - 409 `{error:"site_*"}` → the site does not match this card (wrong org, wrong target, wrong label). Fix the site; never
     post another card's site.
   - 502 `card_move_failed` → yobo recorded it on the job; stop, do not retry in a loop.

## On any failure

`POST …/jobs/{jobId}/draft {failed: {code, reason}}` — `code` is snake_case (`ig_unreadable`, `publish_failed`,
`template_missing` …), `reason` one plain sentence. The card shows it as `failure_code`.

## Never

- Send anything to the merchant (WhatsApp, email, SMS). Approval and send are human lanes (OUT-S3a/S3b).
- Move the card or call Cadra transitions.
- Write to the target org's data, or put an org id in the draft body (422).
