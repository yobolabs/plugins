"""Turn an audit folder into the visual story: one headline + 3 phone panels with big numbers vs targets.

  python visual.py <audit_dir> [<audit_dir> ...] [--fresh] [--no-deck] [--slides FOLDER_ID] [--share-domain yobo.id]

<audit_dir> holds facts.json + score.json (from apify_collect.py / audit.py score). Writes into it:
  story.json      the editable story (headline, 3 panels x 3 stats). Kept between runs; --fresh rebuilds it.
                  Stats with "todo" are for the agent to fill (e.g. Yelp Flag/Love from the reviews); until filled
                  they are skipped and the next stat is shown.
  onepager.png    the 1-page image (benchmark: headline + 3 phones), 1600x900 @2x
  brief.txt       copy-paste text (headline, panel lines, then the Marketing Health Score report)
  deck.pptx       5 slides: story, top post, what it means, next 3 posts, score + CTA
  phone_<key>.png each phone on its own (for decks / chats)
Real screenshots: drop shots/<key>.png (instagram, tiktok, maps, yelp, ads) into the audit folder and the phone shows
it; otherwise the phone screen is rebuilt from the scraped data.
--slides FOLDER_ID uploads deck.pptx to Google Drive as native Google Slides (needs gcloud with Drive scope).
"""
import datetime as dt, html, io, json, re, shutil, statistics, subprocess, sys, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from audit import find_chrome, text_report, previous, LABELS, DEFAULT_CTA  # noqa: E402

e = html.escape
RED, GREEN, INK, GREY = "#D8402B", "#2E8B4F", "#17140F", "#77716A"
PREF = ["instagram", "maps", "yelp", "tiktok", "ads"]
TITLES = {"instagram": "Instagram", "tiktok": "TikTok", "maps": "Google Maps", "yelp": "Yelp", "ads": "Meta ads"}


def d(s):
    return dt.date.fromisoformat(s[:10])


def n(x):
    if x is None:
        return "–"
    if isinstance(x, float) and not x.is_integer():
        return f"{x:,.1f}"
    return f"{int(x):,}"


def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


# ---------------------------------------------------------------- story
def stat(big, label, target=None, miss=True, note=None, todo=None):
    return {"big": big, "label": label, "target": target, "miss": miss, "note": note, **({"todo": todo} if todo else {})}


def ig_stats(f, sc):
    ig, m, today = f.get("ig") or {}, sc["metrics"], d(f["date"])
    if not ig.get("handle"):
        return None
    posts = [p for p in ig.get("posts", []) if p.get("date")]
    dates = sorted({x for x in ig.get("recent_dates", [])} | {p["date"] for p in posts}, reverse=True)
    out = []
    if dates:
        gap = (today - d(dates[0])).days
        out.append(stat(str(gap), "days since the last post" if gap != 1 else "day since the last post",
                        "Target: every 2 days", gap > 2))
    ppw = m.get("posts_per_week")
    if ppw is not None:
        out.append(stat(f"{ppw:g}", "posts a week", "Target: 3–5 a week", ppw < 3))
    since = today - dt.timedelta(days=28)
    vids = [p for p in posts if p.get("type") == "video"]
    pics = [p for p in posts if p.get("type") != "video"]
    rv = len([p for p in vids if d(p["date"]) > since]) / 4
    mv, mp = med([p.get("likes") for p in vids if (p.get("likes") or -1) >= 0]), med([p.get("likes") for p in pics if (p.get("likes") or -1) >= 0])
    if vids and mv and mp:
        x = mv / mp
        lbl = f"Reels a week, {x:.0f}× the likes of photos" if x >= 1.5 else "Reels a week"
        out.append(stat(f"{rv:.1f}".rstrip("0").rstrip(".") or "0", lbl, "Target: more Reels" if x >= 1.5 else "Target: 2+ a week",
                        (m.get("video_share") or 0) < .5 or rv < 2))
    eng = m.get("engagement")
    if eng is not None:
        out.append(stat(f"{eng * 100:.1f}%", "of followers like or comment", "Target: 2%+", eng < .02))
    if not ig.get("link"):
        out.append(stat("No", "link in bio", "Target: yes", True))
    sub = f'{n(ig.get("followers"))} followers'
    return {"key": "instagram", "title": "Instagram", "sub": sub, "stats": out}


