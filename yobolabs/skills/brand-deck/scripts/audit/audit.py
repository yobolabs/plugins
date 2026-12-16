"""Social media audit: score + render one brand (or a batch) from a facts.json.

Both collectors (browser skill, Apify skill) write the same facts.json; this file
scores it, compares with the brand's previous audit and renders one 1080x1350 page.

  python audit.py score <facts.json> [--out DIR]   -> score.json + report.txt + audit_<date>.jpg (+ html)
  python audit.py batch <brands.csv> [--out ROOT]  -> scores every <ROOT>/<slug>/<date>/facts.json found for today
  python audit.py dates ig <shortcode>...           -> post date from an Instagram shortcode (no request needed)
  python audit.py dates tt <video_id>...            -> post date from a TikTok video id

Default output root: G:/Shared drives/Ops/CSM/_audits/<slug>/<date>/ (history there drives the "vs last" column).
"""
import csv, datetime as dt, html, json, re, statistics, subprocess, sys
from pathlib import Path

import os, shutil

# Output root: $AUDIT_ROOT, else Yobo's CSM drive when present, else ./audits
_CSM = Path(r"G:/Shared drives/Ops/CSM/_audits")
ROOT = Path(os.environ["AUDIT_ROOT"]) if os.environ.get("AUDIT_ROOT") else (_CSM if _CSM.parent.exists() else Path("audits"))


