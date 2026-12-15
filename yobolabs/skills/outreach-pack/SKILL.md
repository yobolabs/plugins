---
name: outreach-pack
description: Use when the runner works an outreach_pack job card (p193 outreach job board) — researches the merchant (Business DNA, Instagram, Google Maps, nearby competitors, holidays), fills the outreach deck's slots through yobo's job page route, publishes it, and hands the deck and a sourced brief to yobo's draft route. Never sends, never moves the card. Triggers include "outreach_pack", "outreach job", "outreach deck", "outreach page", "draft the outreach", "/api/v1/internal/outreach".
---

# Outreach pack (runner skill, p193 OUT-T)

One card = one target merchant. You research the merchant, fill the outreach deck and write a brief.
Yobo's draft route is the only thing that moves the card. **You never send a message and never move the card.**

The deck is a copy of the outreach template deck (a slides prototype). Yobo copies the template, renders
your slot values into it and publishes it, all on the server side (single writer: yobo's outreach page
route). You send **slot values only, never HTML**. You hold no slides key and no internal key.

## Env — only what the job session has

| What | Where | Use |
|---|---|---|
| Job credential | `<job dir>/job-credential` (0600; expiry in `job-credential.expires`) | `Authorization: Bearer <token>` on every yobo call below. Read the file at call time; never print, echo or copy the token. |
| Yobo base | `<job dir>/job.json` `base` (the task also names it as `yobo_base`) | origin of every call: `<yobo base>/api/v1/internal/outreach/jobs/{jobId}/…` |

No base in `job.json` → stop with the verdict `no_yobo_base`. Never guess a host and never use a
runner-wide default. A 401 `credential_expired` means the job is no longer open: stop, do not retry.

Every yobo call below: `Authorization: Bearer <job-credential>`, `Content-Type: application/json`.
`{jobId}` is this card's job id. Never put another job's id in a path.

## The one rule for every value: a source or nothing

Every value you put in a slot comes from a page you read, and you keep that page's URL for the brief.
**Never invent a number, a rating, a review count, an address, a competitor or a date.** A value you could
not read is left out (the slot stays unfilled); it is never estimated, rounded up or copied from another
merchant. Text you write yourself (a headline, a caption, a call-out) may only restate sourced values.

## Steps

1. **Read inputs.** `GET …/jobs/{jobId}/inputs` → `{targetOrgId, merchantName, slug, website, instagram, dna}`.
   Read only; never write to the target org. Business DNA (`dna`) gives name, logo, category, city,
   website, menu items. Its source in the brief is "Business DNA".
2. **Prepare the deck.** `POST …/jobs/{jobId}/page {"action":"prepare"}` → `{prototypeId, slug, slots:[names]}`.
   Yobo copies the template into a new deck for this merchant (slug = merchant slug, next free slug on a
   clash) and stamps the target. Calling it again for the same job returns the same deck: safe to repeat
   after a crash. Keep `prototypeId` and `slug` exactly as returned; they go in the draft.
   **The `slots` list is the only list of slot names.** Use those names exactly; never make one up.
   Prepare first so you research only what the deck asks for.
3. **Gather each slot.** Keep a table as you go: slot name · value · source URL · date read.
   - **Business DNA** (from step 1): merchant name, logo URL, category, city, website, menu items.
   - **Instagram** (the `instagram` handle; read the merchant's public profile page): handle, display name,
     bio, avatar URL, posts, followers, following, date of the last post, posts in the last 28 days,
     posts per week, share of Reels, engagement (likes + comments per post ÷ followers), and the image URLs
     of recent posts. Count only posts you saw; say in the brief how many posts the counts are based on.
     No handle, or the profile is private or unreadable → leave the Instagram slots out and say so in the brief.
   - **Google Maps** (the merchant's public place page): rating, review count, address, whether the listing
     shows a website, one top praise and one top complaint read from the review text. Search by name +
     city; if two places could match, use the one whose address or website matches Business DNA, else leave
     Maps out and say why.
   - **Nearby competitors** (the public Maps page, same category, near the merchant): **up to 8**, each with
     name, address, rating and review count, and **its own source URL**. Fewer than 8 found → fill only those.
   - **Holidays** for the merchant's country (from the Maps address or Business DNA) in the plan and calendar
     months: date and name, from a public holiday list, with its URL.
   - **Photos**: only image URLs you read from the merchant's own Instagram or website, `https` only.
     **Never use paid image or video generation** (no generated dishes, makeovers or holiday cards): it
     costs money per merchant and needs a separate money OK.
   - **Dates** (plan month, week, "read on" dates): from today's date and the date you read each source.
4. **Send the slots.** `POST …/jobs/{jobId}/page {"action":"content","slots":{"<name>": "<value>", …}}`
   → `{ok, missing:[…]}`. Use only names from step 2. Values are plain text (numbers as text); yobo
   HTML-escapes every value. Image slots take an `https` URL only. Leave a slot out only when you have no
   source for it. Yobo refuses an unknown slot name: fix the name from the prepare list and resend.
   `missing` lists the slots still unfilled: fill any you do have a source for and resend; the rest go in the
   brief under *No source found*. Sending again replaces the earlier values: always send the full set.
5. **Publish.** `POST …/jobs/{jobId}/page {"action":"publish"}` → `{url}`. Open the url once and check the
   merchant's name shows, no `{{` is visible and no other merchant's name appears.
6. **Write the brief** (markdown), so the reviewer can check every value before Approve:
   - who the merchant is and the deck url;
   - **a table of every researched value**: slot · value · source URL · date read (Business DNA values say
     "Business DNA"); competitors one row each, each with its own URL;
   - *No source found*: each slot left out and why (private profile, no Maps listing, …);
   - the opening line for the owner.
7. **Hand over.** `POST …/jobs/{jobId}/draft {prototypeId, slug, briefMd}`.
   - 200 `{state:"qa"}` → done. Stop.
   - 409 `{error: <code>}` → the deck does not match this card. Do not post another card's deck; report
     the code as a failure (below).
   - 502 `card_move_failed` → yobo recorded it on the job; stop, do not retry in a loop.

## Page route refusals

A refusal answers 4xx with `{error: <code>}`; yobo logs it and puts it on the card. Do not retry a 4xx,
except an unknown slot name you have fixed (step 4).

| Code | Meaning | You do |
|---|---|---|
| `template_missing` | no outreach template deck is configured | post the failure, stop |
| `credential_expired` / `bad_credential` | job closed or the token is not this job's | stop |
| any other code | yobo refused this deck | post it as the failure code, stop |

## On any failure

`POST …/jobs/{jobId}/draft {failed: {code, reason}}` — `code` is snake_case (`ig_unreadable`,
`publish_failed`, `template_missing`, `content_unfilled` …), `reason` one plain sentence. The card shows it as
`failure_code`.

## Never

- Send anything to the merchant (WhatsApp, email, SMS). Approval and send are human lanes (OUT-S3a/S3b).
- Move the card or call Cadra transitions.
- Call slides directly, write HTML into the deck, or use any key other than the job credential.
- Invent a number, rating, review count, competitor, address or date; every value has a source URL in the brief.
- Use paid image or video generation, or an image that is not the merchant's own.
- Write to the target org's data, or put an org id in the draft body (422).
- Print, log or paste the job credential.
