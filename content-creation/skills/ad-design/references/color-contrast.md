
# Colour and contrast in ads

**Summary.** Colour does two jobs in a static ad: it makes the words readable, and it makes the ad noticeable and recognisable in a feed. The first job has hard, measurable rules (WCAG contrast ratios, and the newer APCA method). The second has much weaker evidence than most marketing blogs claim: peer-reviewed reviews call colour psychology "nascent", and the popular "red makes you hungry, blue kills appetite" claim did not hold up in a controlled test with 448 people. For the ad tool the practical rules are: measure the contrast of every text box against the real pixels under it, give each colour one role (background, text, accent, call to action), keep food in its natural colours, use the merchant's brand colours as the accent rather than painting the whole frame, and treat seasonal palettes as an accent layer that must still pass the contrast checks.



---

## 1. Principles

### P1. Every piece of text must pass a measured contrast ratio against what is actually behind it
- **Rule.** Small text (sub-line, price, fine print) needs at least 4.5:1 against its background. Large text (headline) needs at least 3:1. Measure against the worst pixels under the text box, not the average colour of the image.
- **Why it works.** Contrast ratio is computed from relative luminance (lightness), which is what the eye uses to separate letter shapes from the ground. The 4.5:1 figure is 3:1 (the ISO/ANSI minimum for normal vision) multiplied by 1.5, the contrast-sensitivity loss that goes with 20/40 vision, roughly the typical acuity at age 80. Phones in sunlight, small sizes and fast scrolling all cut effective contrast further.
- **Evidence.** W3C, Understanding SC 1.4.3 Contrast (Minimum), WCAG 2.2: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html . Ratios are not rounded: 4.499:1 fails.
- **GOOD:** white headline on a dark navy band, 15:1. **BAD:** white text on a bright yellow burst (#FFC20E), 1.6:1, or white on orange (#F28C28), 2.5:1. Dark text (#1A1A1A) on the same orange is 7.1:1.

### P2. Text over a photo needs a fix built in, not luck
- **Rule.** When code places text on an AI-drawn picture, it must either place the text in a calm, even area of the image, or add a scrim (gradient), solid band, semi-opaque box or blur behind it, and then re-measure.
- **Why it works.** A photo has many luminances under one line of text. The average may pass while the brightest highlight behind one word fails. A scrim narrows the range of luminance behind the letters.
- **Evidence.** Nielsen Norman Group, "Text Over Images" (2015, reviewed 2026-01-13): darken, radial gradient, blur, bottom placement, semi-opaque box (example raised from 30% to 50% opacity), text shadow, and "design for the worst case", then verify 4.5:1 / 3:1: https://www.nngroup.com/articles/text-over-images/ . W3C lists background images without enough contrast as failure F83 (same 1.4.3 page).
- **GOOD:** headline on a bottom dark gradient over a burger photo, measured 6:1 at the brightest point. **BAD:** white headline across a steam-lit, half-white plate where two letters vanish.

### P3. Give each colour one job: background, text, accent, call to action
- **Rule.** Decide roles first. One background (or the photo), one text colour that contrasts with it, one brand accent, and one call-to-action colour that appears nowhere else in the frame.
- **Why it works.** An item that differs from everything around it is noticed and remembered more (the isolation or von Restorff effect; colour is one of the ways to make an item distinct). If the CTA colour is also used for the headline, the logo and a border, it no longer stands out.
- **Evidence.** von Restorff effect overview and the font-colour finding (Cimbalo and Brink, 1982) via https://en.wikipedia.org/wiki/Von_Restorff_effect and https://lawsofux.com/von-restorff-effect . The effect in ads is real but not universal: one study found it for strong slogans and not weak ones (same Wikipedia page). Treat it as a mechanism, not a guaranteed lift.
- **GOOD:** cream background, dark brown text, brand red only on the CTA button. **BAD:** brand red on headline, price burst, CTA and logo, so nothing leads.

### P4. The CTA must be the highest-contrast small element in the frame
- **Rule.** CTA label against its button fill: at least 4.5:1 (or 3:1 if the label is large). Button fill against the surrounding background: at least 3:1, so the button reads as a shape.
- **Why it works.** People need to see that the shape is a button and read the words on it. W3C's non-text contrast rule asks 3:1 for the visual cue that identifies a control.
- **Evidence.** W3C, Understanding SC 1.4.11 Non-text Contrast: https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html . (Applying 1.4.11 to a picture of a button in an ad is our adaptation; the ad CTA is not a live control.)
- **GOOD:** black label on a yellow button (13:1) over a dark photo. **BAD:** white label on a lime button (1.4:1); a pale button on a pale background that looks like a caption.

### P5. Contrast is about lightness, not hue; never rely on red vs green alone
- **Rule.** Two colours of similar lightness do not contrast, however different their hues look. Check pairs in greyscale. Never carry meaning (sale price vs old price, "new" tag) only by red vs green.
- **Why it works.** Christmas red (#C8102E) on Christmas green (#00843D) is 1.2:1: almost the same lightness. About 8% of men and 0.4% of women of European ancestry have red-green colour deficiency (lower rates in Chinese and Japanese men), so for them the pair is close to invisible.
- **Evidence.** Birch 2012, "Worldwide prevalence of red-green color deficiency", JOSA A (via PubMed record https://pubmed.ncbi.nlm.nih.gov/22472762/ ; abstract figures as summarised by search, the page itself was not readable). Ratio computed with the WCAG formula.
- **GOOD:** gold (#FFD700) "Selamat Hari Raya" on deep green: 3.4:1, fine for a large headline only; white on the same green: 4.8:1, fine for small text. **BAD:** red text on green, any size.

### P6. Keep food in its own natural colour; do not tint it to "trigger appetite"
- **Rule.** Do not recolour or heavily grade the food. Pick the background colour for contrast and brand, not for a supposed appetite effect.
- **Why it works.** Colour is the main cue people use to predict how food will taste; a wrong colour signals a wrong taste (or spoilage) and disappoints.
- **Evidence.** Schlintl and Schienle, Frontiers in Psychology, 2020 (448 women, two experiments): red, blue and black-and-white versions of sweet foods all lowered wanting compared with the original colour; red did not raise it. Red, blue and grey backgrounds made no difference compared with white. https://www.frontiersin.org/articles/10.3389/fpsyg.2020.589826/full . Spence, "On the psychological impact of food colour", Flavour 2015: colour is "the single most important product-intrinsic sensory cue" for taste expectations; mismatches cause negative disconfirmation. https://ora.ox.ac.uk/objects/uuid:cb02358e-38f9-40ce-bf1e-d2b139b421ff . Limits: female students, images not real food, self-report.
- **GOOD:** golden fried chicken with true browns on a dark slate background. **BAD:** an AI image where rice turns teal under a "cool" grade, or a burger pushed to orange.

### P7. Treat colour-psychology claims as weak; use colour for recognition and context
- **Rule.** Do not justify a colour with "red means urgency" or "blue means trust" as if proven. Use the merchant's own brand colours (recognition) and colours the context makes meaningful (season, cuisine, sale).
- **Why it works.** Colour meaning depends on context: blue on a ribbon means first place, blue on meat means it is off (Elliot and Maier's colour-in-context theory).
- **Evidence.** Elliot, Frontiers in Psychology 2015: the field "is at a nascent stage of development"; "it is premature to offer any bold theoretical statements"; many studies are underpowered and poorly colour-controlled. https://www.frontiersin.org/articles/10.3389/fpsyg.2015.00368/full . Elliot and Maier, Annual Review of Psychology 2014: https://pubmed.ncbi.nlm.nih.gov/23808916/ . Labrecque and Milne 2012 ("Exciting red and competent blue", JAMS 40:711-727) found hue, saturation and lightness shift perceived brand personality and likability across four studies, which supports using colour deliberately but not one-size rules: https://link.springer.com/article/10.1007/s11747-010-0245-y (full text not read; details beyond the title and abstract unverified). The often-quoted "62-90% of judgments are based on colour alone" comes from a 2006 literature review (Singh, Management Decision 44(6)), not a measurement, and is often misquoted as "purchase decisions": https://www.emerald.com/md/article-abstract/44/6/783/283364/Impact-of-color-on-marketing .
- **GOOD:** "use the cafe's teal and cream so regulars recognise it". **BAD:** "use red because red makes people hungry".

### P8. Seasonal palettes are an accent layer that still passes contrast
- **Rule.** Add the season through accent colours and motifs while the brand and the contrast rules stay. Match the season to the market.
- **Why it works.** Season colours signal "this is for now" fast, but they are crowded (every advertiser uses red in December and Lunar New Year) and several classic pairs have poor contrast (red on green 1.2:1, gold on red 4.2:1).
- **Evidence (practice, not studies).** Lunar New Year: red for luck and prosperity, with gold (Partipost guide: https://www.partipost.com/resources-guides-singapore/embracing-the-power-of-red-a-strategic-guide-for-lunar-new-year-marketing). Lebaran / Idul Fitri in Indonesia: green as the default, gold as the accent, ketupat as the motif (search summary of IDN Times and JawaPos coverage; https://worldbranddesign.com/?p=217166 for ketupat packaging). Diwali: gold, red, orange, yellow, deep maroon, marigold flowers, diyas and rangoli (https://housing.com/news/what-colour-palette-to-use-for-diwali-decor/ ; Asian Paints campaign analysis https://adspyder.io/?p=21591). Christmas: red, green, gold, silver (https://blog.acolad.com/inclusive-holiday-marketing). White signals mourning in parts of Asia (same Acolad page). All of these are practitioner and lifestyle sources: unverified as performance claims.
- **GOOD:** a Diwali ad for an Indian sweet shop: marigold (#FFB000) text on deep maroon (#800020), 5.9:1, with a small diya motif and the shop's logo unchanged. **BAD:** a Lunar New Year ad that is all-white with silver text; a Christmas ad with green body text on a red band.

### P9. Make the ad's edge visible in both light and dark feeds
- **Rule.** Avoid a pure white or pure black background that fills the frame edge to edge. Use a tinted ground, a full-bleed photo, or a coloured band at the edge so the ad does not dissolve into the app background.
- **Why it works.** The ad image does not change with dark mode; the frame around it does. A white ad on a white light-mode feed has no edge, and a black ad on a near-black dark-mode feed has no edge. A dark logo placed close to the edge on a black ad disappears.
- **Evidence.** Practitioner guidance only: test creatives on dark backgrounds, avoid extremes, dark logos can vanish (search summary, vendor blogs). Dark-mode usage figures circulate (for example "about 82% of smartphone users") but trace to no primary study: unverified. APCA's author notes WCAG 2 overstates contrast for dark colours, so dark designs need more care: https://git.apcacontrast.com/documentation/APCA_in_a_Nutshell.html .
- **GOOD:** warm terracotta background with a cream band. **BAD:** pure #FFFFFF product-on-white ad with a thin grey logo.

### P10. Saturated, high-contrast creative stands out against neutral app chrome, but test it
- **Rule.** Facebook and Instagram chrome is white/light grey or near-black. A frame with one strong saturated area (the food, a coloured band) separates the ad from the feed better than an all-pastel or all-grey frame.
- **Evidence.** Agency and vendor guides only (blues, greens, oranges, saturated reds "stand out"; one warns that red echoes Meta's notification red). A widely quoted "bold colours beat muted by 19%" has no source: unverified. No official Meta guidance on colour was found.
- **GOOD:** one bold colour block plus natural food colour. **BAD:** five saturated colours competing, or a muddy mid-grey filter over everything (white on mid-grey #808080 is only 3.9:1).

---

## 2. Numbers that matter

| Value | What it means | Source | Date |
|---|---|---|---|
| 4.5:1 | Minimum contrast for normal text (WCAG 2.2 AA) | W3C Understanding 1.4.3 | WCAG 2.2, 2023; page read 2026-12-16 |
| 3:1 | Minimum contrast for large text (AA) | W3C 1.4.3 | same |
| 7:1 / 4.5:1 | Enhanced (AAA) for normal / large text | W3C 1.4.6 (search summary) | same |
| 18 pt (24 CSS px) regular, or 14 pt (about 18.5 CSS px) bold | Threshold for "large text" | W3C 1.4.3 | same |
| No rounding | 4.499:1 fails 4.5:1; 2.999:1 fails 3:1 | W3C 1.4.3, 1.4.11 | same |
| 3:1 | Visual cue that identifies a control (button shape) vs neighbours | W3C 1.4.11 | same |
| No minimum | Text that is part of a logo or brand name | W3C 1.4.3 | same |
| (L1 + 0.05) / (L2 + 0.05) | Contrast ratio formula from relative luminance | W3C 1.4.3 | same |
| Lc 90 / 75 / 60 / 45 / 30 / 15 | APCA: preferred body / minimum body / other readable text / headlines (36 px normal or 24 px bold) / spot text / non-text minimum | APCA in a Nutshell (candidate method for WCAG 3; not final) | read 2026-12-16 |
| about 8% men, 0.4% women | Red-green colour deficiency, European ancestry; lower in Chinese and Japanese men | Birch 2012, JOSA A (abstract via search) | 2012 |
| 448 participants | Red, blue, B&W food images all reduced wanting vs original; coloured backgrounds had no effect | Schlintl and Schienle, Frontiers in Psychology | 2020-10-29 |
| 10% sweeter, 15% more flavourful | Strawberry mousse on white vs black plate | Spence interview (secondary; original assumed Piqueras-Fiszman et al. 2012): unverified | unverified |
| 62-90% | "of the assessment is based on colors alone" (literature review, not measurement) | Singh 2006, Management Decision 44(6) | 2006 |
| 1.2:1 | Christmas red #C8102E vs green #00843D | Computed with WCAG formula | 2026-12-16 |
| 4.2:1 | Gold #FFD700 on red #C8102E (large text only) | Computed | 2026-12-16 |
| 5.9:1 | White on red #C8102E | Computed | 2026-12-16 |
| 1.6:1 vs 13.0:1 | White vs black on yellow #FFC20E | Computed | 2026-12-16 |
| 2.5:1 vs 7.1:1 | White vs near-black on orange #F28C28 | Computed | 2026-12-16 |
| 4.8:1 / 3.4:1 | White / gold on green #00843D | Computed | 2026-12-16 |
| 5.9:1 | Marigold #FFB000 on maroon #800020 | Computed | 2026-12-16 |
| about 60-72 px on a 1080 px canvas | Rough canvas size of WCAG "large text" (24 CSS px) when a 1080 px ad shows about 360-430 CSS px wide on a phone | Derived by us from the W3C 24 px threshold; screen widths not sourced: unverified | 2026-12-16 |
| 70-82% "use dark mode" | Circulating figure | Aggregator sites, no primary source: unverified | — |
| 19% | "Bold colours beat muted" | Vendor blog, no source: unverified | — |

---

## 3. How it applies to a local merchant's ads

Static ad sets made by an ad tool are built in two steps: an AI image model draws a text-free picture, then code lays the headline, sub-line and CTA boxes and stamps the merchant's logo. That split is an advantage: the code knows the exact pixels under every box and can measure contrast instead of guessing.

1. **Measure per box, on real pixels.** For each text box, sample the image pixels under the box (after the final crop for 1:1, 4:5 or 9:16), take the worst case (for example the brightest 5% for light text, darkest 5% for dark text), and compute the WCAG ratio for the chosen text colour. Headline at large size: 3:1 or better. Sub-line, price, offer terms: 4.5:1 or better. If it fails: first try the other text colour (dark vs light), then add a scrim or band, then move the box to a calmer area. Never shrink text to make it fit. Each crop is a different frame, so measure each format separately: a 9:16 crop may put the headline over a bright window that the 1:1 crop did not include.
2. **Ask the image model for calm space.** The image prompt should reserve an even, low-detail area where the text boxes will sit (for example "plain dark wooden table in the lower third"), so the code rarely needs a heavy scrim.
3. **Roles from the merchant's brand kit.** Background or photo; text colour (near-black or near-white, chosen by contrast); brand accent from the logo (bands, small shapes); CTA colour used only on the CTA. If the brand colour fails as a CTA fill against the image, use it as a band and put a high-contrast CTA on the band.
4. **Logo.** Logos are exempt from WCAG contrast, but an unreadable logo wastes the ad. Pick the logo variant (full colour, white knockout, or dark) by measuring the pixels under the stamp, and add a small plate behind it when no variant reaches about 3:1 against its surroundings (our threshold, borrowed from 1.4.11). Never recolour the logo itself.
5. **Food (F&B merchants).** Keep the merchant's real product colours. Reject AI images that shift food colour (green-tinted rice, grey meat, orange-cast sauces). Background colour can be chosen freely for contrast and brand; the evidence does not support "red background sells more food".
6. **Markets.**
   - **Indonesia:** Lebaran / Idul Fitri (green and gold, ketupat), Ramadan (evening, warm gold light suits iftar offers), Imlek / Chinese New Year for Chinese-Indonesian merchants (red and gold). Green and gold text need checking: gold on mid-green is only 3.4:1.
   - **India:** Diwali (gold, marigold, red, maroon, diyas), Eid. Marigold on maroon passes well (5.9:1); gold on red is headline-only (4.2:1).
   - **US:** Christmas (red, green, gold), Lunar New Year for Asian-American restaurants. Never put red text on green.
   - Avoid white-dominant palettes for Lunar New Year and other celebration ads aimed at audiences where white signals mourning.
7. **Formats.** 1:1 and 4:5 sit in the feed with app chrome around them: use a tinted or photo ground so the edge shows in light and dark mode. 9:16 sits full screen with platform buttons and captions over the edges (see the platform-specs page for safe zones); text boxes should not sit where platform UI covers them, and the contrast check should run on the area inside the safe zone.

---

## 4. Checklist for an AI ad reviewer

| # | Check (yes = pass) | Harm if it fails |
|---|---|---|
| 1 | Does every small text box (sub-line, price, terms) reach 4.5:1 against the worst pixels behind it? | People cannot read the offer; low-vision and older viewers see nothing. |
| 2 | Does the headline reach 3:1 (and is it at large size), or 4.5:1 if it is small? | The hook is lost in the scroll. |
| 3 | Is the text placed on a calm area or a scrim/band, with no word crossing a bright highlight or busy edge? | Some letters vanish; the line reads wrong. |
| 4 | Is the CTA colour used only on the CTA? | Nothing leads the eye to the action. |
| 5 | Does the CTA label reach 4.5:1 on its fill, and does the fill reach 3:1 against its background? | The CTA looks like a caption or cannot be read. |
| 6 | Is the logo clearly visible (right variant or plate), not recoloured or stretched? | The merchant is not recognised; brand harm. |
| 7 | Does the food look its natural colour (no colour cast, no tint)? | Food looks off or fake; appetite drops. |
| 8 | Is meaning never carried by red vs green alone (sale vs old price, tags)? | About 1 in 12 men cannot tell them apart. |
| 9 | Are there at most one or two strong accent colours besides the photo? | Visual noise; nothing stands out. |
| 10 | Does the ad's edge stay visible on both a white and a black feed (no pure-white or pure-black full frame)? | The ad blends into the feed and gets skipped. |
| 11 | If seasonal, is the palette right for this market and festival, and does it still pass checks 1-5? | Wrong culture signal, or seasonal colours make text unreadable. |
| 12 | Are brand colours from the merchant's kit, not invented by the image model? | Ad does not look like the merchant; inconsistent set. |
| 13 | Was contrast checked on each format crop (1:1, 4:5, 9:16) separately? | One format passes, another ships unreadable. |
| 14 | Does the copy avoid colour-psychology claims as reasons ("red for urgency") in the brief or rationale? | Decisions made on weak evidence instead of contrast and brand. |

---

## 5. Common mistakes

- **Averaging the background.** Checking text against the mean colour of the photo. The brightest strip under one word fails while the average passes.
- **White on yellow, orange, lime or light green.** All feel "bright and bold" and all fail: white on yellow 1.6:1, on orange 2.5:1, on lime 1.4:1. Use near-black text on these fills.
- **Thin light text on a busy photo**, or a drop shadow used instead of a real fix.
- **Red and green together for Christmas text.** 1.2:1 and invisible to colour-blind viewers.
- **Brand colour everywhere.** Headline, burst, button and border all in the same red, so the CTA does not stand out.
- **Recolouring food** to match the brand or the season (blue-tinted drinks, purple rice).
- **Pure white product-on-white ads** that lose their edge in a light feed, and **pure black** ones that lose it in dark mode.
- **Seasonal cliché over brand.** A generic red-and-gold Lunar New Year template where the merchant's own look disappears.
- **AI-generated ad mistakes specifically:**
  - The image model adds its own text, signage or fake logos in the background; text-free pictures must be checked for stray lettering that clashes with the real text boxes.
  - Strong colour casts (teal-orange "cinematic" grading, everything warm-orange) that change food colour.
  - Glossy highlights, steam and bokeh exactly where the text box goes.
  - Invented brand colours in props and backdrops that fight the merchant's palette.
  - The same layout across a set where the image differs, so one variant passes contrast and another fails: each variant needs its own measurement.
- **Citing myths as reasons:** "blue suppresses appetite", "62-90% of purchases are decided by colour", "bold colours beat muted by 19%". None is backed by a primary study in a form that supports those claims.

---

## 6. Sources

1. W3C WAI, Understanding SC 1.4.3 Contrast (Minimum), WCAG 2.2. https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html (read 2026-12-16)
2. W3C WAI, Understanding SC 1.4.11 Non-text Contrast, WCAG 2.2. https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html (read 2026-12-16)
3. Andrew Somers / Inclusive Reading Technologies, APCA in a Nutshell. https://git.apcacontrast.com/documentation/APCA_in_a_Nutshell.html (read 2026-12-16)
4. Colourwise, APCA and the WCAG 3 draft (status of APCA in WCAG 3). https://colourwise.app/accessibility/apca-and-wcag-3-draft (search result, undated)
5. Nielsen Norman Group, Text Over Images, 2015-10-18, reviewed 2026-01-13. https://www.nngroup.com/articles/text-over-images/
6. Smashing Magazine, Designing Accessible Text Over Images, Part 1, 2023-08. https://smashingmagazine.com/2023/08/designing-accessible-text-over-images-part1
7. Schlintl C., Schienle A., Effects of Coloring Food Images on the Propensity to Eat, Frontiers in Psychology, 2020-10-29. https://www.frontiersin.org/articles/10.3389/fpsyg.2020.589826/full
8. Spence C., On the psychological impact of food colour, Flavour 4:21, 2015-04-22 (abstract). https://ora.ox.ac.uk/objects/uuid:cb02358e-38f9-40ce-bf1e-d2b139b421ff
9. Elliot A. J., Color and psychological functioning: a review of theoretical and empirical work, Frontiers in Psychology, 2015. https://www.frontiersin.org/articles/10.3389/fpsyg.2015.00368/full
10. Elliot A. J., Maier M. A., Color Psychology, Annual Review of Psychology 65:95-120, 2014. https://pubmed.ncbi.nlm.nih.gov/23808916/
11. Labrecque L. I., Milne G. R., Exciting red and competent blue, Journal of the Academy of Marketing Science 40:711-727, 2012. https://link.springer.com/article/10.1007/s11747-010-0245-y
12. Singh S., Impact of color on marketing, Management Decision 44(6):783-789, 2006. https://www.emerald.com/md/article-abstract/44/6/783/283364/Impact-of-color-on-marketing
13. Gorn G. et al., Effects of Color as an Executional Cue in Advertising: They're in the Shade, Management Science 43(10), 1997. https://pubsonline.informs.org/doi/10.1287/mnsc.43.10.1387 (bibliographic only; findings not read)
14. Birch J., Worldwide prevalence of red-green color deficiency, JOSA A, 2012. https://pubmed.ncbi.nlm.nih.gov/22472762/
15. Wikipedia, Von Restorff effect. https://en.wikipedia.org/wiki/Von_Restorff_effect ; Laws of UX, Von Restorff Effect. https://lawsofux.com/von-restorff-effect
16. Partipost, Embracing the power of red: Lunar New Year marketing. https://www.partipost.com/resources-guides-singapore/embracing-the-power-of-red-a-strategic-guide-for-lunar-new-year-marketing (undated)
17. Housing.com, What colour palette to use for Diwali decor. https://housing.com/news/what-colour-palette-to-use-for-diwali-decor/ (undated)
18. AdSpyder, Colour palette and creativity: Asian Paints' Diwali ad campaigns. https://adspyder.io/?p=21591 (undated)
19. World Brand Design, ketupat-inspired Eid packaging. https://worldbranddesign.com/?p=217166 (undated)
20. Acolad, Holiday traditions around the world: inclusive marketing. https://blog.acolad.com/inclusive-holiday-marketing (undated)
