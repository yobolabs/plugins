# Type: collage

Back to [SKILL.md](../../SKILL.md). Load when the ad is a flat collage: a static paper or plain background, the product as a photo cut-out, drawn hands or stickers.

- Make it in code, not through storyboards and a video model: cut out the merchant's product photo (local matte), replace the old product's pixels with the ad's own background, place the cut-out where the old product stood, and draw the illustrated layers back on top. Each piece goes in the record as a `clip` take with tool ffmpeg, model code. Why: a video model redraws the product and its text (a plate, a label); the cut-out keeps it true and costs nothing (P4, P5).
- Illustrated hands come from the frame's sides: keep only skin-hue components that touch a side edge before re-layering them. Product shading in the same hue range otherwise rides along as skin.
- When the old product lands in the hands, reuse the last clean hand frame for those frames (or close the fists early) instead of painting skin over the product.
