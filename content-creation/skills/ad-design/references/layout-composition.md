
# Layout and composition for static and short-video ads

**Summary.** An ad in a phone feed gets a glance, not a read. Layout decides what that glance picks up. The evidence points the same way across eye-tracking studies, platform guidance and recent ad-account data. Give the ad one focal point and one message. Let the picture stop the scroll and let large, high-contrast text carry the message. Make the brand visible early without letting it compete with the hook, and keep every key element inside the area each placement actually shows. Folk rules such as the rule of thirds and the Z-pattern are useful starting points with weak evidence behind them. Clutter, small or low-contrast text and content lost to platform UI have much stronger evidence against them. For Static ad sets made by an ad tool, where an AI model draws a text-free picture and code places the text and logo afterwards, the main risk is a mismatch between where the picture left calm space and where the code puts the words.


---

## 1. Principles

### P1. One focal point, one message per ad
**Rule.** Each ad gets one dominant subject (the dish, the product, the offer) and one idea. Everything else supports it or is removed.
**Why it works.** In a feed, the eye lands once and decides. Dense, scattered visual features split that landing and pull attention away from the brand. Organised richness, meaning a deliberate composition with depth and detail around one subject, does not have this cost.
**Evidence.** Across 249 eye-tracked ads, *feature complexity* (dense, scattered visual detail) reduced attention to the brand and made attitudes to the ad worse. *Design complexity* (elaborate but organised creative) improved attention to the picture and the ad, comprehension and attitude (Pieters, Wedel & Batra, *Journal of Marketing* 74(5), 2010). Google's ABCD guidance says "keep messaging simple and avoid overloading the ad" (Google Ads Help 14783551).
**Good:** one burger, close up and filling about half the frame, with "Double smash, Rp 35k" in clean space above it.
**Bad:** burger, fries, drink, three offers, a QR code, opening hours and a mascot, all at similar size.

### P2. The picture stops the scroll, text size carries the message, the brand passes attention on
**Rule.** Use a strong picture to stop the scroll, then make the headline large enough to be read in a glance. Making the picture bigger is not how you get more attention.
**Why it works.** A picture captures the eye at almost any size. Text gets attention roughly in proportion to its area. The brand element is best at sending the eye on to the other elements.
**Evidence.** In 1,363 print ads tested with infrared eye tracking on more than 3,600 consumers, pictorials drew attention regardless of their size. Text drew attention in proportion to its surface size, and only larger text raised attention to the whole ad. The brand element was the most effective at moving attention to the other elements (Pieters & Wedel, *Journal of Marketing* 68(2), 2004, abstract). One caveat: in a later study of retail feature ads (1,100+ ads), text did little to attract attention (Pieters, Wedel & Zhang, *Management Science* 2007). Text earns its space when it is short and large, not when it is long.
**Good:** a full-bleed dish photo with a five-word headline set large, about a sixth of the frame height.
**Bad:** a photo that fills the frame and a headline squeezed into a thin strip at body-text size.

### P3. Build the hierarchy with size, contrast and position, not with a reading path you assume
**Rule.** Decide the order (1 hero visual, 2 headline, 3 offer or CTA, 4 logo) and make each level clearly bigger or stronger than the next. Do not rely on viewers reading in an F or Z.
**Why it works.** NN/g found the F-pattern is what people fall back on when a page gives the eye *no strong cues*. Good design overrides it. The Z-pattern for single images has no eye-tracking study behind it that we could find. Size and contrast are the cues the eye follows.
**Evidence.** NN/g, "F-Shaped Pattern of Reading on the Web" (2006, updated 2017): the F-pattern is the default without strong cues, and good design can prevent it. For image-heavy layouts NN/g lists zigzag and exhaustive patterns too. The Z-pattern appears only in secondary design blogs, so treat it as **unverified** for ads.
**Good:** headline at about 2.5 to 3 times the size of the support line, and a CTA pill that is small but high in contrast.
**Bad:** headline, sub-line and CTA all within 20% of each other in size, so nothing leads.

