# Type: mixed (video -> montage -> video)

Back to [SKILL.md](../../SKILL.md). Load when the source alternates moving shots and held stills.

- Per scene a type: `moving` (paid video), `still` (held picture), `keep` (merchant's clip used as is), `mine` (merchant's clip mined for a window).
- Windows tile the audio; moving scenes render whole seconds rounded up and play exact length; a short scene renders at the model minimum with all action in the first part of the window.
- Keep/mine clips: pick each clip's payoff moment (landing, reveal, label to camera) and put it on a beat with a beat after it; never a second window of a clip already shown unless it looks clearly different.
- Join: one music track laid once; moving parts encoded without audio unless voiced.
- Voiced moving parts follow `people-dialogue.md` rules for those parts only.

## Revealed world as a fixed plate

- When a hole, portal or window shows a world that does not move with the camera, test identity first: diff each frame against a clean plate frame (matched-pixel share ≈ hole size).
- If it holds, make ONE storyboard of the plate with the product, and replace in code only the pixels that match the old plate (seed d<5, grow d<22, edge ring d<60, fill enclosed holes). Every real frame stays; no video part is paid.
- Plate references have no occluders: a frame mid-push with rocks over part of the plate leaves old text unmatched there.
- Clean leftovers (a fading-in label) after compositing; inpainting the source first breaks the plate match.