def tt_stats(f, sc):
    tt, m = f.get("tiktok") or {}, sc["metrics"]
    if not tt.get("handle"):
        return None
    out = []
    if m.get("reach_ratio") is not None:
        out.append(stat(f'{m["reach_ratio"] * 100:.0f}%', "views per video vs followers", "Target: 30%+",
                        m["reach_ratio"] < .3))
    vids = tt.get("videos", [])
    today = d(f["date"])
    if vids:
        k = len([v for v in vids if v.get("date") and (today - d(v["date"])).days < 28]) / 4
        out.append(stat(f"{k:g}", "TikToks a week", "Target: 3+ a week", k < 3))
        gap = (today - d(max(v["date"] for v in vids if v.get("date")))).days
        out.append(stat(str(gap), "days since the last TikTok" if gap != 1 else "day since the last TikTok",
                        "Target: every 2 days", gap > 2))
    if m.get("tt_top_views"):
        out.append(stat(n(m["tt_top_views"]), "views on your best recent video", None, False))
    return {"key": "tiktok", "title": "TikTok", "sub": f'{n(tt.get("followers"))} followers', "stats": out}


def maps_stats(f, sc):
    mp = f.get("maps")
    if not mp:
        return None
    out = []
    lead = mp.get("leader")
    if lead and (lead.get("reviews") or 0) > 1.5 * (mp.get("reviews") or 0):
        out.append(stat(n(lead["reviews"]), f'reviews at {lead["name"]} nearby', None, True,
                        f'you have {n(mp.get("reviews"))}'))
    if not mp.get("website"):
        out.append(stat("No", "website on the listing", "Target: yes", True))
    if mp.get("stars") is not None:
        out.append(stat(f'{mp["stars"]:g}', "star rating", "Target: 4.5 or more", mp["stars"] < 4.5))
    got = mp.get("reviews_fetched") or 0
    if got >= 5:
        r = mp.get("owner_replies") or 0
        out.append(stat(f"{r}/{got}", "newest reviews answered", "Target: all", r < got * .8))
    if not mp.get("hours_listed"):
        out.append(stat("No", "opening hours listed", "Target: yes", True))
    return {"key": "maps", "title": "Google Maps", "sub": f'{mp.get("stars") or "–"} stars, {n(mp.get("reviews"))} reviews',
            "stats": out}


def yelp_stats(f, sc):
    y = f.get("yelp")
    if not y:
        return None
    out = []
    if y.get("stars") is not None:
        out.append(stat(f'{y["stars"]:g}', "star rating", "Target: 4 or more", y["stars"] < 4))
    out.append(stat("Flag", "", None, True, "what guests complain about most",
                    todo="read yelp.recent_reviews (and maps.recent_reviews), write the top complaint in 2-5 words as label"))
    out.append(stat("Love", "", None, False, "what guests praise most",
                    todo="read the reviews, write the top praise in 2-5 words as label"))
    rr = y.get("recent_reviews") or []
    if rr:
        a = sum(1 for r in rr if r.get("owner_reply"))
        out.append(stat(f"{a}/{len(rr)}", "newest reviews answered", "Target: all", a < len(rr) * .8))
    return {"key": "yelp", "title": "Yelp", "sub": f'{y.get("stars") or "–"} stars, {n(y.get("reviews"))} reviews',
            "stats": out}


def ads_stats(f, sc):
    m = sc["metrics"]
    if m.get("ads_active") is None:
        return None
    out = [stat(n(m["ads_active"]), "ads running now", "Target: 3+", m["ads_active"] < 3)]
    if m.get("ads_new_14d") is not None:
        out.append(stat(n(m["ads_new_14d"]), "new ads in 14 days", "Target: 2+", m["ads_new_14d"] < 2))
    if m.get("ads_dest_known"):
        out.append(stat(f'{m["ads_fit"]}/{m["ads_dest_known"]}', "ads open where you sell", "Target: all",
                        m["ads_fit"] < m["ads_dest_known"]))
    return {"key": "ads", "title": "Meta ads", "sub": "Ad Library", "stats": out}


def headline(f, panels):
    cat = ((f.get("maps") or {}).get("category") or "").lower() + " " + " ".join(f.get("sell_dest") or [])
    if re.search(r"gofood|grabfood|shopeefood|doordash|ubereats|grubhub|fast food|cafe|coffee|bakery", cat):
        a = "Customers look before they order."  # delivery-led F&B
    elif re.search(r"restaurant|sushi|bar\b|grill|bistro|diner|steak|hot ?pot", cat):
        a = "Guests look before they book."
    elif re.search(r"salon|spa|clinic|studio|barber|beauty|nail", cat):
        a = "Clients look before they book."
    else:
        a = "Customers look before they buy."
    short = re.split(r"[\s’']", f["brand"].strip())[0]
    short = f["brand"] if len(short) < 3 else short
    keys = {p["key"]: p for p in panels}
    quiet = any(s["miss"] and "since the last" in s["label"] for p in panels for s in p["stats"][:3])
    lead = (f.get("maps") or {}).get("leader")
    low_react = any(s["miss"] and ("like or comment" in s["label"] or "views per video" in s["label"])
                    for p in panels for s in shown(p))
    if quiet:
        b = f"{short} looks quiet."
    elif low_react:
        b = f"{short} posts, but few people react."
    elif "maps" in keys and lead and keys["maps"]["stats"] and "nearby" in keys["maps"]["stats"][0]["label"]:
        b = f"{short} looks small next to {lead['name'].split(' -')[0]}."
    else:
        b = f"{short} is easy to miss."
    return [a, b]


