# Move: Product Void 3D

Back to [SKILL.md](../../SKILL.md).

- **status:** stub
- **seen in:** `_yobo-context/_company/video-breakdowns/youtube-cDb-wPq0Iyk-claude-motion-graphics.md` (0:00–0:03 and 13:47–15:20 case tumbles in a black void, lid opens, buds lift out) — evidence only, never rules
- **frame strip:** `_yobo-context/_company/video-breakdowns/frames/cDb-wPq0Iyk-product-void-3d.jpg` (source)
- **tools:** Blender headless (`blender -b -P scene.py`), installed on the main Mac mini (run `which blender` elsewhere). The first Cycles GPU render on a machine can wait minutes before frame 1: let it finish

**Use when:** A physical product is the hero and must look photographed (premium launch look).
**Look:** Pure black void, the product lit by ONE key light from above/side, soft falloff, deep shadows; slow
turns, a lid opening, parts separating; macro passes with a shallow depth of field.

## Timing
- Each beat 1.5–3 s; camera always moving (orbit or push); cut only by a transform (part fills frame → next beat).

## Build
- Model from real reference photos (and dimensions); one area light + faint rim; Cycles; depth of field on the camera.
- Render frames headless; compose in Remotion with `stat-callout` text.
- Code-only (CSS/WebGL) versions of a physical product look flat and fake; use Blender for this move.

## Traps
- First passes get the shape wrong (case proportions, parts clipping through each other, wrong model variant).
  Check against the real product (SKILL.md § 5).
- Many copies of a rigid product falling or stacking: test every pair for overlap (oriented box, separating axis) on every frame of the flight, not only at rest. For a copy that touches an earlier one, retry its start point and tumble until it clears, and keep the try with the fewest touching frames. Run this before the full-size render: a small preview strip hides copies passing through each other.
- Product block textured from its photo: assign each face to front, side or top from the clean bevelled shape, then add the hand-made surface wobble; assigned after it, the seams between sides turn into steps. Look at one full-size frame of the last pose before rendering the whole shot.
