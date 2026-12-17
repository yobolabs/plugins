# Refilling a set region behind a person

For a static set region behind a person:

- Before matting, paint the pixels that match the clean plate with the fill. A figure-shaped bare region otherwise reads as a person.
- Gate the matte by the difference from the plate, scaled by a local tint map.
- Protect dark occluders only as large near-black components.
- Frames inside a dissolve are a mix of two frames, not a tint: rebuild the dissolve from refilled frames.
- A plain wall the person never leaves: fill the always-covered band by interpolating each row between clean columns on both sides (smoothed vertically), not by median or inpaint, which leave the figure's ghost.
