
# Ad platform specs and safe zones (2025-2026)


**Summary.** Each ad platform shows an image inside its own frame, crops it its own way, and draws its own buttons, captions and profile icons on top of it. A good ad survives all three. For the ad tool's three formats this means: (1) a 9:16 ad must keep every word, the logo and the CTA inside the middle part of the frame. Meta's own Ads Guide says to keep clear of the **top 14%, bottom 35% and 6% on each side**, and TikTok's template blocks a similar area plus a button column on the right. (2) 4:5 is the tallest feed image that Meta and Threads show without cropping, and Threads crops carousel cards to 1:1 from the centre. (3) Google's Display and Performance Max network wants a **clean picture with no overlaid text, logo or buttons**, plus a 1.91:1 image, which the ad tool does not make today. WhatsApp Status ads cannot run alone: Meta requires the Instagram Stories placement with them, so one 9:16 Stories-safe asset serves both. Every number below has a source and a date. Numbers that come only from third-party blogs are marked **unverified**.


---

## 1. Principles

### P1. In 9:16, everything that must be read stays inside the shared safe box
- **Rule.** On a 1080×1920 canvas, keep headline, sub, CTA, price and logo between **y = 269 and y = 1248** and between **x = 120 and x = 960**. In the band below y = 840, also keep them left of **x = 780**, to clear TikTok's button column.
- **Why it works.** Stories, Reels, TikTok and Status draw the profile name and progress bar at the top. At the bottom they draw the caption, the CTA button, the reply bar and the sound line. On the right they stack like, comment and share buttons. Text under those layers is covered or unreadable, so the offer never lands.
- **Evidence.** Meta's Ads Guide for Instagram Stories, Facebook Stories and Instagram Reels: keep text, logos and key elements clear of "roughly 14% at the top, 35% at the bottom, and 6% on each side" ([IG Stories](https://www.facebook.com/business/ads-guide/update/image/instagram-story), [FB Stories](https://www.facebook.com/business/ads-guide/update/image/facebook-story), [IG Reels](https://www.facebook.com/business/ads-guide/update/video/instagram-reels), read 2026-12-16). TikTok in-feed: top 240 px, bottom 660 px, 120 px on each side, and a right-hand button column about 180 px wide from y = 840. These figures are scaled from TikTok's own 720×1280 template file by [Socialync](https://www.socialync.io/tools/safe-zones/tiktok) (read 2026-10-11), and [ManyPixels](https://www.manypixels.co/blog/social-media-design/tiktok-ad-specs) gives the same box (840×1020, narrowing to 660 wide below y 840). The button-column width is measured by Socialync, not stated by TikTok.
- **GOOD:** "Buy 1 Get 1 Nasi Goreng" sits at y ≈ 420, the CTA pill at y ≈ 1100 and the logo top-left at (130, 290).
- **BAD:** A CTA pill at y = 1650 hides under Meta's "Learn more" bar. A logo in the top-right corner sits under the profile and close icons.

### P2. Supply the native ratio for each placement; never let the platform crop
- **Rule.** Ship 4:5 for feeds, 9:16 for Stories, Reels, Status and TikTok, and 1:1 for carousels and square slots. Add 1.91:1 when the ad goes to Google.
- **Why.** Platforms centre-crop when the ratio does not fit, and a crop removes the edges, which is where logos and CTAs tend to sit.
- **Evidence.** Threads: images taller than 4:5 are "cropped and vertically centered to 4:5", and carousel images that are not 1:1 are "center-cropped to 1:1" ([Meta Threads ads creation docs](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-creative/threads-ads/creation); [Meta dev blog, 2025-10-28](https://developers.facebook.com/blog/post/2025/10/28/new-formats-and-optimization-for-ads-in-threads)). Instagram API: in feed, images taller than 4:5 are cropped to 4:5. In Stories, an image between 4:5 and 9:16 with no crop spec is cropped to 4:5 ([IG Ads API media requirements](https://developers.facebook.com/docs/instagram/ads-api/reference/media-requirements/); this is an older API page, so check it against Ads Manager).
- **GOOD:** A separate 1080×1920 render for Stories, laid out for 9:16.
- **BAD:** A 9:16 image uploaded to the Threads feed. It is cut to 4:5, so the top and bottom 15% of its height are lost, including the headline.

### P3. Put the subject and type in the centre so the automatic crops still work
- **Rule.** In 4:5 ads, keep text and logo out of the top and bottom 10% of the height (135 px on 1080×1350). That is the strip a 1:1 centre crop removes.
- **Why.** The same 4:5 asset is reused in 1:1 slots: Threads carousels, Meta placements that show square, and Advantage+ automatic crops. Where the source page gives no crop spec, the crop is centred.
- **Evidence.** Threads carousel centre-crop to 1:1 (Meta docs above). The 10% figure is the arithmetic of 1350 → 1080, not a published number.
- **GOOD:** The logo sits at y ≥ 150 on a 4:5 card.
- **BAD:** A "Promo s/d 31 Des" ribbon across the bottom 80 px is gone in the square crop.

### P4. For Google Display and Performance Max, ship a clean plate plus separate text and logo assets
- **Rule.** Upload the AI picture *without* the ad tool's text boxes and stamped logo. Supply headline, description and logo as separate assets.
- **Why.** Google builds the ad itself from parts: it adds the headline, description, logo and button at many sizes. Baked-in text then repeats or becomes unreadable at small sizes, and Google's guidelines tell advertisers not to do it.
- **Evidence.** Google's responsive display best-practice guide: "Don't place text on top of images", don't overlay logos, don't add button graphics, no borders or rounded edges, and blank space should not exceed 80% of the image ([Google Ads Help 9823397](https://support.google.com/google-ads/answer/9823397?hl=en), read 2026-12-16). The Performance Max spec table requires 1.91:1 (1200×628) and 1:1 (1200×1200), with 4:5 optional ([Google Ads Help 17091269](https://support.google.com/google-ads/answer/17091269?hl=en)). The "≤20% text" figure that some blogs give for Google is **unverified**; no Google page states it.
- **GOOD:** A clean 1200×628 crop of the nasi goreng photo, a square logo at 1200×1200 PNG, and a headline written in Google's field.
- **BAD:** the ad tool's finished 1:1 ad with "50% OFF" and the logo baked in, uploaded as a PMax image.

### P5. On Meta, text in the image is allowed, but less text works better
- **Rule.** Keep image text to a headline, a short sub and a CTA. Long copy goes in the primary text field.
- **Why.** Meta draws its own primary text above the image and a headline and CTA button below it. Dense image text competes with them and reads poorly at feed thumbnail size.
- **Evidence.** Meta stopped rejecting ads for more than 20% image text in September 2020, and told advertisers it "will no longer penalize ads with higher amounts of image text in auctions and delivery". Its help text had said "images with less than 20% text perform better" ([Social Media Today](https://www.socialmediatoday.com/news/facebooks-removing-its-restrictions-on-text-content-in-facebook-ad-images/585705), [Search Engine Journal](https://www.searchenginejournal.com/facebook-removes-the-20-text-limit-on-ad-images/381844/), September 2020). The claim that text covering more than about one third of the image lowers CTR (cited in the team benchmark) is **unverified**; it comes from a third-party blog.
- **GOOD:** "Ayam Geprek 15rb", "Hari ini saja" and an "Order via WA" pill.
- **BAD:** Five lines of menu items and prices covering half the image.

### P6. Export at the recommended size, but under each platform's file cap
- **Rule.** Feed 1440×1800 (4:5), Stories 1440×2560 (9:16), square 1080 or 1200. JPG for photos, PNG for logos. Check the caps: Google 5 MB per image and 150 KB for a Demand Gen logo; WhatsApp Cloud API 5 MB and no more than 4096 px on any edge.
- **Why.** A minimum-size upload looks soft on high-density phones. A file over the cap is rejected or recompressed badly.
- **Evidence.** Meta 1440×1800 and 1440×2560, 30 MB ([Ads Guide](https://www.facebook.com/business/ads-guide/update/image)). Google 5120 KB ([17091269](https://support.google.com/google-ads/answer/17091269?hl=en)), Demand Gen logo 150 KB ([13704860](https://support.google.com/google-ads/answer/13704860?hl=en)). WhatsApp 5 MB, 4096 px ([WhatsApp Cloud API media](https://developers.facebook.com/docs/whatsapp/cloud-api/reference/media)).
- **GOOD:** A 1440×1800 JPG at quality 85, about 600 KB.
- **BAD:** A 4320×5400 PNG of 18 MB, which WhatsApp rejects because one edge is over 4096 px.

### P7. One 9:16 asset serves WhatsApp Status and Instagram Stories, so design it to the Meta Stories safe zone
- **Rule.** Treat WhatsApp Status as Instagram Stories: 9:16, the Meta safe box, and a "Send WhatsApp message" CTA.
- **Why.** Meta does not allow a Status ad to run on its own. The ad set must include Instagram Stories, so the same creative appears in both.
- **Evidence.** "Standalone Status campaigns aren't supported; Instagram Stories must also be selected". Status ads are 9:16, single image, single video or a carousel of up to 10 cards. They are available everywhere except the EU, UK, Iran, Cuba, Russia and North Korea, so Indonesia, India and the US are in ([Meta Marketing API: Ads in WhatsApp Status](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ads-in-whatsapp-status), read 2026-12-16). The feature was announced on 2025-06-16 (secondary: [YCloud](https://www.ycloud.com/blog/whatsapp-status-ads)). Meta's Ads Guide has no WhatsApp Status page; the URL returns 404 (checked 2026-12-16).

### P8. Video placements expect sound, and the CTA overlay arrives late
- **Rule.** A 9:16 video for TikTok, Reels or Shorts needs music or voice. The offer must also be readable with sound off, and must not depend on the platform CTA in the first 3 seconds.
- **Why.** These feeds are watched with sound on. Google shows the Shorts CTA card 3 seconds in for PMax and Demand Gen, and 10 seconds in for Video Reach.
- **Evidence.** Google: sound-on assets show a "conversion lift of over 20%". CTA timing 3 s / 10 s. Description up to 90 characters, headline 40 recommended ([Google Ads Help 16041697, Shorts ads](https://support.google.com/google-ads/answer/16041697?hl=en)). TikTok/Kantar: 88% of TikTok users say sound is essential to the experience ([TikTok for Business](https://ads.tiktok.com/business/en-US/blog/kantar-report-how-brands-are-making-noise-and-driving-impact-with-sound-on-tiktok), 2021-era study). TikTok carousel (image) ads require music ([TikTok carousel specs](https://ads.tiktok.com/help/article/specifications-for-carousel-ads?lang=en)).

### P9. Headlines fit the shortest field they will be shown in
- **Rule.** A headline in the image or in a field stays at 27 characters or fewer if it can run in the Facebook feed, and 40 or fewer elsewhere.
- **Evidence.** FB feed headline 27 characters and primary text 50–150 ([Ads Guide image](https://www.facebook.com/business/ads-guide/update/image)). IG feed headline 40 and primary text 125 ([IG feed](https://www.facebook.com/business/ads-guide/update/image/instagram-feed)). Threads caption hard limit 1,000 characters, recommended 80–160, no hashtags or URLs ([Threads docs](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-creative/threads-ads/creation)). Google RDA description 80 characters ([9823397](https://support.google.com/google-ads/answer/9823397?hl=en)).

---

## 2. Numbers that matter

Pixel figures on 1080×1920 are this page's arithmetic from the published percentages.

| Platform / placement | Item | Value | Source (read date) |
|---|---|---|---|
| Meta FB feed image | Ratio, recommended size | 4:5, 1440×1800 | [Meta Ads Guide](https://www.facebook.com/business/ads-guide/update/image) (2026-12-16) |
| Meta FB feed image | Minimum size, max file, types | 600×750, 30 MB, JPG/PNG | same |
| Meta FB feed | Headline / primary text | 27 chars / 50–150 chars | same |
| Meta IG feed image | Ratio range | 4:5 (400×500) to 1.91:1; min width 500 | [IG feed](https://www.facebook.com/business/ads-guide/update/image/instagram-feed) (2026-12-16) |
| Meta IG feed | Headline / primary text / hashtags | 40 / 125 / 30 | same |
| Meta IG feed (API) | Minimum before crop | 1:1 600×600; 4:5 600×750; 1.91:1 600×315 | [IG Ads API media reqs](https://developers.facebook.com/docs/instagram/ads-api/reference/media-requirements/) (older page) |
| Meta IG / FB Stories image | Ratio, size, min width, max file | 9:16, 1440×2560, 500 px, 30 MB | [IG Stories](https://www.facebook.com/business/ads-guide/update/image/instagram-story), [FB Stories](https://www.facebook.com/business/ads-guide/update/image/facebook-story) (2026-12-16) |
| Meta Stories / Reels | Safe zone | Keep clear of top 14%, bottom 35%, 6% each side | same + [IG Reels](https://www.facebook.com/business/ads-guide/update/video/instagram-reels) |
| Meta Stories / Reels @1080×1920 | Safe zone in px | top 269, bottom 672, sides 65 → safe box 950×979 (about 45% of the frame) | arithmetic |
| Meta Stories / Reels @1440×2560 | Safe zone in px | top 358, bottom 896, sides 86 | arithmetic |
| Meta Reels with disclaimer | Bottom clear zone | 40% | **unverified** (third-party: adsuploader, lilachbullock) |
| Meta Reels video | Size, length, max file | 1440×2560; 0 s–15 min; 4 GB; primary text 44 chars recommended; no licensed music | [IG Reels](https://www.facebook.com/business/ads-guide/update/video/instagram-reels) |
| Meta | Image-text rule | No hard limit since about Sept 2020 | [SEJ 2020](https://www.searchenginejournal.com/facebook-removes-the-20-text-limit-on-ad-images/381844/) |
| Threads feed | Image ratios accepted | 1.91:1 to 9:16; taller than 4:5 → centre-cropped to 4:5; min width 500 | [Threads docs](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-creative/threads-ads/creation); change dated [2025-10-28](https://developers.facebook.com/blog/post/2025/10/28/new-formats-and-optimization-for-ads-in-threads) |
| Threads carousel | Card ratio | non-1:1 centre-cropped to 1:1 | same |
| Threads | Caption | 1,000 char hard limit (else won't deliver on Threads); 80–160 recommended | same |
| Threads | File size cap | 30 MB | **unverified** (dribbble guide) |
| WhatsApp Status ads | Format | 9:16; single image, single video or carousel ≤10; must run with IG Stories; not in EU/UK | [Meta Marketing API](https://developers.facebook.com/documentation/ads-commerce/marketing-api/ads-in-whatsapp-status) (2026-12-16) |
| WhatsApp Status ads | Minimum size | 500×320 | **unverified** (predis, spurnow; Meta's Ads Guide page is 404) |
| WhatsApp organic Status | Canvas | 1080×1920 | **unverified** (many third-party guides agree) |
| WhatsApp Cloud API (sent images) | Types, cap, edge | JPEG/PNG/static WebP, 5 MB, ≤4096 px any edge; video MP4/3GP H.264+AAC 16 MB | [WhatsApp Cloud API media](https://developers.facebook.com/docs/whatsapp/cloud-api/reference/media) |
| Meta / WhatsApp catalog | Product image | ≥500×500, JPEG/PNG, ≤8 MB | [Meta catalog fields ref](https://developers.facebook.com/docs/commerce-platform/catalog/fields/) (via search) |
| Meta catalog | Recommended | 1024×1024 or 1080×1080 | **unverified** (feed-tool blogs) |
| TikTok in-feed video | Ratio, min size | 9:16 ≥540×960; 1:1 ≥640×640; 16:9 ≥960×540 | [TikTok video specs](https://ads.tiktok.com/help/article/video-ads-specifications?lang=en) (2026-12-16) |
| TikTok in-feed video | File | mp4/mov/mpeg/3gp/avi, ≤500 MB, ≤10 min, ≥516 kbps | same |
| TikTok | Display name / profile image | 20 chars (10 CJK) / 98×98, <50 KB, key content in centre 66×66 | same |
| TikTok in-feed @1080×1920 | Safe zone | top 240, bottom 660, sides 120; button column ~180 px wide from y 840 | [Socialync](https://www.socialync.io/tools/safe-zones/tiktok) scaled from TikTok's template (read 2026-10-11); column width measured by Socialync |
| TikTok | Safe zone shrinks with caption | 1–4 caption lines each have their own template | TikTok specs page (download files); usable area figures (38% → 20%) **unverified** |
| TikTok carousel | Image sizes | 1200×628, 640×640, 720×1280; JPG/PNG; ≤100 KB suggested; 2–35 images; music required | [TikTok carousel specs](https://ads.tiktok.com/help/article/specifications-for-carousel-ads?lang=en) (updated Sept 2026, via search) |
| Google PMax image | Required | 1.91:1 1200×628 (min 600×314); 1:1 1200×1200 (min 300×300) | [Google 17091269](https://support.google.com/google-ads/answer/17091269?hl=en) (2026-12-16) |
| Google PMax image | Optional | 4:5 960×1200 (min 480×600); up to 20 images per asset group | same |
| Google PMax logo | Sizes | 1:1 1200×1200 (min 128×128), 4:1 1200×300 (min 512×128); up to 5; avoid white logo on transparent | same |
| Google PMax | File | JPG/PNG, 5120 KB | same |
| Google responsive display | 9:16 | 900×1600 (min 600×1067) | [Google 9823397](https://support.google.com/google-ads/answer/9823397?hl=en) |
| Google responsive display | Image rules | no overlaid text, logo or buttons; no borders; blank space ≤80%; 5–10 images per ratio recommended; description 80 chars | same |
| Google Demand Gen | Image sizes | 1:1 1200×1200, 1.91:1 1200×628, 4:5 960×1200, 9:16 1080×1920 (min 600×1067; for Shorts); 5 MB | [Google 13704860](https://support.google.com/google-ads/answer/13704860?hl=en) |
| Google Demand Gen | Logo | 1:1 1200×1200 (min 144×144), max 150 KB | same |
| YouTube video | Resolutions | 16:9 1920×1080 (min 1280×720); 9:16 1080×1920 (min 720×1280); 1:1 1080×1080 | [Google 13547298](https://support.google.com/google-ads/answer/13547298?hl=en) |
| YouTube video | Safe zones | Only in Google's PNG templates; no numbers in the text | same |
| YouTube Shorts | Length, text | Up to 3 min uploaded, first 60 s shown in feed; headline 40, description 90 chars | [Google 16041697](https://support.google.com/google-ads/answer/16041697?hl=en) |
| YouTube Shorts | CTA timing, sound | CTA card at 3 s (PMax/DG) or 10 s (Reach); sound-on gives >20% conversion lift | same |
| YouTube Shorts | Safe zone % | top 20%, bottom 30% | **unverified** (dev.to guide) |
| YouTube in-stream | Lengths | under 10 s won't serve in-stream; bumpers ≤6 s; non-skippable 7–15 s; skip after 5 s | Google Ads Help (via search summary of 13547298 / format pages); **check the format page** |

**Shared 9:16 safe box (Meta and TikTok combined) on 1080×1920:** x 120–960, y 269–1248. Below y 840, keep content left of x 780. That is about 840×979 px, or about 40% of the frame. Shorts margins are unverified; if Shorts is a target, check Google's template.

---

## 3. How it applies to a local merchant's ads

Static ad sets made by an ad tool are built in two steps. An AI image model draws a picture with no text, then code lays the headline, sub and CTA boxes on top and stamps the merchant's logo. Merchants are mainly F&B and local businesses in Indonesia, India and the US. Formats are 1:1, 4:5 and 9:16.

1. **Every 9:16 layout uses the combined safe box.** Each ad set 9:16 layout must place its text and logo boxes inside x 120–960, y 269–1248, with the right-hand notch below y 840. That covers Meta Stories, Reels, WhatsApp Status and TikTok together. With this layout the lower third of the picture is image only, so the food photo should fill it. The picture prompt for 9:16 should put the dish's "hero" mass low and centre, leaving clean space mid-upper for the headline.
2. **4:5 is the feed default; keep the top and bottom 10% free of type.** Use a 1440×1800 export (or 1080×1350 if size matters). Logo and CTA stay inside y 135–1215 on 1080×1350, so a centre crop to 1:1 (Threads carousel, square slots) keeps them.
3. **1:1** is for carousels, WhatsApp blast images and catalog-style cards. Meta's catalog minimum is 500×500, and the ad tool's 1080×1080 clears it easily.
4. **Keep the clean plate.** The pipeline already has a text-free picture before overlay. Store it next to the finished ad. That one change makes the asset ready for Google PMax and Display, which ask for no overlaid text or logo, and for later re-layout. Google also needs a **1.91:1 (1200×628)** image and a **1:1 logo (≥128×128, Demand Gen ≤150 KB)**. Neither is in the three the ad tool formats today; add 1.91:1 as an export ratio if Google is a target.
5. **Logo stamping.** Google shows transparent logos on white, so a white logo on a transparent background disappears. the ad tool should keep an "on-light" version of each merchant's logo for Google, and pick the light or dark version per background in its own stamps.
6. **Text amount.** Bahasa Indonesia and Hindi offers often run longer than English (general observation, not a measured number). ad set text boxes need a character budget: headline ≤27 characters if the ad can run on the Facebook feed, and the sub at one line. Long offer detail goes in Meta's primary text field (125 characters shown on IG), not on the image.
7. **WhatsApp delivery.** Images sent through the WhatsApp Cloud API must be ≤5 MB and ≤4096 px on each edge, so a 1440×2560 JPG is fine. Status ads in Indonesia, India and the US must also run in Instagram Stories, so one asset has to work in both.
8. **Video cross-reference.** 9:16 at 1080×1920. Put sound on every cut. Keep the offer readable without sound. Do not rely on the platform CTA in the first 3 s (Shorts) and do not put the end-card CTA in the bottom 35%.

---

## 4. Checklist for an AI ad reviewer

Each check is yes/no. "Fails →" is the harm if the answer is no.

1. **9:16: are all text, the logo and the CTA inside x 120–960, y 269–1248 on a 1080×1920 canvas (scaled for other sizes)?** Fails → the platform UI covers the offer or CTA on Stories, Reels, Status or TikTok.
2. **9:16: is the band below y 840 clear of content right of x 780?** Fails → TikTok's like, comment and share buttons cover it.
3. **4:5: is the logo and all text inside the middle 80% of the height (y 135–1215 on 1350)?** Fails → a Threads carousel or square crop cuts off the logo or headline.
4. **Does the ratio of each file match its placement (4:5 feed, 9:16 Stories/Reels/Status/TikTok, 1:1 carousel)?** Fails → the platform centre-crops the ad and edges are lost.
5. **Is the export at least the recommended size (4:5 ≥1080×1350, 9:16 ≥1080×1920, 1:1 ≥1080×1080) and never below 600 px wide?** Fails → the ad is soft or pixelated on phones, or rejected.
6. **Is the file ≤5 MB and ≤4096 px on every edge (WhatsApp, Google)?** Fails → upload rejected or recompressed badly.
7. **Is the headline ≤27 characters (FB feed) or ≤40 (IG, Stories), on at most 2 lines?** Fails → the copy is truncated or crowded.
8. **Does the image text cover only the headline, sub, CTA and price, with no paragraph?** Fails → lower reach and higher cost on Meta, and unreadable at feed size.
9. **Does the image avoid fake UI: no play, close or download buttons, and no fake platform chrome?** Fails → Google disapproves it, and users feel misled.
10. **If going to Google: is there a text-free clean plate at 1.91:1 and 1:1, with no border or rounded corners?** Fails → poor ad strength, repeated text, or the guideline breach Google warns about.
11. **Does the logo contrast with the background under it? On Google, is it not white on transparent?** Fails → the logo vanishes on a white background.
12. **Is the CTA something the platform does not already draw twice, e.g. not a second "Learn more" right above Meta's button?** Fails → duplicate buttons, which looks amateur and wastes space.
13. **Video: is there music or voice, and is the offer readable with sound off?** Fails → lower conversion (Google says >20% lift with sound), and TikTok carousels without music cannot run.
14. **Is there no AI-made text in the picture (garbled letters, fake signs, fake prices)?** Fails → it fights the ad tool's real text and looks untrustworthy, and Google counts it as overlaid text.

---

## 5. Common mistakes, AI-generated ads included

- **A 9:16 layout built from a third-party "250 / 340 px" margin.** Meta's own figure is 35% at the bottom, 672 px on 1080×1920. A CTA at y ≈ 1500 looks safe under the old margin and is covered in Reels.
- **Logo in the top-right corner of a 9:16 ad.** That is where the profile badge, "Sponsored" label and close or mute icons sit.
- **Uploading 9:16 to a feed or Threads.** It is cropped to 4:5 from the centre and the headline goes with it.
- **Baking text and logo into Google assets.** Google tells advertisers not to; it adds its own headline, logo and button.
- **No 1.91:1 for Google.** PMax requires it, so the asset group is incomplete.
- **AI picture with its own lettering.** Image models invent signage, menu boards and price tags with broken glyphs, which clash with the ad tool's overlay. The picture prompt must say "no text, no letters, no signage", and the reviewer must check for it (check 14).
- **AI picture with the hero dish at the bottom edge in 9:16.** That is fine for the picture. It goes wrong when the ad tool's layout then puts the CTA over the dish inside the bottom 35%.
- **Using the minimum size as the target.** 500 or 600 px wide passes the upload but looks soft.
- **White logo PNG with transparency, sent to Google**, which shows it on white.
- **Hard-coding "20% text" as a rule.** That rule has not been enforced since 2020. The real guidance is "less text performs better" on Meta and "no overlaid text" on Google display assets.
- **Assuming one safe zone fits every 9:16 platform.** Meta reserves more at the top and bottom, while TikTok reserves more at the sides and has a right-hand button column. Use the combined box.

---

## 6. Sources

| # | Publisher | URL | Date |
|---|---|---|---|
| 1 | Meta Ads Guide: image ads, FB feed | https://www.facebook.com/business/ads-guide/update/image | read 2026-12-16 |
| 2 | Meta Ads Guide: IG feed image | https://www.facebook.com/business/ads-guide/update/image/instagram-feed | read 2026-12-16 |
| 3 | Meta Ads Guide: IG Stories image | https://www.facebook.com/business/ads-guide/update/image/instagram-story | read 2026-12-16 |
| 4 | Meta Ads Guide: FB Stories image | https://www.facebook.com/business/ads-guide/update/image/facebook-story | read 2026-12-16 |
| 5 | Meta Ads Guide: IG Reels video | https://www.facebook.com/business/ads-guide/update/video/instagram-reels | read 2026-12-16 |
| 6 | Meta for Developers: IG Ads API media requirements | https://developers.facebook.com/docs/instagram/ads-api/reference/media-requirements/ | undated (older) |
| 7 | Meta for Developers: Threads ads creation | https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-creative/threads-ads/creation | read 2026-12-16 |
| 8 | Meta for Developers blog: new formats for ads in Threads | https://developers.facebook.com/blog/post/2025/10/28/new-formats-and-optimization-for-ads-in-threads | 2025-10-28 |
| 9 | Meta for Developers blog: introducing ads in Threads | https://developers.facebook.com/blog/post/2025/05/19/introducing-ads-in-threads/ | 2025-05-19 |
| 10 | Meta for Developers: Ads in WhatsApp Status | https://developers.facebook.com/documentation/ads-commerce/marketing-api/ads-in-whatsapp-status | read 2026-12-16 |
| 11 | Meta for Developers: WhatsApp Cloud API media | https://developers.facebook.com/docs/whatsapp/cloud-api/reference/media | read 2026-12-16 |
| 12 | Meta for Developers: catalog fields | https://developers.facebook.com/docs/commerce-platform/catalog/fields/ | via search 2026-12-16 |
| 13 | Google Ads Help: PMax specs (17091269) | https://support.google.com/google-ads/answer/17091269?hl=en | ©2026, read 2026-12-16 |
| 14 | Google Ads Help: responsive display best practices (9823397) | https://support.google.com/google-ads/answer/9823397?hl=en | read 2026-12-16 |
| 15 | Google Ads Help: Demand Gen asset specs (13704860) | https://support.google.com/google-ads/answer/13704860?hl=en | read 2026-12-16 |
| 16 | Google Ads Help: video ad specs (13547298) | https://support.google.com/google-ads/answer/13547298?hl=en | read 2026-12-16 |
| 17 | Google Ads Help: YouTube Shorts ads guide (16041697) | https://support.google.com/google-ads/answer/16041697?hl=en | read 2026-12-16 |
| 18 | TikTok Ads Help: video ads specifications | https://ads.tiktok.com/help/article/video-ads-specifications?lang=en | read 2026-12-16 |
| 19 | TikTok Ads Help: carousel ads specifications | https://ads.tiktok.com/help/article/specifications-for-carousel-ads?lang=en | updated Sept 2026 (via search) |
| 20 | TikTok for Business: Kantar sound report | https://ads.tiktok.com/business/en-US/blog/kantar-report-how-brands-are-making-noise-and-driving-impact-with-sound-on-tiktok | 2021-era |
| 21 | Socialync: TikTok safe zone (scaled from TikTok template) | https://www.socialync.io/tools/safe-zones/tiktok | read by them 2026-10-11 |
| 22 | ManyPixels: TikTok ad specs (measured safe zones) | https://www.manypixels.co/blog/social-media-design/tiktok-ad-specs | 2026 |
| 23 | Search Engine Journal: Facebook removes 20% text limit | https://www.searchenginejournal.com/facebook-removes-the-20-text-limit-on-ad-images/381844/ | Sept 2020 |
| 24 | Social Media Today: Facebook removing image-text restrictions | https://www.socialmediatoday.com/news/facebooks-removing-its-restrictions-on-text-content-in-facebook-ad-images/585705 | Sept 2020 |
| 25 | YCloud: WhatsApp Status ads (launch date 2025-06-16) | https://www.ycloud.com/blog/whatsapp-status-ads | 2025-2026 (secondary) |

**Could not verify:** an official WhatsApp Status ad minimum size (Meta's Ads Guide page is 404); a WhatsApp Business app catalog pixel minimum (the WhatsApp FAQ gives none; Meta's catalog API says 500×500); YouTube and Shorts safe-zone numbers (Google publishes them only as template images); the width of TikTok's button column (measured by a third party); the Meta "40% bottom when a disclaimer is shown" rule; a Threads file-size cap; Google "≤20% text"; the claim that ">1/3 text lowers CTR".
