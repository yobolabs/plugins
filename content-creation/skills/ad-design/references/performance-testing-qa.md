
# Performance creative, testing and QA for ad design


**Summary.** A feed ad gets well under a second to be noticed and a second or two to be recognised, so the opening frame of a static ad has to do the job a video's first three seconds does: a clear subject, the brand, and one idea, legible on a phone at arm's length. Creative is the biggest single lever in paid media (about half of the sales lift an ad delivers, per the NCSolutions meta-studies). Ads wear out per person, not per calendar day, and Meta's ranking now groups look-alike ads together, so a set of 4-20 ads has to differ in concept (subject, angle, hook, layout family), not in colour or headline alone. Most "magic numbers" in circulation (refresh every N days, N ads per ad set, frequency caps) are agency heuristics, not platform guidance. This page separates the two and ends with a pass/fail checklist an AI reviewer can score.


---

## 1. Principles

### P1. Win the first glance: one subject, one idea, readable in under a second
**Rule.** The ad must make sense at a glance: one dominant subject, one short headline, and nothing that needs reading in order to understand what is offered.
**Why.** People scroll fast and judge content almost instantly. Facebook-commissioned tests (Fors Marsh, reported 2016) found people recall mobile feed content at a statistically significant rate after **0.25 seconds** of exposure, and a Facebook/Nielsen study found nearly half of video ad recall impact happened in the first three seconds. If the message does not land in that window, most viewers never get it.
**Evidence.** ITWeb, 2016-02-05 (secondhand report of the Facebook/Twitter op-ed); Motley Fool, 2016-03-18. Kantar's 2026 Super Bowl study found Instagram matched TV-level recall because brand cues landed in the first two seconds, "when passive attention was highest" (Kantar, 2026-02-05).
**GOOD:** a close-up of a steaming bowl of mie ayam filling 60% of a 4:5 frame, headline "Mie ayam Rp15.000", logo top-left.
**BAD:** a wide café interior with six small dishes, a 20-word headline, and the offer in small print at the bottom.

### P2. Brand early and clearly, not hidden in a corner at the end
**Rule.** The brand (logo, name, or a distinctive brand cue such as a colour or mascot) must be visible in the first glance, not only on a final frame or as a tiny watermark.
**Why.** An ad that is seen but not attributed builds a competitor's category, not the merchant. Recognition has to happen inside the short attention window.
**Evidence.** Google's ABCD guidance: "Brand early, often, and richly" (Google Ads Help, answer 14783551). Kantar Super Bowl 2026: early brand presence within 2 seconds was a success factor for 15 s and 30 s versions. System1's Test Your Ad Digital measures "Fluency" as brand recognition within the first two seconds, built for low-attention digital platforms (System1/LBB, 2023). The Kantar/Meta/CreativeX study found only **36%** of campaigns effectively integrated brand and product into the story (Kantar, 2024-11-14). Older mobile research (On Device Research/IAB UK, about 2017) found 88% of top-performing mobile ads had a logo in every frame vs 67% of bottom performers.
**GOOD:** the logo stamped at a size readable on a phone, on a calm area of the image, with the merchant name also in the headline or CTA ("Order at Warung Bu Sri").
**BAD:** a 40 px logo on a busy patterned background that disappears at feed size.