def build_story(f, sc):
    cands = [p for p in (ig_stats(f, sc), maps_stats(f, sc), yelp_stats(f, sc), tt_stats(f, sc), ads_stats(f, sc))
             if p and p["stats"]]
    # misses first inside a panel; pick the 3 panels with the most misses, show them in PREF order
    for p in cands:
        p["stats"].sort(key=lambda s: (not s["miss"], "todo" in s))
        p["misses"] = sum(s["miss"] for s in p["stats"])
    chosen = sorted(cands, key=lambda p: (-min(p["misses"], 3), PREF.index(p["key"])))[:3]
    chosen.sort(key=lambda p: PREF.index(p["key"]))
    return {"brand": f["brand"], "date": f["date"], "score": sc["total"], "headline": headline(f, chosen),
            "panels": chosen, "spare_panels": [p["key"] for p in cands if p not in chosen],
            "footer": "yobolabs.ai"}


def shown(panel):
    """The 3 stats to show: skip unfilled todos."""
    return [s for s in panel["stats"] if not s.get("todo")][:3]


# ---------------------------------------------------------------- images
def fetch(url, path):
    if path.exists():
        return path
    if not url:
        return None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            data = r.read()
        from PIL import Image
        Image.open(io.BytesIO(data)).convert("RGB").save(path, quality=88)
        return path
    except Exception:
        return None


def local_images(f, out):
    img = out / "img"
    img.mkdir(exist_ok=True)
    got = {"ig": [], "tt": [], "maps": None, "yelp": None}
    for i, p in enumerate((f.get("ig") or {}).get("posts", [])[:9]):
        x = fetch(p.get("thumb"), img / f"ig_{i}.jpg")
        got["ig"].append({"src": x.as_uri() if x else "", "video": p.get("type") == "video"})
    for i, v in enumerate((f.get("tiktok") or {}).get("videos", [])[:9]):
        x = fetch(v.get("thumb"), img / f"tt_{i}.jpg")
        got["tt"].append({"src": x.as_uri() if x else "", "views": v.get("views")})
    for k in ("maps", "yelp"):
        x = fetch((f.get(k) or {}).get("image"), img / f"{k}.jpg")
        got[k] = x.as_uri() if x else ""
    return got


def stars(v, color="#F5B400", size=7):
    v = v or 0
    return "".join(f'<span style="color:{color if i < round(v) else "#ddd"};font-size:{size}px">★</span>' for i in range(5))


def revs(rr, color="#F5B400", k=4):
    return "".join(f'<div class="row">{stars(r.get("stars"), color, 6)} <span class="mut">{e(r.get("date") or "")}</span><br>'
                   f'{e((r.get("text") or "")[:110])}…</div>' for r in (rr or [])[:k])


def tail(key, f):
    mp, y = f.get("maps") or {}, f.get("yelp") or {}
    if key == "maps":
        return (f'<div class="row">📍 {e(mp.get("address") or "")}</div>'
                f'<div class="row">🕒 {e((mp.get("hours") or ["Hours not listed"])[0])}</div>'
                f'<div class="row">🌐 {e(mp.get("website") or "No website")}</div>'
                f'<div class="row mut">REVIEWS</div>{revs(mp.get("recent_reviews"), k=3)}')
    if key == "yelp":
        return f'<div class="row mut">RECOMMENDED REVIEWS</div>{revs(y.get("recent_reviews"), "#E00707", 3)}'
    return ""


