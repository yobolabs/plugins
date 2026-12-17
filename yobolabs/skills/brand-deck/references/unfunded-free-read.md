# Free reads without Apify (unfunded job, or no audit spend)

## Instagram

A refused audit take leaves the profile readable for free, signed out:

| Need | Source |
|---|---|
| Followers, following, post count, bio | the profile page's og meta: `curl` with User-Agent `facebookexternalhit/1.1`, read `og:description` |
| Grid tiles | signed-out profile in browser-use: each grid `img` gives src and alt (alt carries date and author); hrefs give `/p/<code>/` and `/reel/<code>/` |
| Likes, comments, date, caption per post | `/p/<code>/` og meta (`og:description`) |
| Reel cover image | the grid `img` src (a reel's `og:image` adds a play-button overlay) |
| Post date, posts a week, Reels share, last post | decode each grid post code, no network: alphabet `A-Z a-z 0-9 - _` as base 64 gives the id; date = (id >> 23) + 1314220021721 ms since the Unix epoch. The first tile can be pinned. |

Not readable signed out: post pages in a browser (no img or video). Images top out at 640 px.

Reel video (real frames for typeset assets): open the Reel page in browser-use and click the video; read `performance.getEntriesByType('resource')` for the media URLs, drop the `bytestart`/`byteend` query params, keep the track whose base64 `efg` JSON has the highest bitrate and a non-audio `vencode_tag`, download it (720x1280 mp4), then take frames with ffmpeg. A canvas capture of the blob video does not work headless.
Parse a fetched page with a script that writes only the og meta to json, then delete the html (see Gotchas).

## Google Maps and delivery apps

- Ratings for the brand and its competitors: signed-out Google Maps in browser-use. Open `/maps/search/<name and address>` (in the limited view a place URL or phone emulation can render blank): it gives rating, hours, website and order-online; the nearby search gives competitor ratings. Review counts are hidden, so write them "not verified" and drop the diagnostic slide.  - A chain with many stores: search `/maps/search/<brand> <city>` and read `document.body.innerText`; it lists every branch with its rating and an order-online marker. Report the branch count and the rating range and average as the Maps panel.

- Storefront photo for a location post: the place hero `img` src on googleusercontent, re-fetched with the size suffix `=w1080-h1350-k-no`, is a full-size real photo.
- GoFood restaurant pages block bots (WAF): not a photo source.