### P3. Design for the phone first: vertical-ish frames, big type, safe zones
**Rule.** Design at the size and ratio people actually see: 4:5 for feed, 9:16 for Stories/Reels/TikTok, 1:1 only where needed. Keep text and logo out of the zones where platform UI sits.
**Why.** Almost all Meta use is on phones; text that is fine on a desktop preview becomes unreadable at feed size, and anything under the Reels caption/CTA bar is covered.
**Evidence.** Meta Ads Guide (Facebook Feed image): 4:5, 1440x1800 recommended, 600x750 minimum, 30 MB max, primary text 50-150 characters, headline 27 characters. TikTok Help Center (creative best practices, localized versions, updated June 2025): 9:16, at least 720p, sound on, stay inside the UI safe zone. Reels safe zone of 14% top, 35% bottom, 6% sides is widely repeated but comes from secondary sources (unverified against Meta's own page).
**GOOD:** headline in the top third of a 9:16 frame, CTA above the bottom 35%.
**BAD:** a 1:1 design letterboxed inside 9:16, with the CTA button at the very bottom where the Reels caption covers it.

### P4. Show people and products up close
**Rule.** Prefer tight framing on the product or a person using it. A human face or a hand interacting with the food beats a wide scene.
**Why.** The brain processes a clear, close subject faster, and faces pull attention.
**Evidence.** Kantar/Meta/CreativeX (56,984 Meta creatives, 1,295 campaigns, 2024-11-14): ads with a human or eye contact scored **+81%** effectiveness; a single person with a visible face more than **+100%**; adoption only 31%. Google's ABCD Attract guidance: tight framing, show product or person clearly from non-obscure angles. Note: these effects were measured mostly on video; applying them to static is a reasonable extrapolation, not a measured result.
**GOOD:** a hand lifting a cheese pull from a pizza, product fills the frame.
**BAD:** an AI-drawn tabletop with a product the size of a coin in the middle distance.

### P5. Contrast and visual energy beat polish
**Rule.** High contrast between subject and background, bright readable colour, one focal point. For static, "dynamic" means a sense of motion or action (steam, pour, bite, splash), not clutter.
**Why.** Contrast is what survives a small screen and a fast scroll; dynamic visuals signal "something is happening".
**Evidence.** Google ABCD: "keep visuals bright and high-contrast across devices", avoid competing elements (Google Ads Help 14783551). Kantar/Meta/CreativeX: "visually dynamic" ads **+74%** effectiveness, adoption only 37% (2024-11-14).
**GOOD:** a golden fried chicken on a deep red background, white headline.
**BAD:** beige food on a beige table, light grey text.

### P6. Every ad needs one clear direction
**Rule.** One explicit next step (Order now, Book a table, Chat on WhatsApp), matching where the click goes, plus an offer or reason to act now where the merchant has one.
**Why.** Viewers do not infer the action; a specific CTA converts attention into a click.
**Evidence.** Google ABCD "Direct/Direction": "Ask them to take action", include a deliberate CTA, offers that create urgency (Google Ads Help 14783551; Think with Google ABCD PDF). Kantar validated the ABCD framework on 11,000+ ads and 180 creative features; Google's published claim, quoted on Kantar's page, is a **30%** lift in short-term sales likelihood and **17%** lift in long-term brand contribution for ABCD-following ads (Kantar case study, undated, about 2022).
**GOOD:** "Free es teh with any nasi box, today only. Order on WhatsApp".
**BAD:** "Experience the taste" with no action and no place to act.

### P7. Creative wears out per person: plan to replace, measured by performance not by calendar
**Rule.** Treat fatigue as a per-ad, per-audience signal (CTR falling, cost per result rising, Meta's "Creative fatigue" delivery label), and have fresh concepts ready before it hits. Do not hard-code a refresh interval.
**Why.** Each repeat exposure to the same creative is worth less.
**Evidence.** Analytics at Meta, "Creative Fatigue" (2023-05-10), as reported by a secondary source (the primary returned 403 to our fetch): mean prior exposures per impression **4.2** in 30 days; click likelihood decays roughly as (N+1)^-0.43; conversion likelihood about **45%** lower after four repeat exposures; similar decay across static, video and carousel; adding creative lifted conversion about **8%** in high-fatigue cases; the paper gives no day/week cadence. Meta's Marketing API exposes a creative_fatigue signal (LOW/MEDIUM/HIGH) and describes fatigue as falling CTR and rising cost per action. Practitioner cadences (every 1-2 weeks, 2-4 weeks, 14-21 days by spend) are heuristics and disagree.
**GOOD:** a merchant's set has 3 live concepts and 3 queued; when one drops, a new concept replaces it.
**BAD:** one ad run for two months to the same 5,000 local people.

### P8. Vary concepts, not cosmetics
**Rule.** In a set of 4-20 ads, each ad should differ in at least one big dimension: subject or dish, angle or message (price, taste, convenience, occasion, social proof), hook (face, close-up, offer-first, question), layout family, or format. Changing only colour, crop or headline word does not count.
**Why.** Meta's ranking (Andromeda era) and its new Creative diversity rating group visually similar ads and treat them as one; look-alikes split budget without adding new reach or learning.
**Evidence.** Meta's advice, per Marketing Brew (2026-09-28): "diversify your creative, test, and let the system optimize", diversification is a "longstanding best practice". Creative diversity rating (Low/Medium/High per ad set) compares images and video thumbnails for similarity, labelled "estimated and in development"; reported launch 2026-08-26 (secondary sources; Common Thread Collective). The same source states "Changing a color, crop, or headline on the same base asset does not register as diversity." Hard limits: one ad can hold up to 10 creative assets; an ad set holds at most 50 non-archived ads (Meta Marketing API, secondhand). No official Meta number of ads per ad set exists; 6-8, 8-15, 10-20+ are agency figures.
**GOOD:** 6 ads for a bakery: croissant close-up price-led; hand holding coffee + pastry "morning set"; shop front with owner's face; box of 6 "for the office"; customer quote over a cake; flat-lay of the menu "new this week".
**BAD:** the same croissant photo in six colour themes.

### P9. Test one question at a time, and long enough to mean something
**Rule.** A creative test compares concepts (or one variable) with enough time and results to separate signal from noise. Read the winner by cost per result, not likes.
**Why.** Small, short tests produce random winners; changing many things at once teaches nothing.
**Evidence.** TikTok recommends at least 7 days and at most 30 for split tests; Meta's Help Center is commonly cited for a 7-day minimum, but other secondary sources cite 2-30 days (unverified against Meta's page). Meta's API docs advise raising budget if test groups differ a lot in reach. Meta's AI background image generation is reported by Meta to lift CTR **11%** on average (self-reported, no sample given).
**GOOD:** two concepts, same audience and budget, run 7 days, compared on cost per WhatsApp chat.
**BAD:** five ads launched on Monday, the one with most likes on Tuesday declared the winner.

### P10. Creative quality is the largest lever, so QA it before spend
**Rule.** Every ad passes a fixed checklist before it is shown to the merchant or published.
**Why.** About half of an ad's short-term sales lift comes from the creative itself, more than targeting, reach or timing.
**Evidence.** NCSolutions/Nielsen meta-study: creative drove **49%** of sales lift (2017 edition, about 500 studies; 47% message quality + 2% context); the 2023 update again found nearly half (49%), with brand 21%, targeting 11%, recency 5% (NCS "Five Keys" e-book, 2023-08).

---

## 2. Numbers that matter

| Value | What | Source | Date | Status |
|---|---|---|---|---|
| 0.25 s | Exposure at which people recall mobile feed content above chance | Fors Marsh for Facebook, via ITWeb | 2016-02 | Secondhand, old |
| ~50% in first 3 s | Share of video ad recall impact in first 3 seconds | Facebook/Nielsen, via Motley Fool | 2016-03 | Secondhand, old, video |
| 2 s | Window for brand cue; System1 Fluency measures recognition in first 2 s | Kantar Super Bowl study; System1 Test Your Ad Digital | 2026-02-05; 2023 | Kantar verified (primary); System1 secondhand |
| 49% | Share of ad sales lift due to creative | NCSolutions meta-study | 2017, updated 2023 | Verified via NCS / MarketingCharts |
| 30% / 17% | Short-term sales likelihood / long-term brand lift for ABCD-aligned ads | Google claim quoted by Kantar, 11,000+ ads, 180 features | ~2022 | Google's claim, methodology not public |
| +81% / >100% | Effectiveness with a human / a single visible face | Kantar, Meta, CreativeX; 56,984 creatives | 2024-11-14 | Verified (primary); mostly video |
| +74% | Effectiveness of "visually dynamic" ads (adoption 37%) | same | 2024-11-14 | Verified (primary) |
| 36% | Campaigns that integrate brand and product well | same | 2024-11-14 | Verified (primary) |
| 4:5, 1440x1800, min 600x750, 30 MB | Facebook Feed image spec | Meta Ads Guide | fetched 2026-12-16 | Verified (primary) |
| 50-150 chars / 27 chars | Primary text / headline length | Meta Ads Guide | fetched 2026-12-16 | Verified (primary) |
| 9:16, >=720p, sound on | TikTok creative spec | TikTok Help Center (localized) | 2025-06 | Verified via TikTok pages |
| 14% top / 35% bottom / 6% sides | Reels safe zone | Secondary blogs citing Meta | 2025-2026 | Unverified |
| 4.2 | Mean prior exposures per impression, 30 days | Analytics at Meta "Creative Fatigue" | 2023-05-10 | Secondhand (primary blocked) |
| -45% | Conversion likelihood after 4 repeat exposures | same | 2023-05-10 | Secondhand |
| +8% | Conversion lift from adding creative in high-fatigue cases | same | 2023-05-10 | Secondhand |
| 10 / 50 | Max creative assets per ad / max non-archived ads per ad set | Meta Marketing API | current | Secondhand |
| >=20 ads, 20-30% budget to testing | Advantage+ shopping guidance | Meta, Nov 2024, via secondary | 2024-11 | Unverified |
| 7-30 days | Split-test duration | TikTok (min 7, max 30); Meta often cited at 7 days | 2025-2026 | TikTok secondhand; Meta unverified |
| +11% CTR | Meta AI background image generation | Meta via Social Media Today | ~2024-2025 | Meta self-reported, unverified |
| Low/Medium/High | Meta Creative diversity rating per ad set | Meta Ads Manager via Common Thread, Search Engine Land | reported 2026-08-26 | Launch date unverified |
| 5-10 words per second | Readable text overlay pace (video) | Third-party TikTok guides | 2026 | Unverified |

Not found and not invented: an official refresh cadence in days, an official number of ads per ad set, a measured best logo size or text share for static feed ads.

---

## 3. How it applies to a local merchant's ads

Static ad sets made by an ad tool are static: an AI image model draws a text-free picture, then code lays out headline, sub and CTA text boxes and stamps the merchant's logo. Merchants are mostly F&B and local businesses in Indonesia, India and the US. Formats are 1:1, 4:5, 9:16.

1. **The picture is the hook.** A static ad has no "first 3 seconds"; the image is the whole hook. Prompt the image model for one hero subject, close and large (the dish, a hand, a face with the food), bright and high-contrast, with a clean area reserved for text. Reject wide scenes and tiny products.
2. **Reserve text space in the prompt, then check it.** Because code places text after the image is drawn, the image must leave a calm zone where the headline and CTA box land. QA must check that text does not sit on the subject (covering the food) or on a busy area (unreadable).
3. **One layout per ratio, not one layout stretched.** 4:5 is the primary feed format; 9:16 needs text in the top two thirds and the CTA above the bottom safe zone (about 35% for Reels, unverified exact figure); 1:1 is a fallback. A 1:1 crop letterboxed into 9:16 is a fail.
4. **Logo must be readable at phone size and on a calm patch.** The stamp should sit where the background is plain, with enough contrast, and the merchant name should also appear in text (headline, sub or CTA) so the brand is clear even if the logo is a weak mark. Early, clear branding is the single most repeated finding across Kantar, Google and System1.
5. **Local language and local prices.** Headline in the language the customer reads (Bahasa Indonesia, Hindi/regional or English for India, English or Spanish for US), with local currency formats (Rp15.000, ₹120, $9.99). Short: the Meta headline field is 27 characters; on-image headlines should be shorter still.
6. **A pack must vary concepts.** When the ad tool produces a set of 4-20 ads for one merchant, vary the dish, the angle (price, taste, occasion, convenience, proof), the hook (close-up, face, offer-first) and the layout family. A ad set that only swaps colourways will likely be rated Low on Meta's Creative diversity rating and spend on one or two ads.
7. **Offer and action for local commerce.** F&B and local merchants convert on a concrete offer and a single action (Order on WhatsApp, Call, Visit, Book). Match the CTA to where the click goes.
8. **Refresh plan.** Local audiences are small, so frequency climbs fast and fatigue arrives sooner than for national brands. Plan queued concepts and replace on performance signals, not on a timer.

---

## 4. Checklist for an AI ad reviewer

Score each check pass/fail. A fail on 1, 2, 3, 4 or 11 should block the ad.

| # | Check (yes = pass) | Harm if it fails |
|---|---|---|
| 1 | At phone size (about 360 px wide), can the subject and the offer be understood in one glance? | The ad is scrolled past before anything registers; spend is wasted. |
| 2 | Is the headline fully legible: high contrast with what is behind it, not on a busy area, not cut off, spelled right, in the right language? | Unreadable or wrong text makes the ad useless and makes the merchant look careless. |
| 3 | Is the brand (logo, readable at feed size, and/or merchant name in text) visible without hunting? | The view builds nothing for the merchant; people do not know who to order from. |
| 4 | Do text boxes and logo avoid covering the main subject (the food or product)? | The product people would want is hidden; the ad loses its hook. |
| 5 | Is there one dominant subject, large in the frame (not a wide scene of many small things)? | No focal point; attention drains away. |
| 6 | Is there one clear CTA that matches the destination (WhatsApp, order, book, call)? | Attention does not turn into action; a mismatched CTA breaks trust. |
| 7 | Is there a concrete reason to act (price, offer, new item, occasion) where the merchant has one? | Generic copy ("Experience the taste") gives no reason to click. |
| 8 | For 9:16: is all key text and the CTA out of the top ~14% and bottom ~35%? For 4:5 and 1:1: is nothing within the outer edge where crops happen? | Platform UI covers the headline or CTA. |
| 9 | Is the ratio native (4:5 / 9:16 / 1:1 laid out for that frame), not a stretched, letterboxed or awkwardly cropped version? | Looks like an ad for a different screen; lower quality score and less reach. |
| 10 | Is the image free of AI artefacts: garbled or fake text in the picture, warped hands, wrong food anatomy, melted utensils, duplicate objects? | Looks fake; lowers trust in a food business especially. |
| 11 | Does the food or product shown match what the merchant actually sells, and are price and offer true to the merchant's input? | False advertising; customer complaints; platform policy risk. |
| 12 | Is the copy short: headline about 6 words or fewer on the image, no paragraphs on the image? | Text-heavy images read slowly and look like flyers. |
| 13 | Within a set: does this ad differ from every other ad in the set in at least one big dimension (subject, angle, hook, layout family), not only colour or headline? | Meta groups look-alikes; budget splits with no new learning; fatigue sooner. |
| 14 | Is the image bright and high-contrast enough to read on a phone in daylight? | Dull, muddy ads lose the scroll. |
| 15 | Is the logo stamp undistorted, correctly coloured, not pixelated and on a calm patch? | A broken logo damages the merchant's brand and their trust in the ad tool. |

---

## 5. Common mistakes

- **Desktop-sized thinking.** Small type and fine detail that vanish at feed size.
- **Late or tiny branding.** Logo as an afterthought watermark; brand name nowhere in the copy.
- **Wide, empty scenes.** AI models default to "a cosy café interior"; the product becomes a speck.
- **Text over the food.** Code places a text box on top of the hero dish because the image left no clean zone.
- **Text on busy backgrounds.** Headline over patterned tablecloth or a bright window.
- **Fake text in the AI image.** Garbled signage, menus or labels drawn by the image model, competing with the real headline. The prompt must forbid text and QA must catch what slips through.
- **AI anatomy and food errors.** Six-fingered hands, fused cutlery, impossible noodles, mismatched portions.
- **Showing food the merchant does not sell.** A generic burger for a nasi padang shop.
- **Cosmetic variation sold as a set.** Same image in five colours; Meta treats them as one ad.
- **Letterboxing one design into every ratio.** Black bars or a 1:1 floating in a 9:16 frame; CTA under the Reels UI.
- **No action or a vague one.** "Learn more" on an ad whose real action is "Order on WhatsApp".
- **Calling a winner too early.** One day of likes is noise.
- **Trusting blog numbers as platform rules.** "Meta says refresh every 7 days" and "6 ads per ad set" are not Meta guidance.

---

## 6. Sources

1. Kantar, "Kantar Super Bowl Ad Study: 15-Second Ads Match 30-Second Spots", 2026-02-05. https://www.kantar.com/north-america/company-news/kantar-super-bowl-ad-study-15-second-ads-match-30-second-spots
2. Kantar, "The New Era of Storytelling" (Kantar, Meta, CreativeX), 2024-11-14. https://www.kantar.com/north-america/company-news/the-new-era-of-storytelling
3. Kantar, "Validating Google's ABCD framework with the power of artificial intelligence", undated (~2022). https://www.kantar.com/Industries/Technology-and-Telecoms/Validating-Googles-ABCD-framework-with-the-power-of-artificial-intelligence
4. Google Ads Help, "ABCDs of effective video ads" (answer 14783551), current. https://support.google.com/google-ads/answer/14783551
5. Think with Google, ABCD framework / YouTube marketing success playbook, current. https://business.google.com/us/think/search-and-video/youtube-marketing-success-playbook/
6. Meta Ads Guide, Facebook Feed image specs, fetched 2026-12-16. https://www.facebook.com/business/ads-guide/update/image
7. Meta for Developers, creative fatigue ads webhook, current. https://developers.facebook.com/documentation/ads-commerce/marketing-api/ads-webhooks/creative-fatigue
8. Analytics at Meta, "Creative Fatigue: How advertisers can improve performance by managing repeated exposures", Medium, 2023-05-10 (primary blocked; figures via #9). https://medium.com/@AnalyticsAtMeta/creative-fatigue-how-advertisers-can-improve-performance-by-managing-repeated-exposures-e76a0ea1084d
9. UGC Vids, "Creative Fatigue: What Meta's Own Study Says vs What the Refresh-Cadence Blogs Say", 2026. https://ugcvids.ai/blog/creative-fatigue-what-metas-own-research-says
10. Marketing Brew, "Meta ad creative diversification best practices", 2026-09-28. https://www.marketingbrew.com/stories/meta-ad-creative-diversification-best-practices-advertiser-approach
11. Common Thread Collective, "Meta's New Creative Diversity Score Is Live in Ads Manager", 2026. https://commonthreadco.com/blogs/coachs-corner/metas-new-creative-diversity-score-is-live-in-ads-manager-what-ecommerce-brands-must-act-on-now
12. Search Engine Land, "Meta ads creative diversity", 2026 (not fetched, 403). https://searchengineland.com/meta-ads-creative-diversity-485751
13. TikTok Ads Help Center, "Creative best practices" (localized), updated 2025-06. https://ads.tiktok.com/help/article/creative-best-practices
14. TikTok for Business, "TikTok creative ultimate guide". https://ads.tiktok.com/business/en-US/blog/tiktok-creative-ultimate-guide
15. NCSolutions, "Five Keys to Advertising Effectiveness" e-book, 2023-08. https://info.ncsolutions.com/hubfs/2023%20Five%20Keys%20to%20Advertising%20Effectiveness/NCS_Five_Keys_to_Advertising_Effectiveness_E-Book_08-23.pdf
16. Nielsen, "When it comes to advertising effectiveness, what is key?", 2017. https://www.nielsen.com/insights/2017/when-it-comes-to-advertising-effectiveness-what-is-key/
17. MarketingCharts, "Creative Quality Has Biggest Impact on Ad Effectiveness", 2017. https://www.marketingcharts.com/television-80662
18. ITWeb, "Mobile content easier to consume, recall", 2016-02-05. https://www.itweb.co.za/article/mobile-content-easier-to-consume-recall/VKA3WwMdVeRvrydZ
19. Motley Fool, "Have a second? That may be all Facebook's video ads need", 2016-03-18. https://www.fool.com/investing/general/2016/03/18/have-a-second-that-may-be-all-facebooks-video-ads.aspx
20. LBB Online, "System1 launches Test Your Ad Digital, backed by Pinterest validation", 2023. https://lbbonline.com/news/system1-launches-test-your-ad-digital-backed-by-pinterest-validation
21. IAB UK / On Device Research and Celtra, "Mobile Creative Best Practice", ~2017. https://www.iabuk.com/sites/default/files/files/ODR%20Celtra%20Mobile%20Creative%20Best%20Practice%202017%5B1%5D.pdf
22. Social Media Today / Search Engine Land on Meta generative AI ad tools, 2024-2025. https://searchengineland.com/meta-generative-ai-tools-automated-video-branding-creative-ads-457221
23. Meta safe zones (secondary), Billo, 2026. https://billo.app/blog/meta-ads-safe-zones