def screen(key, f, imgs):
    """Phone screen rebuilt from scraped data (fallback when there is no real screenshot)."""
    ig, tt, mp, y = f.get("ig") or {}, f.get("tiktok") or {}, f.get("maps") or {}, f.get("yelp") or {}
    if key == "instagram":
        bio = "<br>".join(e(x) for x in (ig.get("bio") or "").splitlines()[:5])
        av = imgs["ig"][0]["src"] if imgs["ig"] else ""
        grid = "".join(f'<div class="g" style="background-image:url(\'{t["src"]}\')">{"<i>▶</i>" if t["video"] else ""}</div>'
                       for t in imgs["ig"][:9])
        return f"""<div class="sb"><b>9:41</b><span>5G</span></div>
<div class="ih"><b>{e(ig.get('handle') or '')}</b><span>···</span></div>
<div class="ip"><div class="av" style="background-image:url('{av}')"></div>
<div class="ic"><b>{n(ig.get('posts_total'))}</b>posts</div><div class="ic"><b>{n(ig.get('followers'))}</b>followers</div></div>
<div class="bio"><b>{e(f['brand'])}</b><br>{bio}</div>
<div class="btns"><span class="blue">Follow</span><span>Message</span></div>
<div class="tabs"><span>▦ Posts</span><span>Reels</span><span>Tagged</span></div><div class="grid">{grid}</div>"""
    if key == "tiktok":
        grid = "".join(f'<div class="g tall" style="background-image:url(\'{t["src"]}\')"><em>▷ {n(t["views"]) if t["views"] is not None else ""}</em></div>'
                       for t in imgs["tt"][:9])
        return f"""<div class="sb"><b>9:41</b><span>5G</span></div>
<div class="tth"><div class="av big" style="background-image:url('{imgs['tt'][0]['src'] if imgs['tt'] else ''}')"></div>
<b>@{e(tt.get('handle') or '')}</b><div class="ttc"><span><b>{n(tt.get('followers'))}</b> Followers</span></div>
<span class="red">Follow</span></div><div class="grid">{grid}</div>"""
    if key == "maps":
        return f"""<div class="sb"><b>9:41</b><span>5G</span></div>
<div class="mh"><b>{e(mp.get('name') or '')}</b><br><span>{mp.get('stars') or ''} {stars(mp.get('stars'))} <u>{n(mp.get('reviews'))} reviews</u> · {e(mp.get('price') or '')}</span><br>
<span class="mut">{e(mp.get('category') or '')}</span></div>
<div class="mb"><span class="blue">◆ Directions</span><span>Start</span><span>Call</span><span>Save</span></div>
<div class="hero" style="background-image:url('{imgs['maps']}')"></div>
<div class="row">📍 {e(mp.get('address') or '')}</div>
<div class="row">🕒 {e((mp.get('hours') or ['Hours not listed'])[0])}</div>
<div class="row">🌐 {e(mp.get('website') or 'No website')}</div>
<div class="row">📞 {e(mp.get('phone') or '')}</div>
<div class="row mut">REVIEWS</div>{revs(mp.get('recent_reviews'))}"""
    if key == "yelp":
        box = "".join(f'<i style="background:{"#E00707" if i < round(y.get("stars") or 0) else "#ddd"}">★</i>' for i in range(5))
        return f"""<div class="sb"><b>9:41</b><span>5G</span></div>
<div class="yh"><span class="ypill">Open app</span></div>
<div class="mh"><b>{e(y.get('name') or '')}</b><br><span class="ys">{box}</span> {y.get('stars') or ''} ({n(y.get('reviews'))} reviews)<br>
<span class="mut">{e(y.get('price') or '')} · {e(', '.join((y.get('categories') or [])[1:4]))}</span></div>
<div class="mb"><span>Add review</span><span>Call</span><span>Directions</span></div>
<div class="ybtn">Order Takeout or Delivery</div>
<div class="hero" style="background-image:url('{imgs['yelp']}')"></div>
<div class="row mut">RECOMMENDED REVIEWS</div>{revs(y.get('recent_reviews'), "#E00707")}"""
    if key == "ads":
        items = (f.get("ads") or {}).get("items", [])[:5]
        rows = "".join(f'<div class="row"><b>Active</b> · since {e(a.get("start") or "")}<br>{e((a.get("title") or "")[:60])}</div>'
                       for a in items)
        return f"""<div class="sb"><b>9:41</b><span>5G</span></div><div class="mh"><b>Ad Library</b><br>
<span class="mut">{e(f['brand'])}</span></div>{rows}"""
    return ""