def find_chrome():
    for c in (os.environ.get("CHROME"), r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chromium-browser"), shutil.which("chrome")):
        if c and Path(c).exists():
            return c
    return None
WINDOW = 28  # days looked back for posting / video cadence

# ---------- helpers ----------
B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


def ig_date(shortcode):
    n = 0
    for ch in shortcode[:11]:
        n = n * 64 + B64.index(ch)
    return dt.datetime.fromtimestamp(((n >> 23) + 1314220021721) / 1000, dt.timezone.utc).date()


def tt_date(video_id):
    return dt.datetime.fromtimestamp(int(video_id) >> 32, dt.timezone.utc).date()


def num(v):
    """'105k' / '108.5K' / '5.6M' / '1,234' / 301 -> int"""
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return int(v)
    s = str(v).strip().replace(",", "").upper()
    mult = 1
    if s.endswith("K"):
        mult, s = 1_000, s[:-1]
    elif s.endswith("M"):
        mult, s = 1_000_000, s[:-1]
    elif s.endswith("B"):
        mult, s = 1_000_000_000, s[:-1]
    return int(round(float(s) * mult))


def short(n):
    if n is None:
        return "–"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M".replace(".0M", "M")
    if n >= 1_000:
        return f"{n / 1_000:.1f}K".replace(".0K", "K")
    return str(n)


def d(s):
    return dt.date.fromisoformat(str(s)[:10])


def guess_dest(title="", url="", cta=""):
    t = f"{title} {url} {cta}".lower()
    for k in ("gofood", "grabfood", "shopeefood", "tokopedia", "shopee", "whatsapp", "wa.me", "google.com/maps", "maps.app"):
        if k in t:
            return {"wa.me": "whatsapp", "google.com/maps": "google maps", "maps.app": "google maps"}.get(k, k)
    if "instagram" in t:
        return "instagram"
    if any(k in t for k in ("apps.apple", "play.google", "install", "go.link", "onelink", "app.link", "download the", " app ")):
        return "app"
    if not (title or url or cta).strip():
        return "boosted post"
    if url:
        return "website"
    return "unknown"


def ads_block(raw):
    """Meta Ad Library MCP result ({"results": "<json>"} or {"ads": [...]}) or Apify facebook-ads rows -> facts ads block."""
    if isinstance(raw, dict) and isinstance(raw.get("results"), str):
        raw = json.loads(raw["results"])
    total = raw.get("estimated_total_count") if isinstance(raw, dict) else None
    rows = raw.get("ads", []) if isinstance(raw, dict) else raw
    if total is None and rows and isinstance(rows[0].get("total"), int):  # Apify rows carry the library total
        total = rows[0]["total"]
    items = []
    for r in rows:
        snap = r.get("snapshot") or {}
        start = r.get("ad_delivery_start_time") or r.get("start_date") or r.get("startDate") or r.get("start_date_string")
        if isinstance(start, (int, float)):
            start = dt.datetime.fromtimestamp(start, dt.timezone.utc).date().isoformat()
        title = r.get("ad_creative_link_title") or snap.get("title") or snap.get("link_description") or ""
        url = snap.get("link_url") or r.get("link_url") or ""
        cta = snap.get("cta_text") or r.get("cta_text") or ""
        items.append({"id": str(r.get("id") or r.get("ad_archive_id") or r.get("adArchiveID") or ""),
                      "start": str(start)[:10] if start else None, "title": title[:80], "cta": cta, "url": url,
                      "dest": guess_dest(title, url, cta)})
    return {"active": total if total is not None else len(items), "items": items}


# ---------- scoring ----------
def band(x, cuts):
    """cuts = (c3, c2, c1): x>=c3 ->3, >=c2 ->2, >=c1 ->1, else 0"""
    if x is None:
        return None
    return 3 if x >= cuts[0] else 2 if x >= cuts[1] else 1 if x >= cuts[2] else 0


def window_count(dates, today, since):
    """Posts in the window. Scrapers return a capped list (IG ~12, TikTok 20): if every item is inside the
    window, the real count is higher, so extrapolate from the rate over the span the list covers."""
    if not dates:
        return None, False
    n = sum(1 for x in dates if x > since)
    if n == len(dates) and n >= 8:
        span = max((today - min(dates)).days, 1)
        return max(n, round(n * WINDOW / span)), True
    return n, False


SEASON = re.compile(r"christmas|xmas|natal|noel|new ?year|tahun baru|\bnye\b|12[.\s]?12|harbolnas|holiday|liburan|festive|"
                    r"season|december|desember|wishlist|hampers|kado|\bgift|ramadan|lebaran|idul|imlek|\bcny\b|valentine|"
                    r"black friday|cyber monday|11[.\s]?11|payday|gajian|thanksgiving", re.I)
OFFER = re.compile(r"promo|diskon|discount|%|\boff\b|sale|deal|bundl|b1g1|buy ?1|beli ?1|gratis|free|hemat|voucher|cashback|"
                   r"potongan|harga spesial|special price|giveaway|merch|limited|paket|pre-?order|\bpesan\b|\border\b|hampers|kado", re.I)
ACTION = re.compile(r"\b(order|pesan|book|booking|reserv\w*|dm|whatsapp|wa|chat|shop|beli|download|klik|click|tap|visit|"
                    r"delivery|gofood|grabfood|shopeefood|link)\b|[⤵\U0001F447⬇]", re.I)
HOURS = re.compile(r"\b\d{1,2}[.:]\d{2}\s*[-–]\s*\d{1,2}[.:]\d{2}|\b\d{1,2}\s*(am|pm)\b|open (daily|everyday|every day|24)|"
                   r"buka (setiap|tiap|24|jam|mulai)|jam (buka|operasional)|24\s*(jam|hours|/7)|\bhours\b|"
                   r"\b(mon|senin)\w*\s*[-–]", re.I)


def pct(x, dp=0):
    return None if x is None else f"{x * 100:.{dp}f}%"


def score(f):
    """Marketing Health Score: 6 checks against a target, each 0-3 (None = no data, left out of the total).
    Meta ads are reported next to it but not scored, so brands with and without ad data compare fairly."""
    today = d(f["date"])
    since = today - dt.timedelta(days=WINDOW)
    ig, tt, ads = f.get("ig") or {}, f.get("tiktok") or {}, f.get("ads") or {}
    posts = [p for p in ig.get("posts", []) if p.get("date")]
    vids = tt.get("videos", [])
    m = {}
    # 1 posts per week (Instagram feed)
    ig_dates = [d(x) for x in ig.get("recent_dates", [])] or [d(p["date"]) for p in posts]
    n, m["ig_est"] = window_count(ig_dates, today, since)
    m["ig_posts_28d"] = n
    m["posts_per_week"] = round(n / (WINDOW / 7), 1) if n is not None else None
    # 2 video share of Instagram posts (reels / videos)
    recent = [p for p in posts if d(p["date"]) > since] or posts
    m["video_share"] = round(sum(p.get("type") == "video" for p in recent) / len(recent), 2) if recent else None
    # 3 holiday offer: a seasonal post with an offer in the last 14 days (IG captions, TikTok captions, new ads)
    s14 = today - dt.timedelta(days=14)
    cands = [("Instagram", p) for p in posts if d(p["date"]) > s14] + [("TikTok", v) for v in vids if d(v["date"]) > s14]
    cands += [("Meta ad", {"caption": a.get("title", ""), "date": a["start"], "url": ""}) for a in ads.get("items", [])
              if a.get("start") and d(a["start"]) > s14]
    # captions seen anywhere (not only the last 14 days): a quiet account scores 0 here, not "no data"
    have_caps = any(c.get("caption") for _, c in cands) or any(p.get("caption") for p in posts + vids)
    seasonal = [(w, c) for w, c in cands if SEASON.search(c.get("caption") or "")]
    offers = [(w, c) for w, c in seasonal if OFFER.search(c.get("caption") or "")]
    m["holiday_posts"] = len(offers)
    m["holiday_seasonal_only"] = len(seasonal) - len(offers)
    ex = (offers or seasonal)
    m["holiday_example"] = (ex[0][0] + ": " + re.sub(r"\s+", " ", ex[0][1].get("caption") or "")[:90]) if ex else None
    # 4 bio: link, call to action, hours
    bio = re.sub(r"#\w+", " ", " ".join(x for x in (ig.get("bio"), tt.get("bio")) if x))  # hashtags aren't hours/CTAs
    if bio or ig.get("link") or tt.get("link"):
        m["bio_link"] = bool(ig.get("link") or tt.get("link"))
        m["bio_action"] = bool(ACTION.search(bio))
        m["bio_hours"] = bool(HOURS.search(bio))
    # 5 views / followers: median of the last 10 TikToks (else Instagram video views)
    views = [num(v.get("views")) for v in vids[:10] if num(v.get("views")) is not None]
    fol = num(tt.get("followers"))
    if not views:
        views, fol = [num(p.get("views")) for p in posts if num(p.get("views"))], num(ig.get("followers"))
    m["median_views"] = int(statistics.median(views)) if views else None
    m["reach_ratio"] = round(m["median_views"] / fol, 3) if views and fol else None
    m["tt_median_views"], m["tt_top_views"] = m["median_views"], (max(views) if views else None)
    # 6 engagement: median (likes + comments) / followers over recent Instagram posts, else TikTok
    eng = [(p.get("likes") or 0) + (p.get("comments") or 0) for p in posts if p.get("likes") is not None]
    m["likes_hidden"] = bool(posts) and len(eng) < len(posts) / 2      # the account hides likes: too few posts to judge
    if m["likes_hidden"]:
        eng = []
    igf = num(ig.get("followers"))
    m["engagement"] = round(statistics.median(eng) / igf, 4) if eng and igf else None
    if m["engagement"] is None and vids and num(tt.get("followers")):
        e2 = [(num(v.get("likes")) or 0) + (num(v.get("comments")) or 0) for v in vids[:10] if v.get("likes") is not None]
        m["engagement"] = round(statistics.median(e2) / num(tt.get("followers")), 4) if e2 else None
    # top post: most-viewed TikTok, else most-liked Instagram post
    tv = [v for v in vids if num(v.get("views")) and d(v["date"]) > since] or [v for v in vids if num(v.get("views"))]
    if tv:
        t = max(tv, key=lambda v: num(v["views"]))
        m["top"] = {"where": "TikTok", "metric": f'{short(num(t["views"]))} views',
                    **{k: t.get(k) for k in ("date", "url", "thumb", "caption")}}
    elif eng:
        pool = [] if m.get("likes_hidden") else [p for p in posts if p.get("likes") is not None]
        t = max([p for p in pool if d(p["date"]) > since] or pool, key=lambda p: p["likes"] + (p.get("comments") or 0))
        m["top"] = {"where": "Instagram", "metric": f'{short(t["likes"])} likes',
                    **{k: t.get(k) for k in ("date", "url", "thumb", "caption")}}
    # profile mismatches (shown as "Also check", not scored)
    flags = [x for x in f.get("facts", []) if x.get("flag")]
    m["flags"] = len(flags)
    # Meta ads (reported, not scored)
    items = ads.get("items", [])
    m["ads_active"] = num(ads.get("active")) if ads.get("active") is not None else None
    m["ads_new_14d"] = sum(1 for a in items if a.get("start") and d(a["start"]) > s14) if items else None
    known = [a for a in items if a.get("dest") and a["dest"] != "unknown"]
    fit_keys = {k.lower() for k in f.get("sell_dest", [])}
    m["ads_read"], m["ads_dest_known"] = len(items), len(known)
    m["ads_fit"] = sum(1 for a in known if a["dest"].lower() in fit_keys)

    S = {
        "posting": band(m["posts_per_week"], (3, 2, 1)),
        "video": band(m["video_share"], (.5, .35, .2)),
        "holiday": (None if not have_caps and not seasonal else 3 if offers else 1 if seasonal else 0),
        "bio": (m["bio_link"] + m["bio_action"] + m["bio_hours"]) if "bio_link" in m else None,
        "reach": band(m["reach_ratio"], (.3, .15, .05)),
        "engagement": band(m["engagement"], (.02, .01, .005)),
    }
    got = [v for v in S.values() if v is not None]
    total = round(100 * sum(got) / (3 * len(got))) if got else None
    return {"date": f["date"], "brand": f["brand"], "slug": f["slug"], "handle": ig.get("handle") or tt.get("handle"),
            "scores": S, "total": total, "metrics": m, "flags": [x["label"] + ": " + x["text"] for x in flags]}


LABELS = {"posting": "Posts per week", "video": "Video", "holiday": "Holiday offer", "bio": "Bio",
          "reach": "Views ÷ followers", "engagement": "Engagement"}
TARGET = {"posting": "target 3–5", "video": "target 50%+", "holiday": "in the last 14 days", "bio": "",
          "reach": "target 30%+", "engagement": "target 2%+"}
OK, NO = "✓", "✗"


def value(k, m):
    ck = lambda b: OK if b else NO
    if k == "posting":
        return None if m["posts_per_week"] is None else f'{"~" if m.get("ig_est") else ""}{m["posts_per_week"]:g}'
    if k == "video":
        return pct(m["video_share"])
    if k == "holiday":
        return (f'Yes, {m["holiday_posts"]} post' + ("s" if m["holiday_posts"] > 1 else "")) if m["holiday_posts"] else "None yet"
    if k == "bio":
        return None if "bio_link" not in m else f'Link {ck(m["bio_link"])}  Action {ck(m["bio_action"])}  Hours {ck(m["bio_hours"])}'
    if k == "reach":
        return pct(m["reach_ratio"])
    if k == "engagement":
        return pct(m["engagement"], 1)


# "What it means": the weakest checks in plain words, led by the strongest thing
WEAK = {"posting": lambda m: "you post " + ("under once" if (m["posts_per_week"] or 0) < 1 else f'about {m["posts_per_week"]:g} times') + " a week",
        "video": lambda m: f'only {pct(m["video_share"])} of your posts are video',
        "holiday": lambda m: "you haven't told anyone what to buy for the holidays",
        "bio": lambda m: "your bio doesn't " + ("give a link" if not m.get("bio_link") else "say how to order" if not m.get("bio_action") else "show your opening hours"),
        "reach": lambda m: f'a typical video reaches only {pct(m["reach_ratio"])} of your followers',
        "engagement": lambda m: f'only {pct(m["engagement"], 1)} of followers react to a post'}
STRONG = {"posting": "you post often", "video": "you already lead with video", "holiday": "your holiday offer is out",
          "bio": "your bio tells people what to do", "reach": "your videos travel past your followers",
          "engagement": "your followers react to what you post"}


def insight(f, sc):
    if f.get("insight"):
        return f["insight"]
    S, m = sc["scores"], sc["metrics"]
    weak = sorted([k for k, v in S.items() if v is not None and v < 2], key=lambda k: S[k])[:2]
    best = max((k for k, v in S.items() if v is not None), key=lambda k: S[k], default=None)
    lead = STRONG[best] if best and S[best] >= 2 else (f'your best post got {m["top"]["metric"]}' if m.get("top") else "")
    if not weak:
        return (lead[:1].upper() + lead[1:] + ". Keep the rhythm and test one new format a week.") if lead else ""
    body = " and ".join(WEAK[k](m) for k in weak)
    return (lead[:1].upper() + lead[1:] + ", but " + body + ".") if lead else (body[:1].upper() + body[1:] + ".")


DEFAULT_CTA = "Get a month like this → yobolabs.ai"


def top_line(f, m):
    t = m.get("top")
    if not t:
        return None
    what = f.get("top_post_note") or ('"' + re.sub(r"\s+", " ", t.get("caption") or "").strip()[:70] + '…"')
    return f'{t["metric"]} on {t["where"]}, {what}'


def text_report(f, sc, prev):
    m, S = sc["metrics"], sc["scores"]
    head = f'@{sc["handle"] or sc["slug"]} · Marketing Health Score: {sc["total"] if sc["total"] is not None else "–"}/100'
    if prev and prev.get("total") is not None and sc["total"] is not None:
        dd = sc["total"] - prev["total"]
        head += f'  ({"+" if dd >= 0 else ""}{dd} vs {prev["date"]})'
    L = [head, ""]
    for k, lab in LABELS.items():
        v = value(k, m)
        if v is None:
            L.append(f"{lab:<18} no data")
        elif k == "bio":
            L.append(f"{lab:<18} {v}")
        else:
            ok = f" {OK}" if S[k] == 3 and k != "holiday" else ""
            L.append(f"{lab:<18} {v:<10} {TARGET[k]}{ok}".rstrip())
    if m.get("ads_active") is not None:
        a = f'{m["ads_active"]} live' + (f', {m["ads_new_14d"]} new in 14 days' if m.get("ads_new_14d") is not None else "")
        if m.get("ads_dest_known"):
            a += f' · {m["ads_fit"]} of {m["ads_dest_known"]} go where you sell'
        L.append(f"{'Meta ads':<18} {a}")
    tl = top_line(f, m)
    if tl:
        L += ["", "Your top post: " + tl]
        if m["top"].get("url"):
            L.append(m["top"]["url"])
    ins = insight(f, sc)
    if ins:
        L += ["", "What it means: " + ins]
    if sc["flags"]:
        L += ["", "Also check: " + "; ".join(sc["flags"][:3])]
    nxt = f.get("next_posts") or []
    if nxt:
        L += ["", "Your next 3 posts, made by Yobo from your photos:"]
        L += [f'[post {i + 1}] {p.get("caption") or ""} {p.get("link") or ""}'.rstrip() for i, p in enumerate(nxt[:3])]
    L += ["", f.get("cta") or DEFAULT_CTA]
    return "\n".join(L)


# ---------- history ----------
def previous(out_dir, slug, date):
    base = out_dir.parent if out_dir.name == date else out_dir
    best = None
    for p in sorted(base.glob("*/score.json")):
        if p.parent.name < date:
            best = p
    return json.loads(best.read_text(encoding="utf-8")) if best else None


# ---------- render ----------
CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;background:#F5F1E8;color:#0C0E0A;font-family:Inter,"Segoe UI",Arial,sans-serif;padding:56px 60px 50px;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:flex-start}
.k{font-size:18px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#6b6a63}
h1{font-size:68px;font-weight:800;letter-spacing:-.03em;line-height:.95;margin-top:12px}
.h{font-size:22px;color:#6b6a63;margin-top:8px;font-weight:600}
.tot{background:#0C0E0A;color:#F5F1E8;border-radius:26px;padding:18px 28px;text-align:center;min-width:210px}
.tot b{display:block;font-size:88px;font-weight:800;letter-spacing:-.04em;line-height:1;color:#6FED45}
.tot span{font-size:16px;color:#cfcac0}
.rows{margin-top:28px;background:#fff;border-radius:22px;padding:6px 26px}
.row{display:grid;grid-template-columns:250px 1fr 210px 150px;align-items:center;gap:16px;padding:15px 0;border-bottom:1px solid #EEE9DF}
.row:last-child{border-bottom:0}
.row h3{font-size:23px;font-weight:800}
.v{font-size:26px;font-weight:800;letter-spacing:-.01em}
.v.sm{font-size:20px;font-weight:700;letter-spacing:0}
.t{font-size:17px;color:#6b6a63}
.ok{color:#2d8f14;font-weight:800}.no{color:#c43d22;font-weight:800}
.dots{display:flex;gap:6px}
.dot{flex:1;height:14px;border-radius:7px;background:#E6E1D6}
.dot.on{background:#0C0E0A}.s3 .dot.on{background:#3FB81C}.s0 .dot{background:#F2D4CC}
.na{opacity:.45}
.ads{margin-top:12px;font-size:18px;color:#3d3c37;padding:0 6px}
.ads b{font-weight:800}
.mid{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:20px}
.card{background:#fff;border-radius:22px;padding:22px 24px}
.card h4,.dark h4{font-size:15px;letter-spacing:.08em;text-transform:uppercase;color:#6b6a63;margin-bottom:10px}
.tp{display:flex;gap:16px;align-items:flex-start}
.tp img{width:120px;height:150px;object-fit:cover;border-radius:12px;flex-shrink:0;background:#E6E1D6}
.tp b{display:block;font-size:30px;font-weight:800;letter-spacing:-.02em}
.tp p{font-size:17px;color:#3d3c37;margin-top:6px;line-height:1.35}
.dark{background:#0C0E0A;color:#F5F1E8;border-radius:22px;padding:22px 24px}
.dark h4{color:#6FED45}
.dark p{font-size:21px;line-height:1.38}
.flag{margin-top:14px;font-size:16px;color:#c43d22;font-weight:600;padding:0 6px}
.next{margin-top:18px}
.next h4{font-size:15px;letter-spacing:.08em;text-transform:uppercase;color:#6b6a63;margin-bottom:10px}
.np{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.np img{width:100%;height:230px;object-fit:cover;object-position:center top;border-radius:14px}
.cta{margin-top:auto;background:#6FED45;color:#0C0E0A;border-radius:999px;padding:20px 30px;font-size:24px;font-weight:800;text-align:center}
"""


def render(f, sc, prev, out_html, out_jpg, thumb=None):
    m, S = sc["metrics"], sc["scores"]
    e = html.escape
    rows = []
    for k, lab in LABELS.items():
        s, v = S[k], value(k, m)
        dots = "".join(f'<div class="dot{" on" if s is not None and i < s else ""}"></div>' for i in range(3))
        if k == "bio" and v:
            vv = "  ".join(f'{w} <span class="{"ok" if m[key] else "no"}">{OK if m[key] else NO}</span>'
                           for w, key in (("Link", "bio_link"), ("Action", "bio_action"), ("Hours", "bio_hours")))
            cls, tgt = "v sm", ""
        else:
            vv, cls = e(v or "no data"), "v"
            tgt = e(TARGET[k]) + (f' <span class="ok">{OK}</span>' if s == 3 and k != "holiday" else "")
        rows.append(f'<div class="row{" na" if s is None else ""}"><h3>{e(lab)}</h3><div class="{cls}">{vv}</div>'
                    f'<div class="t">{tgt}</div><div class="dots s{s if s is not None else "x"}">{dots}</div></div>')
    ads = ""
    if m.get("ads_active") is not None:
        a = f'<b>{m["ads_active"]} live</b>' + (f', {m["ads_new_14d"]} new in 14 days' if m.get("ads_new_14d") is not None else "")
        if m.get("ads_dest_known"):
            a += f' · <b>{m["ads_fit"]} of {m["ads_dest_known"]}</b> go where you sell'
        ads = f'<div class="ads">Meta ads: {a}</div>'
    t = m.get("top")
    top = ""
    if t:
        img = f'<img src="{Path(thumb).resolve().as_uri()}">' if thumb else ""
        note = f.get("top_post_note") or re.sub(r"\s+", " ", t.get("caption") or "").strip()[:110]
        top = (f'<div class="card"><h4>Your top post</h4><div class="tp">{img}<div><b>{e(t["metric"])}</b>'
               f'<p>{e(t["where"])} · {e(note)}</p></div></div></div>')
    ins = insight(f, sc)
    mid = f'<div class="mid">{top}<div class="dark"><h4>What it means</h4><p>{e(ins)}</p></div></div>' if (top or ins) else ""
    nxt = [p for p in (f.get("next_posts") or [])[:3] if p.get("img")]
    nx = ""
    if nxt:
        nx = ('<div class="next"><h4>Your next 3 posts, made by Yobo from your photos</h4><div class="np">' +
              "".join(f'<img src="{Path(p["img"]).resolve().as_uri()}">' for p in nxt) + "</div></div>")
    flag = "" if nxt else "".join(f'<div class="flag">⚑ {e(x)}</div>' for x in sc["flags"][:2])
    tdelta = ""
    if prev and prev.get("total") is not None and sc["total"] is not None:
        dd = sc["total"] - prev["total"]
        tdelta = f' · {"+" if dd >= 0 else ""}{dd} vs last'
    when = d(f["date"]).strftime("%#d %b %Y" if sys.platform == "win32" else "%-d %b %Y")
    handle = f'@{sc["handle"]}' if sc.get("handle") else ""
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="top"><div><div class="k">Marketing health score · {e(when)}</div><h1>{e(f["brand"])}</h1><div class="h">{e(handle)}</div></div>
<div class="tot"><b>{sc["total"] if sc["total"] is not None else "–"}</b><span>out of 100{e(tdelta)}</span></div></div>
<div class="rows">{"".join(rows)}</div>{ads}{mid}{nx}{flag}
<div class="cta">{e(f.get("cta") or DEFAULT_CTA)}</div>
</body></html>"""
    out_html.write_text(doc, encoding="utf-8")
    png = out_jpg.with_suffix(".png")
    chrome = find_chrome()
    if not chrome:
        try:  # fallback: Playwright's bundled Chromium
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                b = p.chromium.launch()
                pg = b.new_page(viewport={"width": 1080, "height": 1350})
                pg.goto(out_html.resolve().as_uri())
                pg.screenshot(path=str(png))
                b.close()
        except Exception as ex:
            print(f"  (no Chrome/Playwright, image skipped: {ex}; open {out_html.name} instead)")
            return
    else:
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        "--allow-file-access-from-files", "--window-size=1080,1350", f"--screenshot={png}",
                        out_html.resolve().as_uri()], check=True, capture_output=True, timeout=90)
    from PIL import Image
    Image.open(png).convert("RGB").save(out_jpg, quality=92)
    png.unlink()


def fetch_thumb(m, out_dir):
    """Save the top post's thumbnail next to the audit (CDN links expire, so do it at score time)."""
    p = out_dir / "top_post.jpg"
    if p.exists():
        return p
    url = (m.get("top") or {}).get("thumb")
    if not url:
        return None
    try:
        import urllib.request
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            data = r.read()
        from PIL import Image
        import io
        Image.open(io.BytesIO(data)).convert("RGB").save(p, quality=90)
        return p
    except Exception:
        return None


def run_score(facts_path, out=None):
    fp = Path(facts_path)
    f = json.loads(fp.read_text(encoding="utf-8"))
    out_dir = Path(out) if out else fp.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    sc = score(f)
    prev = previous(out_dir, f["slug"], f["date"])
    (out_dir / "score.json").write_text(json.dumps(sc, indent=2, ensure_ascii=False), encoding="utf-8")
    txt = text_report(f, sc, prev)
    (out_dir / "report.txt").write_text(txt, encoding="utf-8")
    jpg = out_dir / f"audit_{f['slug']}_{f['date']}.jpg"
    render(f, sc, prev, out_dir / "audit.html", jpg, fetch_thumb(sc["metrics"], out_dir))
    line = " ".join(f"{k}={v}" for k, v in sc["scores"].items())
    print(f"{f['brand']}: {sc['total']}/100  {line}" + (f"  (last {prev['date']}: {prev['total']})" if prev else ""))
    print(f"  -> {jpg}\n  -> {out_dir / 'report.txt'}")
    return sc


def main(a):
    sys.stdout.reconfigure(encoding="utf-8")
    if not a:
        print(__doc__)
        return
    if a[0] == "score":
        out = a[a.index("--out") + 1] if "--out" in a else None
        run_score(a[1], out)
    elif a[0] == "batch":
        root = Path(a[a.index("--out") + 1]) if "--out" in a else ROOT
        date = a[a.index("--date") + 1] if "--date" in a else dt.date.today().isoformat()
        rows = list(csv.DictReader(open(a[1], encoding="utf-8-sig")))
        res = []
        for r in rows:
            fp = root / r["slug"] / date / "facts.json"
            if not fp.exists():
                print(f"{r['slug']}: no facts.json for {date}, skipped")
                continue
            res.append(run_score(fp))
        if res:
            summary = root / f"_summary_{date}.csv"
            with open(summary, "w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow(["brand", "total"] + list(LABELS))
                for s in sorted(res, key=lambda s: -(s["total"] or 0)):
                    w.writerow([s["brand"], s["total"]] + [s["scores"][k] for k in LABELS])
            print("summary ->", summary)
    elif a[0] == "ads":
        # audit.py ads <mcp_or_apify.json> -> prints ads block {active, items} to paste into facts.json
        blk = ads_block(json.loads(Path(a[1]).read_text(encoding="utf-8")))
        if "--into" in a:  # merge into an existing facts.json (keeps page_id/country)
            fp = Path(a[a.index("--into") + 1])
            f = json.loads(fp.read_text(encoding="utf-8"))
            f.setdefault("ads", {}).update(blk)
            fp.write_text(json.dumps(f, indent=2, ensure_ascii=False), encoding="utf-8")
            from collections import Counter
            print(f"ads: {blk['active']} active, {len(blk['items'])} read ->", dict(Counter(x["dest"] for x in blk["items"])))
        else:
            print(json.dumps(blk, indent=2, ensure_ascii=False))
    elif a[0] == "dates":
        fn = ig_date if a[1] == "ig" else tt_date
        for x in a[2:]:
            print(x, fn(x))
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
