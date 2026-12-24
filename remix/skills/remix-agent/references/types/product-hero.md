# Type: product hero

Back to [SKILL.md](../../SKILL.md). Load when a product moves through the shot(s) and nobody speaks.

- A scene is one continuous shot driven by its WHOLE ordered **keyframe sequence** (never start/end still pairs, which drop highlights between them). Beats are delineated, keyframes tickable, **highlight moments always in**, one reference set, one video.
- Storyboard = a **frame sheet** of 4-8 panels from the source's real frames, redrawn with the new product. Panel labels (order and time) are kept on the sheet; the video prompt forbids labels or numbers and QC checks every second for them.
- Keep ONE framing per locked shot (size, angle, lens); beats move only the subject.
- Redraw prompt: ONE continuous shot, same side and angle every panel, product rests as the old subject did, front label faces camera, no hands/people/effects not already there, never copy the character sheet's separate views, answer edge to edge at the sheet's own aspect ratio.
- Use the many-reference picture model for sheets (the 2-image model squares the sheet and pastes the character sheet).
- Re-theme every scene: purpose -> fit -> new idea (smallest change, source style kept, each scene its own product, no two scenes share an idea). A scene that does not fit is re-themed, never dropped; the closing brand or call-to-action scene is always kept. "Use this idea" is the merchant's tap, never automatic.
- First frame exactness: pick the video model that opens on an exact frame; per-scene clips are allowed here (no voices).
- The product stores one keyframe sheet per moving scene (moments = first frame, beat starts, stars, last frame). Known gap: a change over time with no beat or star (a colour change, a morph between items) is not planned as a moment, so the sheet misses it (builder map: `remix` skill `references/code-map.md`).
- An ad whose trick recolours the product (a creature or effect turns it another colour): the merchant's product keeps its real colours in every frame. Move the change onto the ad's character or set, using a colour her product really has (P5): a recoloured product is a variant she never supplied.
- Product sheet: turnaround from the merchant's own photos only, never a frame of the source ad.

## Making-of ads (ingredients turn into the product)

**A making-of ad needs a real recipe**. When the ad shows ingredients turning into the product, the swapped
ingredients must be a believable recipe for the merchant's product, with its MAIN raw ingredient in the most visible
slot (the biggest pile, the first pour). Write this into the prompt; a 1:1 ingredient swap is not enough.
On a swap this usually means more than one thing changes: use the storyboard pipeline (`../fast-swap.md` → "Swap only when ONE thing changes").
- When every shot shows only copies of the product moving as rigid objects (fanning, spinning, stacking, orbiting) with no people or speech, build the shots in code from the merchant's photo cut-out (`content-creation:motion-graphics`): measure hub, size and spread curve from a few source frames, and match the ad's cut frames. It keeps the label exact (P5) and pays for nothing (P4); a video model redraws the label.
  - Same case, but the copies come at the camera in perspective: model the product in Blender from its photo instead of a 2D cut-out. It works when the photo shows each visible side flat-on (a board, a card, a box). Take the outline from the edge without the drop shadow and mirror it, map the faces straight to the photo's pixels, and mirror the map on the back side so its words read correctly. Render with a transparent background and motion blur over the ad's own cleaned background, read each landing frame from the ad's picture and sound, and check the last pose for pieces cutting through each other. A round or soft product, or one with an unseen side, still needs a made part.
- Dial or label swap in code: when the ad's product is a watch, gauge or label face seen in a mostly static shot, track a distinct coloured region of the old face per frame (hue mask, convex hull, fitEllipse, low-order fit over time), scale it to the face edge, and warp the merchant's own photo of the face onto it with a symmetric-stretch affine (keeps 12 up). Grade it to the scene light and add a soft inner shadow. No paid call, and the brand text stays exactly as in her photo, which a video model would garble (P4, P5).
- Floating product swap in code: when the ad's product is one rigid object that floats or sways over a plain backdrop, track it per frame (label colour mask, minAreaRect: centre, width, tilt), fill it out of the frame, and put a cut-out of the merchant's photo on the same path (no photo and the product need answers ai: a cut-out of one drawn picture, the plain product alone on flat white, upright like the ad's product). A reveal out of a liquid or a shell reuses the ad's last clean frame of that shell, scaled and faded over the few reveal frames. No paid call, and the product stays the photo's own pixels (P4, P5). A product that turns to show other sides, or is held, still needs a made part.
  - Take the centre, the size and the fill mask from the product's whole outline (difference from the filled backdrop), and use the label track for tilt only: a label sits off the product's centre, so its track drifts as the camera pulls out and leaves the old product's base in the picture.
  - Before the fill, protect each set piece near the old product or title by its shape (a hull for a drop, a fitted circle for a ball), never by colour alone: reflections give the old product the set piece's colour, so slivers stay, and a text mask eats dark rims. Check a full-size crop of each touching edge on every frame of the contact.
- The real-frame swap draws the finished product in every panel of a transformation ad. Check the first panels before Approve; on a miss, Redo with one line per panel range: which panels show only the raw ingredient, which only the swirl or cover, and the first panel that may show the product and its plate. A later Redo names the panels to keep, or it drops beats that were right. In the Make words replace the "never morphs" PRODUCT rule and the OBJECT PERMANENCE rule with one line naming the transformation, and add the second before which the product must not be seen.

## Worn apparel

- Worn underwear or swimwear (on a person or a mannequin): Seedance can refuse the finished part as unsafe even when every input passed. After one such result, switch the part to Kling O3 + video with the ad's own (text-cleaned) shot as the motion reference, keeping the approved storyboard; rewording the inputs for Seedance does not change it.

## Stick products (balm, lipstick)

- A pale-pink or skin-tone stick is often refused by the video model's output check, even with no person in the shot; the picture model accepts it. Before a paid part, check whether the shot can be made in code from its storyboard picture (local warps for gel and bubbles, a lifted cap as its own layer). Keep the stick's cap on.