### P4. Show the brand early and clearly, but never let it fight the hook
**Rule.** For video, the brand or product appears in the first 2 seconds and stays present. For statics, the logo is always present and readable on a phone, sits in a consistent corner, and stays smaller than the headline.
**Why it works.** People who scroll past after one second still take away the brand if it was visible. A logo that competes with the hook lowers stopping power.
**Evidence.** Kantar, reported at Cannes 2026: showing and saying the brand within the first two seconds gave the largest gains in brand recognition, yet nearly four in ten creator ads still brand late (MI-3, 2026-07-01, secondary). Google/Kantar ABCDs: "introduce your brand or product from the start and maintain that presence". Ads that follow the ABCDs were linked to a 30% lift in *modelled* short-term sales likelihood (Google Ads Help, citing Google/Kantar, Apr 2021). Pieters & Wedel (2004): the brand element passes attention on to other elements.
**Good:** small logo, top-right on 1:1 and 4:5, or in the upper-middle band on 9:16, readable at thumbnail size.
**Bad:** no logo at all, or a logo as large as the headline sitting in the centre.

### P5. Text must be readable at phone size against its own background
**Rule.** Every text element passes a contrast check against the actual pixels behind it, and is large enough to read on a phone in a feed.
**Why it works.** Most ad views are on a phone at arm's length and last about one to two seconds. Low contrast or small text is not seen at all.
**Evidence.** WCAG 2.2 SC 1.4.3 sets 4.5:1 for normal text and 3:1 for large text (18pt / about 24 CSS px regular, or 14pt / about 18.7 px bold) (W3C). These are accessibility floors, not ad research, but they are the best objective threshold available. ABCD: keep visuals "bright and high-contrast so they work on every device". A Facebook-commissioned test (Fors Marsh, around 2016) found an average of 1.7 seconds of attention per feed item on mobile and 2.5 seconds on desktop (secondary sources only; old).
**Good:** white condensed headline on a dark, plain table surface, contrast about 10:1.
**Bad:** white headline over a bright, busy market scene, with contrast varying from 1.5:1 to 6:1 across the letters.

### P6. Negative space is a placed part of the design, not something left over
**Rule.** Plan a quiet area (sky, wall, table, plain backdrop) where the text will sit, and leave a margin around the subject. Text never overlaps the subject's key details (face, food surface, product label).
**Why it works.** Calm space lets the text be read without a panel or a gradient. It also separates the levels of the hierarchy, and a separated subject is seen faster.
**Evidence.** This follows from P1 (feature complexity hurts) and P5 (contrast). We found no study that measures an ideal share of negative space, so any percentage would be **unverified**. the ad tool's own ad-set writer already requires full-bleed photos with type set on open space the scene was composed to leave free.
**Good:** dish in the lower 60% of a 4:5 frame, and the top 30% a plain dark wall carrying the headline.
**Bad:** subject centred and filling the frame edge to edge, so the headline sits on the food.

### P7. Design for the crop: every placement hides different parts of the frame
**Rule.** Keep all key elements inside each placement's safe zone. Build a separate layout for each ratio; do not scale one layout to fit them all.
**Why it works.** Profile icons, captions, CTA buttons and grid crops cover the edges. Anything in those areas is lost, or worse, half-covered.
**Evidence.** Meta Ads Guide, Instagram Reels image: leave "approximately 14% at the top, 35% at the bottom and 6% on each side" clear of text, logos and key elements, at 1440x2560 (fetched 2026-12-16). Meta's Feed specs recommend 4:5 at 1440x1800 for both Facebook and Instagram. For feed formats Meta gives only a general instruction to keep the bottom and side edges free of key elements (Instagram help, quoted by terrads.com, 2026-10-28). Since January 2025 the Instagram profile grid shows posts cropped to 3:4, so a 4:5 post loses thin strips at the sides in the grid view (Buffer, Planoly, secondary).
**Good:** the 9:16 version puts headline and offer in the band from 14% to 65% of the height, and the logo inside the 6% side margins.
**Bad:** the 1:1 layout stretched to 9:16, with the CTA in the bottom 35% under Meta's caption and button.

### P8. For food and local products: close, appetising, in use
**Rule.** Show the product close up, at its most appetising angle, ideally being eaten, held or poured. If a person appears, they look at or use the product rather than looking at the camera.
**Why it works.** Food shown close up is judged tastier. A person eating cues the viewer to imagine eating. A face looking at the product steers the viewer's eye to the product.
**Evidence.** Proximal (close-up) food depictions are expected to taste better (IE Insights summary of the research). Ad images with a model about to eat raised desire and intake (Palcu, Haasova & Florack, *Appetite*, 2019). Faces with averted gaze raised attention to the banner's text and product, while direct gaze held attention on the face and weakened memory for the brand (Sajjacholapunt & Ball, *Frontiers in Psychology*, 2014). Gaze towards the product raised purchase intention (Palcu, Sudkamp & Florack, *Frontiers in Psychology*, 2017). Kantar (secondary, via Superside): showing the product in use lifts brand affinity.
**Good:** a hand lifting noodles with chopsticks, steam visible, close crop.
**Bad:** a wide shot of the restaurant interior where the dish is a small object on a far table.