PHONE_CSS = """
.phone{width:198px;height:416px;border-radius:34px;background:#111;padding:7px;box-sizing:border-box;flex:none;
 box-shadow:0 14px 30px rgba(40,30,20,.14)}
.scr{width:100%;height:100%;border-radius:28px;overflow:hidden;background:#fff;position:relative;font:6.2px/1.35 -apple-system,'Segoe UI',Arial;color:#111}
.scr.shot{background-size:100% auto;background-repeat:no-repeat;background-position:top center;background-color:#fff}
.notch{position:absolute;top:6px;left:50%;transform:translateX(-50%);width:56px;height:15px;border-radius:9px;background:#111;z-index:3}
.sb{display:flex;justify-content:space-between;padding:9px 16px 4px;font-size:6px}
.ih{display:flex;justify-content:space-between;padding:6px 10px 3px;font-size:7.5px}
.ip{display:flex;align-items:center;gap:12px;padding:3px 10px}
.av{width:38px;height:38px;border-radius:50%;background:#ddd center/cover;flex:none}.av.big{width:46px;height:46px;margin:6px auto 4px}
.ic{text-align:center;font-size:5.6px}.ic b{display:block;font-size:7.5px}
.bio{padding:4px 10px;font-size:5.6px;line-height:1.4}
.btns{display:flex;gap:4px;padding:3px 10px}.btns span{flex:1;text-align:center;background:#eee;border-radius:4px;padding:3px 0;font-weight:600}
.btns .blue,.mb .blue{background:#0a66ff;color:#fff}
.tabs{display:flex;justify-content:space-around;border-bottom:1px solid #ddd;padding:5px 0 3px;font-size:5.5px;color:#666;margin-top:5px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:1px}
.g{aspect-ratio:1;background:#eee center/cover;position:relative}.g.tall{aspect-ratio:3/4}
.g i{position:absolute;right:3px;top:2px;color:#fff;font-style:normal;font-size:6px}
.g em{position:absolute;left:3px;bottom:2px;color:#fff;font-style:normal;font-size:6px;text-shadow:0 0 3px #000}
.tth{text-align:center;font-size:7px;padding-bottom:6px}.ttc{margin:3px 0 5px;font-size:6px}
.red{background:#fe2c55;color:#fff;border-radius:3px;padding:3px 22px;font-weight:600;display:inline-block}
.mh{padding:8px 10px 4px;font-size:6px}.mh b{font-size:8.5px}.mut{color:#777}
.mb{display:flex;gap:3px;padding:4px 10px}.mb span{border:1px solid #ccc;border-radius:9px;padding:2px 5px;font-size:5.5px}
.hero{height:118px;margin:5px 0;background:#e9e9e9 center/cover}
.row{padding:4px 10px;border-top:1px solid #eee;font-size:5.6px}
.yh{background:#fff;text-align:center;padding:2px}.ypill{background:#E00707;color:#fff;border-radius:9px;padding:2px 9px;font-size:5.5px}
.ys i{display:inline-block;width:8px;height:8px;color:#fff;font-style:normal;font-size:6px;text-align:center;line-height:8px;margin-right:1px}
.ybtn{margin:4px 10px;background:#E00707;color:#fff;text-align:center;border-radius:4px;padding:4px;font-weight:600}
"""


def phone(key, f, imgs, out):
    shot = out / "shots" / f"{key}.png"
    if shot.exists():  # real screenshot on top, the listing's own rows below it (desktop side panels are short)
        return (f'<div class="phone"><div class="scr"><img src="{shot.as_uri()}" style="width:100%;display:block">'
                f'{tail(key, f)}</div></div>')
    return f'<div class="phone"><div class="scr"><div class="notch"></div>{screen(key, f, imgs)}</div></div>'


FONT = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">'
PAGE_CSS = """
*{box-sizing:border-box}body{margin:0;width:1600px;height:900px;background:#F3F1EC;font-family:Inter,'Segoe UI',Arial;color:%s;
 display:flex;flex-direction:column;justify-content:center;padding:0 56px;position:relative}
h1{font-size:52px;font-weight:800;letter-spacing:-2.2px;margin:0 0 54px 50px;line-height:1.05}h1 em{font-style:normal;color:%s}
.cards{display:flex;gap:18px}
.card{flex:1;background:#FBFAF7;border:5px solid #ECE8E1;border-radius:30px;padding:22px 18px;display:flex;gap:18px;align-items:flex-start;min-width:0}
.st{padding-top:4px}
.st{min-width:0}.st h2{font-size:27px;font-weight:700;margin:0;letter-spacing:-.6px}.st .sub{font-size:17px;color:#4a453f;margin:2px 0 14px;font-weight:500}
.s{margin-bottom:14px}.s .big{font-size:44px;font-weight:800;letter-spacing:-1px;line-height:1}
.s .lbl{font-size:18px;line-height:1.2;margin-top:3px;font-weight:500}.s .note{font-size:14px;color:%s;line-height:1.25}
.pill{display:inline-block;margin-top:5px;font-size:14px;padding:2px 9px;border-radius:10px;font-weight:500}
.badge{position:absolute;top:34px;right:56px;font-size:14px;color:%s;font-weight:600;background:#FBFAF7;border:2px solid #ECE8E1;border-radius:20px;padding:6px 14px}
.badge b{color:%s;font-size:16px}.foot{position:absolute;bottom:26px;right:56px;font-size:14px;color:#9a948c;font-weight:600}
""" % (INK, RED, GREY, GREY, INK)


def stat_html(s):
    c, bg = (RED, "#FBE3DE") if s["miss"] else (GREEN, "#E2F1E7")
    pill = f'<div class="pill" style="color:{c};background:{bg}">{e(s["target"])}</div>' if s.get("target") else ""
    note = f'<div class="note">{e(s["note"])}</div>' if s.get("note") else ""
    return (f'<div class="s"><div class="big" style="color:{c}">{e(s["big"])}</div>'
            f'<div class="lbl">{e(s["label"])}</div>{note}{pill}</div>')


