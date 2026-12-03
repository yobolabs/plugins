# Effect: Logo Bug Bounce

Back to [SKILL.md](../../SKILL.md).

- **status:** proven 2026-12-04 (remix edit job, 15 s 1080x1920 ad)
- **seen in:** none (merchant request)
- **tools:** FFmpeg (overlay expressions), no Remotion needed

## When
The owner asks for their logo "in the corner", "bouncing", or as a watermark over the whole video.

## Look
- Logo tile about 15% of frame width (160 px on 1080), rounded corners (radius about 16% of the tile), soft drop shadow (black at 35%, blur 8, offset +4/+8 px).
- Pick the corner that is clear of faces, the product and our own platform mark; top-right is the usual pick when our mark is bottom-right. Keep the tile below the top platform UI band (landed top edge about 150 px on 1920).
- Bounce: y = landed - A*|sin(pi*(t - firstBeat)/beatPeriod)| with A about 36 px. It lands on each beat of the track the video already uses (the card's beat grid). Without a beat grid, use a 1 s period.

## Build
1. An opaque square logo gets rounded corners in code: scale to 4x, alpha mask with geq (inside the rounded rectangle → 255, else 0), scale down to the tile size (the downscale anti-aliases the edge). A logo that already has transparency keeps its own shape.
2. One filter_complex: split the tile; shadow branch = colorchannelmixer to black with aa=0.35, pad 20 px, boxblur 8; overlay the shadow, then the tile, both with the same bounce expression in y. `-loop 1` on the logo input with `shortest=1` on each overlay.
3. Map the source audio with `-c:a copy`, never re-encode or re-lay it; video libx264 crf 18 at the source fps, `+faststart`.

## Check
- Frame count and duration equal the source; scene-detect cut times equal the source's (0 frame drift); the audio streams compare byte-identical (`cmp` of `-map 0:a -c copy -f data`).
- A 10 fps strip of the corner over one beat shows the bounce; a 1-per-2 s contact sheet shows the logo on every frame and covering nothing important.

## Traps
- The default Homebrew ffmpeg has no drawtext, but this effect needs none (overlay only).
- Re-encoding the audio or re-cutting the video to add the logo breaks the "music laid once, cuts on the ad's frames" rule; the overlay pass must not touch either.