### P9. The rule of thirds is a starting point, not a requirement
**Rule.** Off-centre placement of the subject is a useful default because it leaves space for text. A centred subject is fine when the text goes above or below it. Judge balance (visual weight on both sides), not grid lines.
**Evidence.** Amirshahi et al. (*Art & Perception*, 2014) found no general preference for images that follow the rule of thirds, as summarised by Abeln et al. (2016). A small eye-tracking study found experts, but not novices, looked longer at rule-of-thirds images (Torabi & Teeravarunyou, 2021, n=30). Evidence is thin.
**Good:** dish at the lower-right third crossing, headline in the upper-left calm area.
**Bad:** a reviewer failing an ad only because the subject is centred, when the hierarchy and contrast are clear.

### P10. Choose the layout pattern by the ad's job
**Rule.** Pick the pattern for the job, not for variety.
- **Hero product:** awareness and new menu items. One large subject, short headline.
- **Offer card / offer-first:** promotions. The price or discount is the hero, the product second.
- **Before/after, testimonial, demo:** consideration, where proof is the point.
- **Split (image one side, text the other):** when the photo has no calm area. Works in 1:1 and 16:9; weak in 9:16.
- **Collage / grid:** menus and variety. High clutter risk; keep it to 3 or 4 tiles and one headline.
**Evidence.** Motion's 2026 benchmark (about $1.3bn spend, its customers' Meta accounts) reports offer-first banners at 29.3% of spend from 21.9% of creatives, with an 8.6% hit rate. In the same report before/after and "us vs them" have lower hit rates (about 6%). These figures come from a secondary write-up and a garbled table, so treat them as **unverified**. Motion's format guide places Demo, Before & After, Testimonial and Listicle in the mid-funnel.

---

## 2. Per-ratio layout notes

| Ratio | Where it runs | Layout guidance |
|---|---|---|
| **1:1** (1080x1080) | Feed, carousel, PMax | Compact. Headline top or bottom third, subject opposite. Split layouts work. Keep the bottom and side edges clear (Meta feed guidance). |
| **4:5** (1440x1800 recommended) | Meta feed default | Extra height: put the headline in the top 25 to 30% and the subject below it. Keep key items out of the outer side strips, because the 3:4 profile grid crops them. |
| **9:16** (1440x2560) | Reels, Stories | Content band from 14% to 65% of the height. Headline in the upper part of that band; the offer can sit just above 65%. Nothing in the 6% side margins. The subject can be larger because the frame is tall. |
| **16:9 / 1.91:1** (1200x628 for PMax) | YouTube, Display, PMax landscape | Wide: use a split layout, with the subject on one side and text on the other. Google may crop 1.91:1 towards 1:1 and 4:5, so keep the subject near the centre (secondary sources). |

---

## 3. Numbers that matter