def shoot(html_path, png, w, h, scale=2):
    chrome = find_chrome()
    if not chrome:
        print("  (no Chrome found: open", html_path.name, "and screenshot it)")
        return None
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--force-device-scale-factor={scale}",
                    "--allow-file-access-from-files", "--virtual-time-budget=4000", f"--window-size={w},{h}",
                    f"--screenshot={png}", html_path.resolve().as_uri()], check=True, capture_output=True, timeout=120)
    return png


def render_onepager(story, f, out, imgs):
    cards = ""
    for p in story["panels"]:
        stats = "".join(stat_html(s) for s in shown(p))
        cards += (f'<div class="card">{phone(p["key"], f, imgs, out)}<div class="st"><h2>{e(p["title"])}</h2>'
                  f'<div class="sub">{e(p.get("sub") or "")}</div>{stats}</div></div>')
    h = story["headline"]
    badge = (f'<div class="badge">Marketing Health <b>{story["score"]}</b>/100</div>'
             if story.get("score") is not None and story.get("show_score", True) else "")
    doc = (f'<!doctype html><html><head><meta charset="utf-8">{FONT}<style>{PAGE_CSS}{PHONE_CSS}</style></head><body>'
           f'{badge}<h1>{e(h[0])} <em>{e(h[1])}</em></h1><div class="cards">{cards}</div>'
           f'<div class="foot">{e(story.get("footer") or "")}</div></body></html>')
    hp = out / "onepager.html"
    hp.write_text(doc, encoding="utf-8")
    return shoot(hp, out / "onepager.png", 1600, 900)


def render_phones(story, f, out, imgs):
    paths = {}
    for p in story["panels"]:
        doc = (f'<!doctype html><html><head><meta charset="utf-8"><style>body{{margin:0;background:transparent}}'
               f'{PHONE_CSS}.phone{{box-shadow:none}}</style></head><body>{phone(p["key"], f, imgs, out)}</body></html>')
        hp = out / f"phone_{p['key']}.html"
        hp.write_text(doc, encoding="utf-8")
        png = shoot(hp, out / f"phone_{p['key']}.png", 198, 416, 3)
        if png:
            from PIL import Image  # round the corners: Chrome paints the page white
            im = Image.open(png).convert("RGBA")
            from PIL import ImageDraw
            mask = Image.new("L", im.size, 0)
            ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], radius=34 * 3, fill=255)
            im.putalpha(mask)
            im.save(png)
            hp.unlink()
            paths[p["key"]] = png
    return paths


# ---------------------------------------------------------------- text
def brief_text(story, f, sc, prev):
    L = [" ".join(story["headline"]), ""]
    for p in story["panels"]:
        L.append(f'{p["title"]} · {p.get("sub") or ""}')
        for s in shown(p):
            t = f'• {s["big"]} {s["label"]}'.rstrip()
            if s.get("note"):
                t += f' ({s["note"]})'
            if s.get("target"):
                t += f' · {s["target"].replace("Target: ", "target ")}'
            L.append(t + (" ✓" if not s["miss"] and s.get("target") else ""))
        L.append("")
    L.append(text_report(f, sc, prev))
    return "\n".join(L)


