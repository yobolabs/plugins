---
name: ad-design
description: Use when designing, writing, reviewing or fixing a static or short-video ad (social feed, Stories/Reels, TikTok, display, WhatsApp) - layout and focal point, text on the picture, typography, colour and contrast, logo placement, copy/offer/CTA, platform sizes and safe zones, product and food imagery, variations and testing, or scoring an ad before spend. Also use when the user mentions "ad layout", "ad design", "safe zone", "logo placement", "text contrast", "CTA", "creative review" or "ad checklist". Bare invocation - review the ad in front of you against the checklist.
---

# Ad design

The command an ad designer needs, as principles with their why. Facts, numbers and sources live in `references/`
(one area per file); load the one the step needs. Numbers marked unverified had no primary source when researched;
never present them as platform rules.

## Principles

1. **One focal point, one message, little text on the picture.** One hero (product or person) and one idea per ad;
   one headline of 3-7 words, at most one support line, one CTA; long copy goes in the caption. Why: scattered
   layouts and dense text lose attention in a feed. → references/layout-composition.md, references/typography.md
   The picture prompt is the full art direction: it names the one subject and how it is shown (worn, held, in use or
   alone), who is in frame and what they do, the set, props, light and camera, where each block of words sits and what
   it must not cover, and the logo's place; anything not named is not drawn. Why: an image model fills every gap with
   its own guess (a second copy of the product, text across a face), and patching each guess with a case rule grows an
   endless list.
2. **Readable is a number.** Text needs 4.5:1 contrast (3:1 for large text and buttons), measured on the worst pixels
   behind it, not the average. When a picture fails, move the text, then add a shade or panel. Why: an unreadable
   offer is no offer. → references/color-contrast.md
3. **Brand early, never altered, inside the frame.** Show the brand where the eye goes and early (first 2 s in
   video); the logo file is never redrawn or recoloured by a model; words, logo and CTA stay out of each placement's
   UI zones, with one layout per ratio. Why: late or covered branding is spend nobody attributes. →
   references/logo-brand.md, references/platform-specs.md
4. **True product, honest offer.** Real colour and size, appetite appeal for food; an AI picture is checked for the
   wrong product, garbled text, extra fingers and invented packaging. Prices, discounts, countdowns and stock claims
   come from the merchant's own data. Why: a false picture or a fake was-price breaks trust and, in most markets, the
   law. → references/imagery-product-food.md, references/copy-cta-offer.md
5. **Vary ideas, score before spend.** A set varies the concept (angle, scene, offer, person), not colours or crops;
   every ad passes the reviewer checklist before it runs. Why: platforms reward real creative diversity and repeated
   exposure to one idea fatigues fast. → references/performance-testing-qa.md

## Reviewing an ad

Use the checklist in `references/performance-testing-qa.md` (each check pass/fail with the harm it guards), plus the
checklist at the end of the area file for the fault you suspect. Report facts per check; the owner decides.