| Value | What it is | Source, date | Status |
|---|---|---|---|
| 14% top, 35% bottom, 6% each side | Keep clear on 9:16 Reels (and now Stories) | Meta Ads Guide, Instagram Reels image, fetched 2026-12-16 | Verified (primary) |
| 269 px top, 672 px bottom, 65 px sides | The same zone at 1080x1920 | Calculated from Meta's %, matches terrads.com 2026-10-28 | Verified (calculation) |
| Bottom 40% | Clear area for Reels ads with a disclaimer | terrads.com quoting Meta help, 2026-10-28 | Unverified (secondary) |
| 14% top, 20% bottom | Older Stories safe zone still shown on some Meta pages | terrads.com, 2026-10-28 | Unverified (secondary) |
| 4:5, 1440x1800 | Recommended Feed image, Facebook and Instagram | Meta Ads Guide, FB Feed and IG Feed, fetched 2026-12-16 | Verified |
| 9:16, 1440x2560 | Recommended Reels image | Meta Ads Guide, fetched 2026-12-16 | Verified |
| Headline 27 characters; primary text 50 to 150 | FB Feed copy recommendation (copy fields, not on-image text) | Meta Ads Guide, FB Feed image, fetched 2026-12-16 | Verified |
| Headline 40; primary text 125 | IG Feed copy recommendation | Meta Ads Guide, IG Feed image, fetched 2026-12-16 | Verified |
| 4:5 vs 1:1: CPM 1.39x, link CTR 1.04x, cost per result 1.00x | Median within-brand comparison, 16 US brands, 151 vs 166 ads | Biddy, 2026-10-28 (Jul to Oct 2026 data) | Verified source; one agency's data, all placements combined |
| "Under 20% text performs better" | Meta's long-standing recommendation; the 20% rule itself was retired in 2020 | Third parties quoting Meta help | Unverified (Meta page not retrieved) |
| 1.91:1 1200x628; 1:1 1200x1200; 4:5 960x1200 | Performance Max image sizes | Several 2026 third-party guides | Unverified against Google Help |
| 1,363 ads, 3,600+ consumers | Pieters & Wedel eye-tracking base: text attention grows with text area | *J. Marketing* 68(2), 2004 | Verified (abstract) |
| 249 ads | Feature complexity hurts brand attention; design complexity helps | Pieters, Wedel & Batra, *J. Marketing* 74(5), 2010 | Verified (abstract) |
| 4.5:1 / 3:1 | Minimum text contrast, normal / large (24 px, or 18.7 px bold) | W3C WCAG 2.2 SC 1.4.3 | Verified (accessibility standard, not ad research) |
| First 2 seconds | Brand shown and said in this window gave the largest brand-recognition gain | Kantar via MI-3, 2026-07-01 | Secondary |
| 30% / 17% | Modelled short-term sales likelihood / long-term brand contribution lift for ABCD-compliant ads | Google Ads Help 14783551, citing Google/Kantar Apr 2021 | Verified source; modelled, not measured |
| 1.7 s mobile / 2.5 s desktop | Average attention per Facebook feed item | Fors Marsh for Facebook, around 2016, via MERGE 2017 | Secondary, old |
| 3:4 | Instagram profile grid crop since Jan 2025 | Buffer, Neal Schaffer, 2025 | Secondary |
| 8.6% hit rate; 29.3% of spend from 21.9% of creatives | Offer-first banner, Motion 2026 benchmark | Secondary write-up | Unverified |

No source we found gives an evidence-based ideal for headline word count on the image, the share of the frame the subject should fill, or the share of negative space. Any such number is **unverified**.

---

## 4. How it applies to a local merchant's ads

ad set statics: an AI image model draws a **text-free** picture, then code places the headline, sub-line and CTA boxes and stamps the merchant's logo. The merchants are F&B and local businesses in Indonesia, India and the US, and the formats are 1:1, 4:5 and 9:16.

1. **Text space is a contract between the prompt and the code.** The image prompt must name where the calm area goes, *per ratio*: for 9:16 the upper-middle band (14% to 50% of the height), for 4:5 the top 25 to 30%, for 1:1 a top or bottom third. The code must then place text only there. The writer already asks for open space in the scene description. The missing step is checking that the model actually left it.
2. **Measure, don't assume, the background under each text box.** the ad tool bans panels, bands and gradient overlays, so contrast depends entirely on the picture. Code should sample the pixels under each box (luminance spread and mean) and compute contrast for the chosen text colour. If the area fails 4.5:1 (3:1 for large headline text) or is busy, move the box, switch the text colour, or regenerate. This is the biggest layout risk in this pipeline.
3. **One layout per ratio, not one scaled layout.** Keep separate box coordinates for 1:1, 4:5 and 9:16. The 9:16 layout must leave the bottom 35% and top 14% empty of text, logo and CTA, because Meta's own CTA button and caption sit there.
4. **Logo placement:** a consistent corner on 1:1 and 4:5 (top-right or top-left, inside the margin). On 9:16, inside the 14% top line and the 6% side margins, so it is not under the profile icon. Size: clearly smaller than the headline but readable at thumbnail size. Check that the logo is on a calm area, as for text.
5. **F&B subject:** prompt for close crops of the hero dish, steam, texture and hands in use. Avoid wide room shots. If a person appears, their gaze goes to the food. One dish per ad unless the layout is a collage.
6. **Offer-led merchants** (a common case for local promotions): the price or discount is the headline and the product is the picture. One offer per ad.
7. **Language and script (judgement, not evidence):** Bahasa Indonesia headlines often run longer than English ones for the same idea, and Devanagari and other Indic scripts need more height per line. Size text boxes by script, and keep the 6-word cap where possible, but test that the box fits rather than shrinking text below the large-text threshold. Leave room for local currency formats (Rp 35.000, ₹299).
8. **Copy that belongs in Meta's fields stays out of the image.** Long descriptions go in the primary text field. The image carries the hook, offer and logo only. Meta adds its own CTA button, so an on-image CTA is optional and small.
9. **Video (short video):** the brand or product appears within 2 seconds. Supers follow the same 9:16 safe zone. One message per scene.