# ---------------------------------------------------------------- deck
def build_deck(story, f, sc, out, phones):
    from pptx import Presentation
    from pptx.util import Inches, Pt, Emu
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR

    def rgb(h):
        return RGBColor.from_string(h.lstrip("#"))

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]

    def bg(sl):
        sl.background.fill.solid()
        sl.background.fill.fore_color.rgb = rgb("#F3F1EC")

    def text(sl, x, y, w, h, runs, size, bold=False, color=INK, anchor=MSO_ANCHOR.TOP):
        tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap, tf.vertical_anchor = True, anchor
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        para = tf.paragraphs[0]
        for r in (runs if isinstance(runs, list) else [(runs, color)]):
            run = para.add_run()
            run.text, run.font.size, run.font.bold, run.font.name = r[0], Pt(size), bold, "Inter"
            run.font.color.rgb = rgb(r[1])
        return tb

    def box(sl, x, y, w, h, fill, line=None, radius=.12):
        s = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        s.adjustments[0] = radius
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
        if line:
            s.line.color.rgb, s.line.width = rgb(line), Pt(3)
        else:
            s.line.fill.background()
        s.shadow.inherit = False
        return s

    # 1 story slide (the benchmark)
    sl = prs.slides.add_slide(blank)
    bg(sl)
    h = story["headline"]
    text(sl, .85, .75, 11.5, .8, [(h[0] + " ", INK), (h[1], RED)], 34, True)
    if story.get("score") is not None and story.get("show_score", True):
        text(sl, 10.6, .3, 2.4, .3, [("Marketing Health ", GREY), (f'{story["score"]}/100', INK)], 11, True)
    cw, gap, x0, y0, ch = 3.98, .13, .5, 1.75, 4.45
    for i, p in enumerate(story["panels"]):
        x = x0 + i * (cw + gap)
        box(sl, x, y0, cw, ch, "#FBFAF7", "#ECE8E1", .1)
        if p["key"] in phones:
            sl.shapes.add_picture(str(phones[p["key"]]), Inches(x + .2), Inches(y0 + .4), height=Inches(3.5))
        tx = x + 2.0
        text(sl, tx, y0 + .3, 1.9, .35, p["title"], 17, True)
        text(sl, tx, y0 + .65, 1.9, .3, p.get("sub") or "", 10.5, False, "#4a453f")
        yy = y0 + .98
        for s in shown(p):
            c = RED if s["miss"] else GREEN
            text(sl, tx, yy, 2.0, .42, s["big"], 24, True, c)
            yy += .42
            tb = text(sl, tx, yy, 1.95, .4, s["label"], 10.5)
            lines = max(1, -(-len(s["label"]) // 24))
            yy += .19 * lines
            if s.get("note"):
                text(sl, tx, yy, 1.95, .3, s["note"], 8.5, False, GREY)
                yy += .17 * max(1, -(-len(s["note"]) // 30))
            if s.get("target"):
                pw = .25 + .062 * len(s["target"])
                pb = box(sl, tx, yy + .03, pw, .22, "#FBE3DE" if s["miss"] else "#E2F1E7", None, .5)
                ptf = pb.text_frame
                ptf.margin_top = ptf.margin_bottom = ptf.margin_left = ptf.margin_right = 0
                ptf.word_wrap = False
                r = ptf.paragraphs[0].add_run()
                r.text, r.font.size, r.font.name, r.font.color.rgb = s["target"], Pt(8.5), "Inter", rgb(c)
                yy += .28
            yy += .1

    m = sc["metrics"]
    # 2 top post
    top = m.get("top")
    if top:
        sl = prs.slides.add_slide(blank)
        bg(sl)
        text(sl, .85, .75, 11, .7, "Your top post", 32, True)
        tp = out / "top_post.jpg"
        if tp.exists():
            sl.shapes.add_picture(str(tp), Inches(.85), Inches(1.75), height=Inches(5))
        text(sl, 5.2, 1.9, 7.3, .8, f'{top["metric"]} on {top["where"]}', 30, True, RED)
        text(sl, 5.2, 2.75, 7.3, .4, (top.get("date") or ""), 14, False, GREY)
        text(sl, 5.2, 3.3, 7.3, 2.8, f.get("top_post_note") or re.sub(r"\s+", " ", top.get("caption") or "")[:220], 18)
    # 3 what it means
    if f.get("insight"):
        sl = prs.slides.add_slide(blank)
        bg(sl)
        box(sl, .85, 1.0, 11.6, 5.5, "#0C0E0A", None, .06)
        text(sl, 1.4, 1.5, 10.5, .5, "What it means", 16, True, "#6FED45")
        text(sl, 1.4, 2.2, 10.5, 4, f["insight"], 30, True, "#F5F1E8")
    # 4 next 3 posts
    nxt = [p for p in f.get("next_posts") or [] if p.get("img") and Path(p["img"]).exists()][:3]
    if nxt:
        sl = prs.slides.add_slide(blank)
        bg(sl)
        text(sl, .85, .75, 11.6, .7, "Your next 3 posts, made by Yobo from your photos", 30, True)
        for i, p in enumerate(nxt):
            x = .85 + i * 3.95
            pic = sl.shapes.add_picture(str(p["img"]), Inches(x), Inches(1.8), width=Inches(3.7))
            if pic.height > Inches(4.3):  # keep tall images on the slide
                ratio = Inches(4.3) / pic.height
                pic.height, pic.width = Inches(4.3), int(pic.width * ratio)
            text(sl, x, 6.25, 3.7, .9, p.get("caption") or "", 11, False, GREY)
    # 5 score + CTA
    sl = prs.slides.add_slide(blank)
    bg(sl)
    text(sl, .85, .75, 7, .7, [("Marketing Health Score ", INK), (f'{sc["total"]}/100', RED)], 28, True)
    from audit import value, TARGET, OK, NO
    y = 1.75
    for k in LABELS:
        v = sc["scores"].get(k)
        if v is None:
            continue
        ok = v == 3 and k != "holiday"
        text(sl, .85, y, 3.2, .4, LABELS[k], 15, True)
        text(sl, 4.1, y, 3.2, .4, value(k, m), 15, False, GREEN if v == 3 else RED)
        text(sl, 7.3, y, 3, .4, (TARGET.get(k) or "") + (" " + (OK if ok else "")).rstrip(), 13, False, GREY)
        y += .55
    cta = box(sl, .85, 6.0, 7.5, .75, "#6FED45", None, .5)
    tf = cta.text_frame
    r = tf.paragraphs[0].add_run()
    r.text, r.font.size, r.font.bold, r.font.name, r.font.color.rgb = (f.get("cta") or DEFAULT_CTA), Pt(18), True, "Inter", rgb("#0C0E0A")
    path = out / "deck.pptx"
    prs.save(path)
    return path


def upload_slides(pptx, title, folder, share_domain=None):
    import uuid
    gc = shutil.which("gcloud.cmd") or shutil.which("gcloud")
    tok = subprocess.run([gc, "auth", "print-access-token"], capture_output=True, text=True, check=True).stdout.strip()
    meta = {"name": title, "mimeType": "application/vnd.google-apps.presentation", "parents": [folder]}
    b = uuid.uuid4().hex
    body = (f"--{b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{json.dumps(meta)}\r\n--{b}\r\n"
            "Content-Type: application/vnd.openxmlformats-officedocument.presentationml.presentation\r\n\r\n").encode() \
        + pptx.read_bytes() + f"\r\n--{b}--".encode()
    req = urllib.request.Request("https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&supportsAllDrives=true"
                                 "&fields=id,webViewLink", data=body, method="POST",
                                 headers={"Authorization": f"Bearer {tok}", "Content-Type": f"multipart/related; boundary={b}"})
    res = json.loads(urllib.request.urlopen(req, timeout=180).read())
    if share_domain:
        perm = json.dumps({"type": "domain", "role": "writer", "domain": share_domain}).encode()
        urllib.request.urlopen(urllib.request.Request(
            f"https://www.googleapis.com/drive/v3/files/{res['id']}/permissions?supportsAllDrives=true&sendNotificationEmail=false",
            data=perm, method="POST", headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}), timeout=60)
    return res.get("webViewLink") or f"https://docs.google.com/presentation/d/{res['id']}/edit"


# ---------------------------------------------------------------- main
def run(out, fresh=False, deck=True, slides=None, share=None):
    out = Path(out).resolve()
    f = json.loads((out / "facts.json").read_text(encoding="utf-8"))
    sc = json.loads((out / "score.json").read_text(encoding="utf-8"))
    if not any((f.get(k) or {}).get("handle") or (f.get(k) or {}).get("name") for k in ("ig", "tiktok", "maps", "yelp")):
        print(f'{f["brand"]}: no data collected (check the handles / maps query), skipped')
        return None
    sp = out / "story.json"
    if fresh or not sp.exists():
        story = build_story(f, sc)
        sp.write_text(json.dumps(story, indent=2, ensure_ascii=False), encoding="utf-8")
    else:
        story = json.loads(sp.read_text(encoding="utf-8"))
        story["score"] = sc["total"]
    todo = [f'{p["key"]}: {s["todo"]}' for p in story["panels"] for s in p["stats"] if s.get("todo")]
    imgs = local_images(f, out)
    one = render_onepager(story, f, out, imgs)
    prev = previous(out, f["slug"], f["date"])
    (out / "brief.txt").write_text(brief_text(story, f, sc, prev), encoding="utf-8")
    print(f'{f["brand"]}: {" ".join(story["headline"])}  [{", ".join(p["key"] for p in story["panels"])}]')
    print(f"  -> {one}\n  -> {out / 'brief.txt'}")
    if deck:
        phones = render_phones(story, f, out, imgs)
        dp = build_deck(story, f, sc, out, phones)
        print(f"  -> {dp}")
        if slides:
            print("  -> Slides:", upload_slides(dp, f'{f["brand"]} · marketing audit {f["date"]}', slides, share))
    if todo:
        print("  TODO (fill in story.json, then rerun):\n   - " + "\n   - ".join(todo))
    return story


def main(a):
    sys.stdout.reconfigure(encoding="utf-8")
    dirs = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in ("--slides", "--share-domain"))]
    if not dirs:
        print(__doc__)
        return
    slides = a[a.index("--slides") + 1] if "--slides" in a else None
    share = a[a.index("--share-domain") + 1] if "--share-domain" in a else None
    for x in dirs:
        try:
            run(x, "--fresh" in a, "--no-deck" not in a, slides, share)
        except Exception as ex:
            print(f"{x}: FAILED {type(ex).__name__}: {ex}")


if __name__ == "__main__":
    main(sys.argv[1:])
