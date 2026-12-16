
# Typography in ads: what works on a phone


**Summary.** On a phone, an ad is seen for a moment, at a size the designer did not choose, partly covered by the app's own buttons. Typography in that setting has one job: let a scrolling person read the one thing that matters (the dish, the offer, the price) in a single glance. The evidence points the same way from several directions. Platforms ask for little text on the image (Google: "avoid inserting text on top of an image"; Meta dropped its 20% rule in 2020 but still says less text works better). Design-led food and drink brands put a small, sparse headline on the photo and leave the call to action to the platform's button (our own 414-ad study). Accessibility research gives hard contrast numbers (4.5:1, or 3:1 for large text) that a photo background often fails. Reading research shows short lines, sentence case and two type families at most are easier to read. Localisation adds a practical trap: short English strings grow 2 to 3 times in European languages, Indonesian runs about 8-20% longer, and Hindi and Chinese need more line height. The page ends with checks a reviewer can apply to every ad set ad.


---

## 1. Principles

### P1. One message, few words, on the image; the rest goes in the ad's text fields
- **Rule.** The image carries one headline (and for a promo, one offer or price). Explanations, hours, addresses and long benefits go in the post's primary text, headline field and button.
- **Why it works.** In a feed, attention is brief and the image is read at thumbnail scale. Every extra line shrinks the type that fits and competes with the food photo, which is the real stopper for F&B. The platform already renders the headline field and the CTA button in crisp system type, so repeating them on the image wastes space.
- **Evidence.** Google's responsive display guide: "Avoid inserting text on top of an image. Overlaid text can be unreadable in smaller ad sizes" ([Google Ads Help, 9823397](https://support.google.com/google-ads/answer/9823397?hl=en)). Meta removed the 20% text rule and its grid tool in September 2020, but its guidance still says images with less than 20% text tend to perform better (reported by [Sphere Agency](https://sphereagency.com/articles/goodbye-facebook-text-overlay) and [HubSpot](https://blog.hubspot.com/marketing/facebook-text-overlay); Meta's own help page could not be loaded during this research). Our study: 74% of food, beauty and wellness ads from design-led brands had low text coverage, and 70% had no CTA on the image ([team study]).
- **Good:** photo of a rendang plate, "Rendang Minggu Ini" top-left, logo bottom-right. **Bad:** headline + 3 bullet benefits + opening hours + address + "ORDER NOW" button drawn on the image.

### P2. Three levels at most, with a clear jump between them
- **Rule.** Headline, one support line, one CTA or price. Each level differs from the next by a clear step in size (roughly 1.5x or more) or weight (for example 400 to 700), not by a little of both.
- **Why it works.** The eye ranks text by size and weight before it reads it. Small differences read as noise; two near-equal lines make the viewer choose where to start, and at a glance they choose neither.
- **Evidence.** Our study's summary of practitioner guidance: max three text levels, clear weight jumps 400 to 700 (team study, "Online best practice"; agency blogs, not a platform study). The step ratio of 1.5x is a common type-scale convention and is **unverified** as an ad-specific finding.
- **Good:** 64 px headline, 32 px support line, price in the headline weight. **Bad:** 40 px headline and 36 px sub in the same weight.

