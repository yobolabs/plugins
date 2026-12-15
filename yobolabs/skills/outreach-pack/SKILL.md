---
name: outreach-pack
description: Use when the runner works an outreach_pack job card (p193 outreach job board) — builds the merchant's page in the YoboLabs org through yobo's job page route, writes the outreach brief, and hands both to yobo's draft route. Never sends, never moves the card. Triggers include "outreach_pack", "outreach job", "outreach page", "draft the outreach", "/api/v1/internal/outreach".
---

# Outreach pack (runner skill, p193 OUT-S2c)

One card = one target merchant. You build a page and a brief. Yobo's draft route is the only
thing that moves the card (F4). **You never send a message and never move the card.**

The job session talks to **yobo only**. Yobo creates the site, copies the template and publishes on
the server side (single writer: yobo's outreach page route). You hold no slides key and no internal key.

## Env — only what the job session has

| What | Where | Use |
|---|---|---|
| Job credential | `<job dir>/job-credential` (0600; expiry in `job-credential.expires`) | `Authorization: Bearer <token>` on every yobo call below. Read the file at call time; never print, echo or copy the token. |
| Yobo base | `<job dir>/job.json` `base` (the task also names it as `yobo_base`) | origin of every call: `<yobo base>/api/v1/internal/outreach/jobs/{jobId}/…` |

No base in `job.json` → stop with the verdict `no_yobo_base`. Never guess a host and never use a
runner-wide default. A 401 `credential_expired` means the job is no longer open: stop, do not retry.

Every call below: `Authorization: Bearer <job-credential>`, `Content-Type: application/json`.
`{jobId}` is this card's job id. Never put another job's id in a path.

## Steps

1. **Read inputs.** `GET …/jobs/{jobId}/inputs` → `{targetOrgId, merchantName, slug, website, instagram, dna}`.
   Read only; never write to the target org.
2. **Screenshot Instagram locally** (`instagram` handle; no handle → `website`). The screenshot is for the
   brief: describe what it shows. Upload it only through the job asset route if the task names one;
   otherwise it stays local and is described in the brief.
3. **Prepare the page.** `POST …/jobs/{jobId}/page {"action":"prepare"}` → `{siteId, micrositeId, subdomain, content}`.
   Yobo claims the label (slug, then the next free label), stamps the target and copies the outreach
   template. Calling it again for the same job returns the same site: safe to repeat after a crash.
   Keep `siteId`, `micrositeId`, `subdomain` exactly as returned; they go in the draft.
4. **Fill the content.** Take the returned `content` as it is. Replace **every** `{{field}}` token with a
   fact about this merchant from step 1 (name, DNA, website, Instagram) or the screenshot. Rules:
   - Leave no `{{…}}` token behind. A token you have no fact for: rewrite the sentence without it; never
     invent a fact (prices, addresses, awards).
   - Images: a `CustomCode` block with a plain `<img src="…">` (the `Image` block breaks on remote URLs).
     Use only image URLs you read from the merchant's own website or Instagram.
   - Keep the structure (zones, block ids, order). Change text and image sources only.
5. **Write the content.** `POST …/jobs/{jobId}/page {"action":"content","content": <filled content>}` → `{ok:true}`.
   Yobo writes it to this job's own microsite; the body never names a microsite.
6. **Publish.** `POST …/jobs/{jobId}/page {"action":"publish"}` → `{url}`. Open the url once and check the
   merchant's name shows and no `{{` is visible.
7. **Write the brief** (markdown): who the merchant is, what the page shows (with the url), what the
   Instagram screenshot shows, the opening line for the owner.
8. **Hand over.** `POST …/jobs/{jobId}/draft {siteId, micrositeId, subdomain, briefMd}`.
   - 200 `{state:"qa"}` → done. Stop.
   - 409 `{error:"site_*"}` → the site does not match this card. Do not post another card's site; report
     the code as a failure (below).
   - 502 `card_move_failed` → yobo recorded it on the job; stop, do not retry in a loop.

## Page route refusals

A refusal answers 4xx with `{error: <code>}`; yobo logs it and puts it on the card. Do not retry a 4xx.

| Code | Meaning | You do |
|---|---|---|
| `subdomain_taken_by_merchant` | the merchant's own site holds the label (the job is already failed) | stop; never claim it |
| `template_missing` | no outreach template is configured | post the failure, stop |
| `credential_expired` / `bad_credential` | job closed or the token is not this job's | stop |

## On any failure

`POST …/jobs/{jobId}/draft {failed: {code, reason}}` — `code` is snake_case (`ig_unreadable`,
`publish_failed`, `template_missing`, `content_unfilled` …), `reason` one plain sentence. The card shows it as
`failure_code`.

## Never

- Send anything to the merchant (WhatsApp, email, SMS). Approval and send are human lanes (OUT-S3a/S3b).
- Move the card or call Cadra transitions.
- Call slides directly, or use any key other than the job credential.
- Write to the target org's data, or put an org id in the draft body (422).
- Print, log or paste the job credential.