---

## 5. Checklist for an AI ad reviewer

Each check is yes/no. A "no" means the ad fails that check.

1. **Is there exactly one dominant focal subject?** Harm if no: the eye has no landing point, the scroll continues, and brand attention drops (P1).
2. **Does the ad carry one message (one offer or one idea)?** Harm: nothing is remembered and the offer is unclear.
3. **Is the headline the largest text, and clearly larger than the sub-line and CTA?** Harm: no hierarchy, so nothing gets read in the 1 to 2 second glance.
4. **Does every text box pass contrast against the pixels behind it (4.5:1, or 3:1 for large text)?** Harm: the message is invisible on a phone.
5. **Is all text, the logo and the CTA inside the placement's safe zone (9:16: 14% top, 35% bottom, 6% sides)?** Harm: covered by the profile icon, caption or CTA button, or cropped away.
6. **Does no text or logo overlap the subject's key detail (face, food surface, product label)?** Harm: damages the hero image and the appetite appeal.
7. **Is the logo present, readable at thumbnail size, and smaller than the headline?** Harm: no brand recall, or a logo competing with the hook.
8. **Is the hero product shown close enough to see its texture (food) or detail (product)?** Harm: weak appetite appeal; the product reads as background.
9. **Is the image free of model-drawn text, fake lettering, signs or watermarks?** Harm: garbled text looks fake and clashes with the code-set headline.
10. **Is the image free of AI artefacts (extra fingers, melted cutlery, warped plates, impossible food)?** Harm: loss of trust; a cheap, "AI" look.
11. **Was this layout built for this ratio, rather than another ratio stretched or letterboxed?** Harm: empty bands, cropped subject, text in dead zones.
12. **Is the on-image text short (headline 6 words or fewer, total on-image words about 15 or fewer)?** Harm: unread text; Meta's recommendation favours less on-image text. (The 15-word figure is a working cap, **unverified**.)
13. **For video: does the brand or product appear within the first 2 seconds?** Harm: viewers who scroll early leave with no brand.
14. **Does the offer, price or claim match the merchant's real data?** Harm: a false promise to the customer; policy risk.

---

## 6. Common mistakes

- **Text on the busiest part of the picture.** The usual cause is the code placing boxes in fixed positions without checking what the model drew there.
- **One layout stretched to every ratio.** The CTA lands under Meta's button on 9:16, or the subject is cropped in the 3:4 grid.
- **Everything the same size.** Headline, price, sub-line, logo and CTA at similar weight, so there is no entry point.
- **Too many elements.** Several dishes, several offers, opening hours, address, QR code and social icons. This is feature complexity and it lowers brand attention.
- **Logo too big or missing.** Either way brand recall suffers.
- **Wide shots of food.** The dish is too small to look appetising.
- **Direct-gaze model as the hero.** The viewer looks at the face and misses the product and text.
- **Small text that only works at full size on a desktop preview.**
- **AI-specific:** the model draws its own text or fake signage despite the prompt; the subject is centred and fills the frame so no calm space is left; inconsistent light between product and background; extra or merged fingers; food with impossible texture; the same stock-like composition repeated across a whole ad set; logos or brand marks hallucinated into the scene.
- **Treating rule of thirds or Z-pattern as pass/fail.** Both are heuristics with weak evidence; hierarchy and contrast matter more.

---

## 7. Sources

