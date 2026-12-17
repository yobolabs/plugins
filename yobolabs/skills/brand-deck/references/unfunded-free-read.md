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

Not readable signed out: post pages in a browser (no img or video) and reel videos. Images top out at 640 px.
Parse a fetched page with a script that writes only the og meta to json, then delete the html (see Gotchas).

## Google Maps and delivery apps

- Ratings for the brand and its competitors: signed-out Google Maps (search list or place page) in browser-use. Review counts are hidden in the limited view, so leave them out and drop the diagnostic slide.
- Storefront photo for a location post: the place hero `img` src on googleusercontent, re-fetched with the size suffix `=w1080-h1350-k-no`, is a full-size real photo.
- GoFood restaurant pages block bots (WAF): not a photo source.