### P3. Big enough to read at feed size: plan in share of frame, not in points
- **Rule.** Set the headline so its cap height is about 4-7% of image height for a spotlight ad and 7-10% for a promo (our current budget). Never let any line fall below about 3.2% of image width in font size (see the derivation in section 2).
- **Why it works.** A 1080 px wide image is shown about 375 points wide on a typical phone, so everything is shrunk to roughly a third. Text that looks fine on a designer's monitor can end up below the size people can read comfortably.
- **Evidence.** Design-led brands' headline cap height: median 4.5% of image height, p25 3%, p75 7% (team study). India's government design system sets a 12 px absolute floor for any text and 16 px for body ([UX4G typography](https://www.ux4g.gov.in/foundations/typography)). WCAG treats 18 pt (24 px) or 14 pt bold (about 18.7 px) as "large text" ([W3C Understanding 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)).
- **Good:** headline cap height 50 px on a 1080 x 1080 image. **Bad:** a 22 px "T&C apply" line that renders at about 8 px on the phone.

### P4. Contrast is measured against the actual pixels behind the text
- **Rule.** Text must reach 4.5:1 contrast against the part of the photo it sits on, or 3:1 if it is large (24 px or larger on screen, or about 19 px bold). Check the worst pixel area under the text, not the average.
- **Why it works.** Photos are uneven: a white headline over a bright plate rim or steam drops below what people can read, and a busy texture breaks letter edges even when the average contrast passes.
- **Evidence.** WCAG 2.2: 4.5:1 normal, 3:1 large-scale text; background images that do not give enough contrast are a listed failure ([W3C](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)). Nielsen Norman Group: design for "the worst-case background image and text placement"; a 30% black text box failed over clouds, 50% passed ([NN/g, 2015, reviewed 2026-01-13](https://www.nngroup.com/articles/text-over-images/)).
- **Good:** white headline on a dark wooden table area the scene was composed to leave free. **Bad:** white headline crossing a white rice bowl.

### P5. Make room for text in the picture; use a backing only when the picture cannot give it
- **Rule.** First choice: the image model leaves calm, low-detail open space (wall, sky, table, floor) where the text goes. Second: move the text to another open area. Third, only for formats that allow it: a small caption box, tag or pill. Avoid outlines and heavy drop shadows.
- **Why it works.** Text on calm space reads without any treatment and keeps the photo whole. Scrims, gradients and blur do fix contrast (NN/g lists them as valid), but on small-merchant ads they tend to look like templates. Outlines and glows thicken letters and close up the gaps inside them at small sizes.
- **Evidence.** 82% of well-designed ads in our study had no box, band or scrim behind text (team study). NN/g lists darkening gradients ("floor fade"), semi-opaque boxes (50% worked where 30% failed) and blur as working techniques, with shadow or outline only mentioned in passing ([NN/g](https://www.nngroup.com/articles/text-over-images/)). Our writer prompt bans panels, gradients, banner bars, shadows and outlines except the layout 5 tag and layout 6 caption (writer prompt r5, LAYOUTS).
- **Note for the team.** The outside evidence says a scrim is a legitimate fix; our ban is an aesthetic choice. Keeping the ban works only if the reviewer rejects or re-composes an image whose open space fails contrast, rather than letting the text sit on a busy area.
- **Good:** headline on blurred background behind the subject, no treatment. **Bad:** yellow text with a black outline and a drop shadow over a busy market stall.

### P6. One or two families, never default fonts
- **Rule.** One family, or one display face plus one plain sans. No third family. Avoid the default-looking faces (Arial, Helvetica, Roboto, Montserrat, Poppins, Open Sans, Lato).
- **Why it works.** Each family adds a new set of shapes the eye has to learn. Two is enough for contrast between headline and support. Default faces read as "made with a template", which lowers perceived quality.
- **Evidence.** Design-led brands: single family 44%, serif + sans 28%, three or more 1%; 227 of 229 do not look like default fonts, while 20 of the 23 weakest ads do (team study). Google's dynamic creative guide: limit dynamic text to one font, two at most ([Google Rich Media Help, 2852705](https://support.google.com/richmedia/answer/2852705?hl=en)).
- **Good:** Young Serif headline + Figtree support line. **Bad:** script headline + slab-serif price + condensed sans CTA.

### P7. Sentence or title case for anything longer than a few words
- **Rule.** Use sentence case for lines of more than about three words. All caps only for very short labels (a 1-3 word tag such as "BARU" or "NEW") with added letter spacing.
- **Why it works.** Lowercase letters have ascenders and descenders that give each word a more distinct outline and letter detail; all caps removes those cues and runs slower to read, which matters when the viewer has a second.
- **Evidence.** Studies reviewed by Microsoft's typography group report lowercase read about 5-10% faster than uppercase (Woodworth 1938, Tinker 1963), as summarised in [Larson, "The Science of Word Recognition"](https://learn.microsoft.com/en-us/typography/develop/word-recognition) (figure taken from the search summary; the paragraph itself could not be quoted, so treat the exact range as **unverified**). Google: "Use sentence case, and avoid using 'all caps'" ([Google Ads Help, 9823397](https://support.google.com/google-ads/answer/9823397?hl=en)).
- **Good:** "Sate ayam, dibakar di depan kamu". **Bad:** "SATE AYAM DIBAKAR LANGSUNG DI DEPAN KAMU SETIAP HARI".

### P8. Short lines: a few words per line on the image
- **Rule.** Keep headline lines to about 2-5 words (roughly under 25 characters). Break lines at phrase boundaries, never leaving one word alone on the last line.
- **Why it works.** Body text reads best at 50-75 characters per line, but ad text is not body text: it is read in one or two eye fixations. A headline that needs line-scanning has already lost the glance.
- **Evidence.** Baymard: 50-75 characters per line for body text; WCAG 1.4.8: 80 or fewer, 40 or fewer for Chinese, Japanese and Korean ([Baymard, 2022-05-10](https://baymard.com/blog/line-length-readability)). Meta's ads guide recommends a 27-character headline field ([Meta Ads Guide, image](https://www.facebook.com/business/ads-guide/update/image)); Google recommends short headlines and an 80-character description limit ([Google Ads Help](https://support.google.com/google-ads/answer/9823397?hl=en)). The 2-5 words per line figure is a working rule, **unverified** by a study.
- **Good:** "Kopi susu / Rp18.000". **Bad:** a 60-character sentence running across the full width.

### P9. Prices: one clear number, local format, no clutter
- **Rule.** Show one price in the market's own format (Rp25.000, ₹249, $12). Drop cents and decimals where the market does not use them. If showing a was/now pair, make the old price smaller and struck through; the sale price is the focus but should not shout louder than the dish.
- **Why it works.** People judge price size partly by how it looks. Extra characters (commas, cents) make a price seem bigger, and physical size and numeric size interfere with each other.
- **Evidence.** Coulter, Choi and Monroe (2012): prices written with commas and cents were judged larger; adding cents raised perceived magnitude by nearly 9% in one summary (*Journal of Consumer Psychology* 22(3); via [strategy+business](https://www.strategy-business.com/article/re00212)). Coulter and Coulter (2005): a sale price in a smaller font than the original was perceived as a bigger saving (*JCP* 15(1); [UConn PDF](https://production.wordpress.uconn.edu/businessmarketing/wp-content/uploads/sites/724/2014/08/size-does-matter.pdf)). A later *Journal of Retailing* paper (2023) questions when larger sale fonts help ([RePEc](https://ideas.repec.org/a/eee/jouret/v99y2023i1p17-25.html)); left-digit evidence is mixed (meta-analysis Troll et al. 2024, reported via search summary).
- **Good:** "Rp25rb" or "Rp25.000" in the headline weight. **Bad:** "IDR 25,000.00" in a third font with a starburst.

### P10. Design for the longest language, and match scripts by visual size
- **Rule.** Size text boxes for the translation, not for English. Keep short labels (CTA, tag) with at least 2x width headroom. For Hindi, add line height (about 1.8) and keep the headline bar (shirorekha) connected. For Chinese, add line height and use fewer characters per line. Pair scripts by matching visual height, not point size.
- **Why it works.** Short strings expand most when translated. German builds long compound words that do not wrap. Devanagari has marks above and below the line that collide with tight leading. CJK characters are about twice the width of a Latin letter.
- **Evidence.** IBM figures via W3C: strings up to 10 characters expand 200-300%, 11-20 characters 180-200%, over 70 characters about 130% (English to European languages); German compounds "may not wrap automatically"; each Chinese/Korean character counts as two English characters in width ([W3C, Text size in translation](https://www.w3.org/International/articles/article-text-size)). Indonesian: 8-12% longer than English (AppTweak) to about 20% (a games vendor); no rigorous study found. Devanagari: "may require additional line spacing", match Latin x-height to the Devanagari body height ([Alphabettes, 2026-03-31](https://www.alphabettes.org/devanagari-typography-101-a-guide-for-typesetting-with-latin/)); line height 1.8 for Hindi ([UX4G](https://www.ux4g.gov.in/foundations/typography)).
- **Good:** CTA pill that auto-widens and the headline box shrinks type by one step before wrapping. **Bad:** "Pesan Sekarang" cut to "Pesan Sekar…" or overflowing the pill; Hindi matras clipped by line height 1.0.

---

## 2. Numbers that matter

| Item | Value | Source | Date |
|---|---|---|---|
| Meta 20% text rule | Removed; no limit on image text; "less than 20% text" still described as performing better | Sphere Agency, HubSpot reporting Meta Help Center (Meta page not loadable) | Removed Sept 2020 |
| Meta image ad: headline field | 27 characters recommended | Meta Ads Guide, image | read 2026-12-16 |
| Meta image ad: primary text | 50-150 characters recommended | Meta Ads Guide, image | read 2026-12-16 |
| Meta feed image ratio | 4:5, 1440 x 1800 px recommended | Meta Ads Guide, image | read 2026-12-16 |
| 9:16 safe zone (Reels/Stories) | Keep text/logos out of top 14%, bottom 35%, 6% each side (about 269 / 672 / 65 px on 1080 x 1920) | Third-party guides citing Meta (billo.app, adnabu); **unverified** against Meta primary | 2026 |
| 9:16 bottom with disclaimer | Bottom 40% clear | One third-party guide citing Meta; **unverified** | 2026 |
| Google responsive display | Avoid text on images; sentence case, no all caps; description 80 characters; ratios 1.91:1, 1:1, 9:16 | Google Ads Help 9823397 | read 2026-12-16 |
| Contrast, normal text | at least 4.5:1, no rounding up | W3C WCAG 2.2 SC 1.4.3 | WCAG 2.2 (2023) |
| Contrast, large text | at least 3:1; large = 18 pt (24 px) or 14 pt bold (about 18.7 px) | W3C WCAG 2.2 SC 1.4.3 | WCAG 2.2 (2023) |
| Semi-opaque text box | 30% black failed, 50% passed (one example, white text over sky) | NN/g | 2015, reviewed 2026-01-13 |
| Headline cap height, design-led brands | median 4.5% of image height (p25 3%, p75 7%) | the ad tool team study, 414 ads | 2026-10-10 |
| Our text budget | spotlight cap height 4-7%; promo 7-10% | the ad tool writer prompt r4/r5 | 2026-10 |
| Ads with no box/scrim behind text | 82% (188 of 229) | the ad tool team study | 2026-10-10 |
| Ads with no CTA on image | 70% (160 of 229) | the ad tool team study | 2026-10-10 |
| Font families used | 1 family 44%; serif + sans 28%; 3+ 1% | the ad tool team study | 2026-10-10 |
| Feed display scale | 1080 px image shown about 375 pt wide, so about 0.35x | **Derived** (common phone width; not a platform figure) | — |
| Smallest text on image | font size at least about 35 px per 1080 px of width (12 px floor / 0.35) | **Derived** from UX4G 12 px floor | — |
| Smallest comfortable text | about 46 px per 1080 px of width (16 px body / 0.35) | **Derived** from UX4G 16 px body | — |
| Body line length | 50-75 characters; WCAG 1.4.8 max 80, CJK max 40 | Baymard; W3C | 2022-05-10 |
| Lowercase vs all caps | about 5-10% faster reading in lowercase | Larson/Microsoft summarising Woodworth, Tinker; exact range **unverified** | 2003 talk, page 2022 |
| Text expansion, English to European | up to 10 chars: 200-300%; 11-20: 180-200%; 21-30: 160-180%; 31-50: 140-160%; over 70: 130% | IBM 1994 via W3C | W3C article |
| Indonesian vs English | 8-12% longer (AppTweak); about 20% (games vendor) | Vendor blogs; **unverified** by study | — |
| German vs English | about 20-30% longer by characters | Translator forum via search; **unverified** | — |
| CJK width | 1 Chinese/Korean character = 2 Latin characters wide | W3C | — |
| Hindi line height | 1.8 | UX4G (Govt of India) | read 2026-12-16 |
| Thai vertical space | about 150% of English | W3C | — |
| Cents on price | nearly 9% higher perceived magnitude | Coulter, Choi, Monroe 2012 via summary | 2012 |
| Mobile feed dwell time | 1.7 s mobile vs 2.5 s desktop (often cited Facebook IQ figure) | **unverified**; primary not found | 2016 (claimed) |

---

## 3. How it applies to a local merchant's ads

**Our pipeline.** An image model draws a text-free picture; code then places the headline, support line and CTA boxes and stamps the merchant's logo. That split is good for typography: the type is real vector text, sharp at any size, in a known font. It also means the code, not the model, is responsible for every rule on this page. Three things follow.

1. **The picture must leave room.** The prompt already asks for open space (writer prompt LAYOUTS). The code should measure that space before placing text: find the calmest region (low edge density, even brightness) in the planned text area and compute contrast against its worst pixels. If white or black text cannot reach 3:1 for the headline and 4.5:1 for small text, try the other text colour, then the other layout zone, then regenerate. Under our no-panel rule, the fallback is not a scrim.

2. **Size by share of frame, per format.**
   - **1:1 (1080 x 1080).** Headline cap height 4-7% of height (about 43-76 px; font size about 60-105 px). Smallest line, including any price note, at least about 35 px font size.
   - **4:5 (1080 x 1350 or 1440 x 1800).** Same percentages of height; the extra height is room for the photo, not for more text.
   - **9:16 (1080 x 1920).** Keep all text and the logo out of the top 14%, bottom 35% and 6% sides (unverified figures, but widely used). That leaves the middle band of about 970 x 980 px. The headline cap height as a share of the *safe band* should match the 1:1 numbers, which is roughly 2.5-4% of full frame height. Never put the CTA at the very bottom: that is where the platform's own button and caption sit.
   - **Same copy, three formats.** Do not let the 9:16 version gain lines; if the text box gets narrower, drop a size step before wrapping to a new line.

3. **Copy budget per ad.** Spotlight: headline only, or headline + one short line, no CTA on the image (Meta's button carries it). Promo: one offer line with the price + one CTA shape. Total words on the image: about 3-10 (working target, **unverified** as a performance threshold). Everything else goes into the primary text field (50-150 characters) and the headline field (27 characters).

**Markets.**
- **Indonesia (Bahasa Indonesia).** Latin script, so the fonts in our library work if they cover the characters. Words are long because of affixes ("menyediakan", "dapatkan", "pemesanan"); test the longest word in the headline box at the chosen size before placing. Prices use a period as the thousands separator (Rp25.000) and short forms like "25rb" are common in local ads. "Pesan Sekarang" is twice the length of "Order", so CTA boxes must grow with the text.
- **India (Hindi, English, Hinglish).** Many display fonts in our library have no Devanagari glyphs; a missing glyph falls back to a system font or shows boxes. Use a family with both scripts (Noto Sans / Noto Sans Devanagari, Hind, Mukta) or pair a Devanagari face matched by body height. Line height about 1.8 for Hindi. Avoid thin weights; matras and conjuncts get lost at small sizes. Price: ₹249, Indian grouping for large numbers (₹1,49,999).
- **United States.** English, sentence case, $ prices without cents when whole ("$12", not "$12.00"). The design-led reference set in our study is from this market.
- **Chinese (Singapore, Malaysia, Indonesia's Chinese community).** Need a CJK font; Latin display fonts will fall back. Count each character as two Latin characters for width, keep lines to about 8-12 characters (**unverified** working figure), and add line height.
- **German or other long languages (not a current market).** If added: size boxes for 2-3x the English length on short strings and allow hyphenation in compound words.

**Logo.** The logo is the merchant's brand mark, not text to restyle. It should sit in a corner away from the headline, inside the safe zone, and must not touch the text block. Google's guide warns against logos overlaid on images in its responsive formats ([Google](https://support.google.com/google-ads/answer/9823397?hl=en)); Meta has no such rule, but the logo should stay small (see the logo knowledge page).

---

## 4. Checklist for an AI ad reviewer

Each check is a yes/no. A "no" means the ad fails that check; the harm explains why it matters.

| # | Check | Harm if it fails |
|---|---|---|
| 1 | Is there one clear headline that can be read in one glance (about 5 words or fewer per line)? | The viewer scrolls past before the message lands. |
| 2 | Are there three text levels or fewer, each clearly different in size or weight? | No entry point; the ad reads as clutter. |
| 3 | Is the headline cap height at least 4% of image height (or of the safe band in 9:16)? | Text too small to read at feed size. |
| 4 | Is every line, including fine print and price notes, at least about 3.2% of image width in font size? | Fine print is unreadable; terms look hidden. |
| 5 | Does every text line reach 4.5:1 contrast (3:1 for large text) against the worst area of the photo behind it? | Text disappears into bright plates, steam or busy backgrounds. |
| 6 | Does the text sit on calm open space, not over the food, a face or a busy texture? | The product is covered and the text breaks up. |
| 7 | Are there two font families or fewer, and none of the default-looking faces? | The ad looks template-made and cheap. |
| 8 | Is everything longer than about three words in sentence or title case? | Slower reading; all caps reads as shouting. |
| 9 | In 9:16, is all text and the logo outside the top 14%, bottom 35% and 6% side margins? | Platform buttons and captions cover the message or the price. |
| 10 | Is the price shown once, in the market's own format, without needless decimals? | The price looks higher or is misread; trust drops. |
| 11 | Is all text fully inside its box, with no clipping, overflow, ellipsis or a single orphan word on the last line? | Broken copy ("Pesan Sekar…") looks like an error. |
| 12 | Are all characters rendered in the intended font (no tofu boxes, no fallback system font, Devanagari headline bar connected)? | Text in Hindi or Chinese looks broken or unprofessional. |
| 13 | Is the picture itself free of AI-drawn letters, fake signs or garbled words? | Gibberish text looks fake and undermines trust. |
| 14 | Does the on-image text avoid repeating the CTA button or headline field word for word (spotlight ads: no CTA on the image)? | Wasted space and visual noise. |
| 15 | Is the logo clear of the text block and inside the safe zone? | Logo and headline collide; neither reads. |

---

## 5. Common mistakes

**General.**
- Too much text: headline, three benefits, hours, address and a CTA on one image.
- Text sized for a desktop preview, not for a phone.
- White text on a light part of the photo, or text that crosses both light and dark areas so no colour works.
- Three or more fonts, or the default faces from every template tool.
- ALL CAPS sentences.
- CTA and logo inside the 9:16 bottom band, under the platform's caption and button.
- Fixed-width boxes that break when the copy is translated or a merchant name is long.
- Price shown twice in different styles, or with ".00".

**AI-generated ads in particular.**
- The image model draws its own text: fake menu boards, misspelled signs, letters on packaging. Our prompts ask for a text-free picture; the reviewer must still look for stray lettering.
- No room left for text: the model fills the frame with food, so the code places the headline over the plate.
- The image model's "open space" is a busy blurred background with bright spots; average contrast passes but parts of letters vanish.
- Mood mismatch: a playful rounded face on a fine-dining dish, or a luxury serif on a street-food stall. The vertical recipes in our library exist to avoid this.
- Effects added to rescue contrast: outlines, glows and heavy drop shadows, which look dated and thicken letters.
- Hindi or Chinese copy set in a Latin-only display font, falling back to a system font or showing empty boxes.
- The same text box scaled from 1:1 to 9:16 without adjusting for the safe zone, putting text where the app covers it.

---

## 6. Sources

| Source | Publisher | Date |
|---|---|---|
| [Ad typography study (team)] | the ad tool, internal | 2026-10-10 |
| https://support.google.com/google-ads/answer/9823397?hl=en | Google Ads Help: Best practices for responsive display ads | read 2026-12-16 |
| https://support.google.com/richmedia/answer/2852705?hl=en | Google Rich Media Help: Dynamic creative design best practices | read 2026-12-16 (via search summary) |
| https://www.facebook.com/business/ads-guide/update/image | Meta Ads Guide: image ads | read 2026-12-16 |
| https://www.facebook.com/business/help/980593475366490 | Meta Business Help: text overlays and safe zone in Stories and Reels | page body could not be loaded |
| https://sphereagency.com/articles/goodbye-facebook-text-overlay | Sphere Agency | undated |
| https://blog.hubspot.com/marketing/facebook-text-overlay | HubSpot | undated |
| https://billo.app/blog/meta-ads-safe-zones | Billo: Meta safe zones 2026 | 2026 |
| https://blog.adnabu.com/meta-ads/meta-safe-zones/ | AdNabu | 2026 |
| https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html | W3C: Understanding SC 1.4.3 | WCAG 2.2 |
| https://webaim.org/articles/contrast/ | WebAIM: Contrast and color | undated |
| https://www.nngroup.com/articles/text-over-images/ | Nielsen Norman Group (Aurora Harley) | 2015-10-18, reviewed 2026-01-13 |
| https://baymard.com/blog/line-length-readability | Baymard Institute (Edward Scott) | 2022-05-10 |
| https://learn.microsoft.com/en-us/typography/develop/word-recognition | Microsoft Typography (Kevin Larson) | 2003 talk, page updated 2022-06-09 |
| https://www.w3.org/International/articles/article-text-size | W3C Internationalization: Text size in translation | undated (IBM data 1994) |
| https://www.apptweak.com/en/aso-blog/how-to-localize-your-app-for-indonesia | AppTweak | undated |
| https://localizedirect.com/posts/indonesian-game-localization | LocalizeDirect | undated |
| https://www.alphabettes.org/devanagari-typography-101-a-guide-for-typesetting-with-latin/ | Alphabettes (Aasawari Kulkarni) | 2026-03-31 |
| https://www.ux4g.gov.in/foundations/typography | UX4G, Government of India | read 2026-12-16 |
| https://fonts.google.com/specimen/Hind/about | Google Fonts: Hind | undated |
| https://www.strategy-business.com/article/re00212 | strategy+business on Coulter, Choi, Monroe (JCP 2012) | 2012 |
| https://production.wordpress.uconn.edu/businessmarketing/wp-content/uploads/sites/724/2014/08/size-does-matter.pdf | Coulter & Coulter, JCP 15(1) | 2005 |
| https://ideas.repec.org/a/eee/jouret/v99y2023i1p17-25.html | Journal of Retailing: Should firms display the sale price using larger font? | 2023 |
| https://journals.sagepub.com/doi/pdf/10.1177/0022243720932532 | Journal of Marketing Research: left-digit bias | 2020 |

**Could not verify:** Meta's own help-center text for the 20% guidance and the 14% / 35% / 6% safe zone (page body would not load; figures come from consistent third-party copies); the exact 5-10% lowercase speed range (summary only); the 1.7-second mobile feed dwell figure; Indonesian and German expansion percentages (vendor figures only); any tested minimum ad font size for Devanagari or Chinese (none found).