1. Meta Ads Guide, Instagram Reels image specs. Meta, fetched 2026-12-16. https://www.facebook.com/business/ads-guide/update/image/instagram-reels
2. Meta Ads Guide, Facebook Feed image specs. Meta, fetched 2026-12-16. https://www.facebook.com/business/ads-guide/update/image
3. Meta Ads Guide, Instagram Feed image specs. Meta, fetched 2026-12-16. https://www.facebook.com/business/ads-guide/update/image/instagram-feed
4. Meta Business Help, text overlays and safe zones in Stories and Reels (body not retrievable). https://www.facebook.com/business/help/980593475366490
5. "Meta ads safe zones in 2026: 14% top, 35% bottom, 6% sides". terrads.com, 2026-09-14, updated 2026-10-28. https://terrads.com/blog/meta-safe-zones-are-percentages
6. "4:5 vs 1:1 Meta Ads: Which Aspect Ratio Performs Better? (2026 Data)". Biddy, 2026-10-28. https://www.biddyco.com/blog-posts/4x5-vs-1x1-meta-ads
7. About the ABCDs of effective video ads. Google Ads Help, citing Google/Kantar Apr 2021. https://support.google.com/google-ads/answer/14783551
8. Validating Google's ABCD framework with AI. Kantar. https://www.kantar.com/north-america/industries/technology-and-telecoms/validating-googles-abcd-framework-with-the-power-of-artificial-intelligence
9. Kantar and System1 on creator ads (brand in the first 2 seconds). MI-3, 2026-07-01. https://www.mi-3.com.au/01-07-2026/improving-odds-creator-led-brand-ads-system1-kantar-show-creator-effectiveness-limited
10. Kantar Super Bowl ad study, 15s vs 30s. Kantar, 2026. https://www.kantar.com/north-america/company-news/kantar-super-bowl-ad-study-15-second-ads-match-30-second-spots-in-brand-impact-across-streaming-and-social-platforms
11. Pieters & Wedel, "Attention Capture and Transfer in Advertising: Brand, Pictorial, and Text-Size Effects", *Journal of Marketing* 68(2), 2004. https://cir.nii.ac.jp/crid/1362825894564575360
12. Pieters, Wedel & Batra, "The Stopping Power of Advertising: Measures and Effects of Visual Complexity", *Journal of Marketing* 74(5), 2010. https://research.tilburguniversity.edu/en/publications/the-stopping-power-of-advertising-measures-and-effects-of-visual-
13. Pieters, Wedel & Zhang, "Optimal Feature Advertising Design Under Competitive Clutter", *Management Science* 53(11), 2007. https://pubsonline.informs.org/doi/abs/10.1287/mnsc.1070.0732
14. NN/g, "F-Shaped Pattern of Reading on the Web: Misunderstood, But Still Relevant". Nielsen Norman Group, 2006, updated 2017. https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/
15. W3C, Understanding SC 1.4.3 Contrast (Minimum), WCAG 2.2. https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
16. Sajjacholapunt & Ball, "The influence of banner advertisements on attention and memory: human faces with averted gaze can enhance advertising effectiveness", *Frontiers in Psychology*, 2014. https://clok.uclan.ac.uk/id/eprint/13559/1/Frontiers%20-%20Ball%202014.pdf
17. Palcu, Sudkamp & Florack, "Judgments at Gaze Value: Gaze Cuing in Banner Advertisements", *Frontiers in Psychology*, 2017. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5454066/
18. Palcu, Haasova & Florack, *Appetite*, 2019 (models about to eat). https://soko-psy.univie.ac.at/fileadmin/user_upload/p_soko_psy/Files/Florack_Publications/Palcu_Haasova_Florack_2019_Appetite.pdf
19. "Indulgent Foods, Up Close & Tasty". IE Insights. https://www.ie.edu/insights/articles/indulgent-foods-up-close-tasty/
20. Amirshahi et al., rule of thirds, *Art & Perception*, 2014. https://uniklinikum-jena.de/anatomie1_media/Inhalte/AmirshahiARTP2014-font-1.pdf
21. Abeln, Redies et al., "Preference for well-balanced saliency in details cropped from photographs", *Frontiers in Human Neuroscience*, 2016. https://www.frontiersin.org/articles/10.3389/fnhum.2015.00704/full
22. Torabi & Teeravarunyou, rule-of-thirds eye tracking, 2021. https://soad.kmutt.ac.th/wp-content/uploads/2021/06/2021INTC3.pdf
23. "Seconds matter, especially in news feeds" (Fors Marsh for Facebook). MERGE / AllAccess, 2017. https://www.allaccess.com/merge/archive/26072/seconds-matter-especially-in-news-feeds
24. Motion, Creative Benchmarks Report 2026. https://content.motionapp.com/hubfs/Benchmarks-Report-2026.pdf
25. Motion, Visual ad formats library. https://motionapp.com/library/formats/
26. "Instagram's Grid Just Changed". Buffer, 2025. https://buffer.com/resources/instagram-grid/
27. "Facebook removes the 20% text limit on ad images". Search Engine Journal, 2020. https://www.searchenginejournal.com/facebook-removes-the-20-text-limit-on-ad-images/381844/
28. "Performance Max Creative Specs" (secondary, PMax ratios and crop). https://www.themarketingcalc.com/guides/performance-max-creative-specs
