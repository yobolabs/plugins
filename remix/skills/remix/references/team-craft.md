# Team craft (from #media-production builds)
Rules the team's own remixes proved (2+ posts or a seen result). Source and evidence per rule: golden wiki team-learnings.md. A rule here never overrides Settled or P1-P8.
- Check every still against the real product photo at full size before paying for motion (count, text, marks, hands, levitation, steam). Fix cheapest first: crop or reuse, one edit pass, then reroll; else drop. Harm guarded: paying for motion on a wrong still.
- The real product photo is the reference: edit it, never redraw it. Add a second real photo when a detail drifts (sauce, print).
- Write counts in capitals with the layout ("EXACTLY SIX, three by two"); models over-fill.
- On branded or embossed products write "plain, NO lettering" and avoid flat lays; they invite readable marks.
- Keep only the clean 1-1.5 s of each generated clip; pours and stretches go wrong after about 2 s.
- A first bite with the utensil out of frame: the start picture shows one small bite already held between the front teeth, the end picture shows the smile. Food near the mouth with nothing holding it makes the video model invent a hand. Draw the whole face, then crop in code to the mouth. Use plain lunch words: "bare", "lips parted" and "no clothing" get the picture refused as unsafe.
- Read the reference ad's camera behaviour (cut length, light, lens, movement) and write it into every shot prompt.
- Keep light fixtures and pop-out objects out of food prompts; a dark subject beside a dark tool merges into one shape.
- One subject per cut, filling the frame; never a collage.
- Surface-morph transitions last at most half a beat, dark and blurred.
- Measure the beat grid from the audio; pick music neutral for the brand's culture.
- Keep text in the Instagram safe zone (y 250-1520, x < 940 on 1080x1920).
- Image-to-video starts from the brand's own stills; a real hook stays real footage.
- Last pass: delete anything that reads as generated (drawn effects, CGI props, cut-out plates).
- Motion graphics (hyperframes route): write the motion plan with a ban list and a seam ledger before animating.
- Held photo cut on the ad's cut frames: when the photo already matches the frame's aspect ratio, alternate a wide framing (whole product) and a close framing (zoom at least about 1.4x the wide, shifted sideways) at each cut. Small zoom or offset changes do not read as a cut and fail the export cut check; run the cut detector on the output and compare it with the ad's cut frames before upload.
- Before framing a merchant photo, look for burned-in text (social captions, stickers) and frame every shot, wide and close alike, so that text is outside the frame; text that shows in some shots and not others flickers at the cuts.

## Video words and the safety check

Video words never carry age words (juvenile, baby, young, little girl or boy), even for animals or objects: the video model's safety check reads them as a minor and refuses the part. Size a creature by comparison ("small, about as long as the product"). When a part is refused as unsafe content, strip age words and brand names from the words first (the product photo already shows the brand), then make it again once.

A shot where a person changes outfit is filtered when the words say they take clothes off or change them. Write the outcome: "in the next moment she stands in the same spot wearing <garment>".

- A render that must keep a reference picture (approved draft, kept part) sends that picture as the authority plus only the lines that do not describe the scene (product truth, no text, no logo, her change). Never repeat the scene or composition text the reference was made from: where text and picture disagree, the model follows the text.
- Back light in the words ("low sun behind") can put the sun into the frame, darken the shot and lose the start picture's framing. Describe the light as the start picture shows it ("bright soft daylight as in @Image1") and add "the sun is never in the frame: no sun disc, no flare, no dark foreground".
- A product that turns or rolls shows a back that no photo shows, and the model invents panels and small print on it. Give the back its own PRODUCT line: "the back is bare plain <body colour>: no panel, no box, no table, no barcode, no small print, no words; only <the bands that go all the way round>". A short "no words on the back" is not enough. The verdict says that the back is made by AI.
- Close-up food pictures: write the lens and "natural soft focus, no sharpening", say what the real surface is and is not ("thin smooth crust, never beaded or grainy"), and name the wrong material for a torn inside ("bread, not cheese: no strings, no webs"). "Macro" and "stretchy strands" alone give an over-sharp, artificial surface. Look at it at full size before the video part.
  - A food surface that came out glassy, beaded, scaly or grainy is not fixed by editing or ticking that picture: the fault is copied and gets stronger. Draw it fresh from the merchant's photo, with the framing in words ("photographed at normal reading distance, 85mm lens, soft focus fall-off, no micro detail"). Tick another drawn picture only when its own surface passes, to carry light and set.
