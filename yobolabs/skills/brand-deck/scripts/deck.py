"""Brand deck builder: any business, same design as the approved Indian Tapas deck.

    python deck.py <run_dir>            local preview build -> <run_dir>/out/index.html (images copied to out/assets)
    python deck.py <run_dir> --check    validate the inputs only

Inputs in <run_dir>: brand.json, audit.json, plan.json (schema: .claude/skills/brand-deck/SKILL.md).
publish.py calls build(run, urls) with uploaded URLs for the live deck.
"""
import base64, datetime as dt, html, io, json, pathlib, re, shutil, sys

HERE = pathlib.Path(__file__).parent
SHELL = HERE / "shell"
VOTE_URL = "https://docs.google.com/forms/d/e/1FAIpQLSfNmVSEgUKyFHNPUQqPugvugnTyiJl9BenP0KJIROid8ng-_A/formResponse"
VOTE_FIELDS = {"post": "entry.1786002654", "vote": "entry.1101578321", "viewer": "entry.1992393613", "deck": "entry.1767066412"}
LAUNCH = {"embed": "https://www.youtube-nocookie.com/embed/TDow2pY0Qsg?rel=0&modestbranding=1", "title": "Meet Yobo.",
          "sub": "Big-company marketing power. As simple as a text."}
NEUTRALS = {
    "warm": {"bg": "#121110", "card": "#1d1a16", "ink": "#f6eddc", "mut": "#b5ab98", "line": "#322d26", "dk": "#0c0b0a", "dk2": "#171512"},
    "cool": {"bg": "#0f1113", "card": "#191c20", "ink": "#eef1f4", "mut": "#a3abb5", "line": "#2a2f36", "dk": "#0a0b0d", "dk2": "#14171a"},
}
# Layout fixes kept here so they survive a rebuild of shell/ from the source deck.
# Before/after slide: two phones must fit their half of the slide on laptop widths (they covered the fixes table at 1024).
FIXES_CSS = """
@media(min-width:901px){.n-ba .ba{gap:clamp(12px,2vw,28px)}.n-ba .ba .imx-phone{--imx-w:min(340px,33vh,19.5vw)}}
"""
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
e = lambda x: html.escape(str(x))


class Deck:
    def __init__(self, run, urls=None):
        self.run = pathlib.Path(run)
        self.B = self._load("brand.json")
        self.A = self._load("audit.json")
        self.P = self._load("plan.json")
        self.urls = urls          # {local relative path: public url}; None = local preview
        self.local = {}           # files to copy into out/assets for the preview
        self.warn = []

    def _load(self, name):
        p = self.run / name
        if not p.exists():
            sys.exit(f"missing {p}")
        return json.loads(p.read_text(encoding="utf-8"))

    # ------------------------------------------------------------ assets
    def u(self, key):
        """Asset key (or path / URL) -> URL usable in the page."""
        v = self.B.get("assets", {}).get(key, key)
        if not v:
            return ""
        if re.match(r"https?://", v):
            return v
        f = self.run / v
        if not f.exists():
            self.warn.append(f"asset file missing: {key} -> {v}")
            return ""
        if self.urls is not None:
            if v not in self.urls:
                sys.exit(f"not uploaded yet: {v}")
            return self.urls[v]
        self.local[f.name] = f
        return "assets/" + f.name

    def files(self):
        """Every local file the deck needs (for publish.py to upload)."""
        out = []
        am = self.B.get("assets", {})
        for v in list(am.values()) + [self.B.get("logo", ""), self.B.get("avatar", "")] + list(self.B.get("feed_today", [])):
            v = am.get(v, v)
            if v and not re.match(r"https?://", v) and v not in out:
                out.append(v)
        return out

    def is_video(self, key):
        return self.B.get("assets", {}).get(key, key).lower().endswith(".mp4")

    def media(self, key):
        u = self.u(key)
        if self.is_video(key):
            poster = self.B.get("posters", {}).get(key)
            if poster:
                return f'<img src="{self.u(poster)}" alt="" loading="lazy">'
            return f'<video src="{u}#t=0.5" muted playsinline preload="metadata"></video>'
        return f'<img src="{u}" alt="" loading="lazy">'

    def full(self, key):
        """data-full (+ poster for video) attributes."""
        a = f' data-full="{self.u(key)}"'
        poster = self.B.get("posters", {}).get(key)
        if self.is_video(key) and poster:
            a += f' data-poster="{self.u(poster)}"'
        return a

    def shot(self, rel):
        """Screenshot as a small inline JPEG data URI."""
        f = self.run / rel
        if not f.exists():
            self.warn.append(f"audit screenshot missing: {rel}")
            return None
        from PIL import Image
        im = Image.open(f).convert("RGB")
        w = 420
        im = im.resize((w, int(im.height * w / im.width)))
        im = im.crop((0, 0, w, min(im.height, int(w * 2.17))))
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=78, optimize=True)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

    # ------------------------------------------------------------ theme
    def root(self):
        t = dict(NEUTRALS[self.B.get("theme", {}).get("neutral", "warm")])
        t.update({"accent": "#f29f05", "display": "Anton", "body": "Archivo", "upper": True, "display_weight": 400, "logo_invert": False})
        t.update(self.B.get("theme", {}))
        r, g, b = (int(t["accent"].lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
        oa = t.get("on_accent") or ("#14110c" if (0.299 * r + 0.587 * g + 0.114 * b) > 150 else "#ffffff")
        cols = (self.A.get("market") or {}).get("cols") or ["", "", "Google", "Yelp", ""]
        self.theme = t
        return (f':root{{--cr:{t["bg"]};--card:{t["card"]};--ink:{t["ink"]};--mut:{t["mut"]};--line:{t["line"]};--g:{t["accent"]};--gd:{t["accent"]};'
                f'--mu:{t["accent"]};--dk:{t["dk"]};--dk2:{t["dk2"]};--out:{t["dk"]};--oa:{oa};'
                f'--lf:{"invert(1) brightness(1.05)" if t["logo_invert"] else "none"};--tt:{"uppercase" if t["upper"] else "none"};--dw:{t["display_weight"]};'
                f'--mc3:"{cols[2]} ";--mc4:"{cols[3]} ";'
                f'--serif:"{t["display"]}","{t["body"]}",Impact,sans-serif;--font:"{t["body"]}",-apple-system,"Segoe UI",Roboto,Arial,sans-serif}}')

    def fonts(self):
        t = self.theme
        fam = [f'{t["display"].replace(" ", "+")}:wght@{t["display_weight"]}' if t["display"] != "Anton" else "Anton",
               f'{t["body"].replace(" ", "+")}:wght@400;500;600;700;800', "Lora:wght@500;600;700", "Plus+Jakarta+Sans:wght@400;500;600;700;800"]
        return '<link href="https://fonts.googleapis.com/css2?' + "&".join("family=" + f for f in dict.fromkeys(fam)) + '&display=swap" rel="stylesheet">'

    # ------------------------------------------------------------ slides
    def h2(self, pair):
        a, b = (pair + [""])[:2] if isinstance(pair, list) else (pair, "")
        return f'<h2>{e(a)}{" " if b else ""}{f"""<span class="g">{e(b)}</span>""" if b else ""}</h2>'

    def cover(self):
        B, P = self.B, self.P
        fan = "".join(f'<div class="fc f{i}"><button class="ft"{self.full(k)}>{self.media(k)}</button></div>' for i, k in enumerate(B["cover_fan"][:4]))
        logo = f'<img class="clogo" src="{self.u(B["logo"])}" alt="{e(B["name"])}">' if B.get("logo") else ""
        return f'''<section class="s cr" data-id="welcome"><div class="in cover">
  <div>{logo}<p class="eyebrow">Prepared for {e(B["name"])} by Yobo</p>
    <h1>Welcome to Yobo.<br><span class="g">{e(P["cover_sub"])}</span></h1>
    <p class="lead">{e(P["cover_lead"])}</p></div>
  <div class="fan">{fan}</div>
</div></section>'''

    PHONE_HW = ('<span class="imx-shadow"></span><span class="imx-btn imx-btn--action"></span><span class="imx-btn imx-btn--volup"></span>'
                '<span class="imx-btn imx-btn--voldn"></span><span class="imx-btn imx-btn--power"></span><span class="imx-body"></span><span class="imx-bezel"></span>')

    def audit(self):
        A = self.A
        marks, cards = [], []
        for p in A["panels"][:3]:
            rows = ""
            for r in p["rows"]:
                st = {"ok": "ok", "bad": "bad"}.get(r.get("state"), "unk")
                if r.get("target"):
                    marks.append(st)
                t = f'<span class="n-t">Target: {e(r["target"])}</span>' if r.get("target") else ""
                s = f'<div class="n-s">{e(r["note"])}</div>' if r.get("note") else ""
                rows += (f'<div class="n-row {st}"><div class="n-v {st}{" word" if r.get("word") else ""}">{e(r["value"])} {t}</div>'
                         f'<div class="n-l">{e(r["label"])}</div>{s}</div>')
            if p.get("phone_img"):
                ph = f'<img class="n-phimg" src="{self.shot_png(p["phone_img"])}" alt="{e(p["title"])} of {e(self.B["name"])}">'
            else:
                d = self.shot(p["shot"]) if p.get("shot") else None
                inner = f'<img class="n-shot" src="{d}" alt="{e(p["title"])} page of {e(self.B["name"])}">' if d else '<div class="n-shot n-miss"></div>'
                ph = f'<div class="imx-phone n-ph">{self.PHONE_HW}<div class="imx-screen">{inner}</div><span class="imx-island"></span></div>'
            cards.append(f'<div class="n-card"><h3>{e(p["title"])}</h3><p class="meta">{e(p["meta"])}</p><div class="n-cb">{ph}<div class="n-st">{rows}</div></div></div>')
        met = marks.count("ok")
        dots = "".join(f'<i class="{"ok" if m == "ok" else ("u" if m == "unk" else "")}"></i>' for m in marks)
        return f'''<section class="s cr" data-id="audit"><div class="in">
  <div class="n-head">{self.h2(A["headline"])}
  <div class="n-score"><span class="n-dots">{dots}</span><b>{met} of {len(marks)}</b> targets met</div></div>
  <div class="n-cards">{"".join(cards)}</div>
  <p class="n-src" style="margin-top:14px">{e(A["source"])}</p>
</div></section>'''

    def shot_png(self, rel):
        f = self.run / rel
        if not f.exists():
            self.warn.append(f"phone image missing: {rel}")
            return ""
        from PIL import Image
        im = Image.open(f).convert("RGBA")
        if im.width > 360:
            im = im.resize((360, round(im.height * 360 / im.width)), Image.LANCZOS)
        buf = io.BytesIO(); im.save(buf, "WEBP", quality=84)
        return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()

    def diag(self):
        D = self.A.get("diagnostic")
        if not D:
            return None
        mx = max(b["value"] for b in D["bars"]) or 1
        bars = "".join(
            f'<div class="n-bar2{" me" if b["name"] == self.B["name"] else ""}"><span class="nm">{e(b["name"])}</span>'
            f'<span class="st">{e(b.get("stat", ""))}</span>'
            f'<span class="tr"><span class="fl" style="width:calc({max(b["value"] / mx, 0.02):.3f} * (100% - 120px))"></span>'
            f'<span class="num">{b["value"]:,} {e(D.get("unit", ""))}</span></span></div>' for b in D["bars"])
        cards = "".join(f'<div class="n-d{" hero" if i == 1 else ""}"><i class="ph-bold {c[0]} n-ic"></i><b class="n-big">{e(c[1])}</b><p>{e(c[2])}</p></div>'
                        for i, c in enumerate(D["cards"][:4]))
        cols = "".join(f"<span>{e(c)}</span>" for c in D["cols"][:3])
        return f'''<section class="s cr" data-id="diagnostic"><div class="in">
  <p class="kick">Diagnostic</p>{self.h2(D["headline"])}
  <div class="n-diag" style="margin-top:24px">
    <div><div class="n-bh">{cols}</div>
      <div class="n-bars2">{bars}</div><p class="n-src">{e(D["source"])}</p></div>
    <div class="n-dg n-dg2">{cards}</div>
  </div>
</div></section>'''

    def market(self):
        M = self.A.get("market")
        if not M:
            return None
        rows = "".join(
            f'<tr class="{"me" if r[0] == self.B["name"] else ""}"><td>{e(r[0])}</td><td>{e(r[1])}</td><td class="r">{e(r[2])}</td><td class="r">{e(r[3])}</td><td class="w">{e(r[4])}</td></tr>'
            for r in M["rows"])
        ins = "".join(f'<div><i class="ph-bold {ic} n-ic"></i><b>{e(a)}</b><span>{e(b)}</span></div>' for ic, a, b in M["insights"][:3])
        th = "".join(f"<th>{e(c)}</th>" for c in M["cols"][:5])
        return f'''<section class="s cr" data-id="market"><div class="in">
  {self.h2(M["headline"])}
  <table class="n-mk" style="margin-top:24px"><tr>{th}</tr>{rows}</table>
  <div class="n-ins">{ins}</div>
  <p class="n-src" style="margin-top:14px">{e(M["source"])}</p>
</div></section>'''

    def plan(self):
        P = self.P
        by_day = {p["day"]: p for p in P["posts"]}
        d0 = dt.date.fromisoformat(P["start"])
        if d0.weekday() != 0:
            self.warn.append(f'plan.start {P["start"]} is not a Monday')
        heads = "".join(f'<span class="dh">{d}</span>' for d in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
        cells = []
        for i in range(P.get("days", 21)):
            d = d0 + dt.timedelta(days=i)
            lab = f"{d.day}" if d.month == d0.month else f"{MONTHS[d.month - 1][:3]} {d.day}"
            key = d.isoformat()
            moment = P.get("moments", {}).get(key)
            mt = f'<span class="mt">{e(moment)}</span>' if moment else ""
            if key in by_day:
                k = by_day[key]["asset"]
                vt = '<span class="vt">REEL</span>' if self.is_video(k) else ""
                cells.append(f'<button class="n-day has{" mo" if moment else ""}"{self.full(k)}>{self.media(k)}<span class="dn">{lab}</span>{vt}{mt}</button>')
            elif d.month != d0.month:
                cells.append(f'<span class="n-day off"><span class="dn">{lab}</span></span>')
            else:
                cells.append(f'<span class="n-day{" mo" if moment else ""}"><span class="dn">{lab}</span>{mt}</span>')
        strip = "".join(f'<div class="n-sp"><i class="ph-bold {ic} n-ic"></i><b>{e(x)}</b><span>{e(y)}</span></div>' for ic, x, y in P["strip"][:3])
        return f'''<section class="s dk" data-id="plan"><div class="in">
  <p class="kick">The plan</p><h2>{e(P["month"])}: <span class="g">{e(P["headline"])}</span></h2>
  <div class="n-strip">{strip}</div>
  <div class="n-cal n-calw">{heads}{"".join(cells)}</div><p class="n-legend">{e(P.get("legend", "Tap any day to open the post."))}</p>
</div></section>'''

    def weekly(self):
        P = self.P
        by_day = {p["day"]: p for p in P["posts"]}
        d0 = dt.date.fromisoformat(P["start"])
        week = [d0 + dt.timedelta(days=i) for i in range(7)]
        nxt = sum(1 for p in P["posts"] if week[6] < dt.date.fromisoformat(p["day"]) <= week[6] + dt.timedelta(days=7))
        cards, n_img, n_reel = [], 0, 0
        for i, d in enumerate(week):
            dn, key = d.strftime("%a"), d.isoformat()
            head = f'<span class="w-dn">{dn} <b>{d.day}</b></span>'
            if i == 0:
                cards.append(f'<div class="w-d w-rev">{head}<div class="w-tile"><i class="ph-bold ph-chart-bar"></i><b>Weekly review</b><span>Last week&#39;s numbers and this week&#39;s posts, in one message</span></div><span class="w-lb"><i class="ph-bold ph-check-circle"></i>You approve</span></div>')
            elif key in by_day:
                p = by_day[key]
                reel = self.is_video(p["asset"])
                n_reel += reel; n_img += not reel
                play = '<span class="w-rl"><i class="ph-fill ph-play"></i></span>' if reel else ""
                lab = p.get("short") or ("Reel" if reel else " ".join(p["title"].split()[:3]).rstrip(".,?!:"))
                cards.append(f'<div class="w-d">{head}<button class="w-th"{self.full(p["asset"])}>{self.media(p["asset"])}{play}</button><span class="w-lb"><i class="ph-bold {"ph-film-strip" if reel else "ph-image"}"></i>{e(lab)}</span></div>')
            elif i == 6:
                cards.append(f'<div class="w-d w-sun">{head}<div class="w-tile"><i class="ph-bold ph-pencil-simple-line"></i><b>Next week drafted</b><span>{nxt} posts ready for Monday</span></div><span class="w-lb"><i class="ph-bold ph-moon"></i>Day off</span></div>')
            else:
                cards.append(f'<div class="w-d w-sun">{head}<div class="w-tile"><i class="ph-bold ph-coffee"></i><b>No post today</b><span>The feed rests</span></div><span class="w-lb"><i class="ph-bold ph-moon"></i>Day off</span></div>')
        W = P.get("weekly", {})
        tiles = W.get("tiles") or ([["ph-images", str(n_img + n_reel), "posts this week", "target 3+"],
                                    ["ph-film-strip", str(n_reel), "Reel this week" if n_reel == 1 else "Reels this week", "target 1 a week"]]
                                   + ([W["now"]] if W.get("now") else []) + [["ph-calendar-check", str(nxt), "posts ready next week", "tap to approve"]])
        tl = "".join(f'<div class="w-k"><i class="ph-bold {ic}"></i><b>{e(a)}</b><span>{e(b)}</span><small>{e(c)}</small></div>' for ic, a, b, c in tiles[:4])
        note = W.get("note") or f'Example week: {MONTHS[week[0].month - 1][:3]} {week[0].day} to {week[6].day if week[6].month == week[0].month else MONTHS[week[6].month - 1][:3] + " " + str(week[6].day)}. Numbers update from your Instagram each Monday.'
        return f'''<section class="s cr" data-id="weekly"><div class="in">
  <p class="kick">Your week with Yobo</p><h2>One week, start to finish. <span class="g">Monday starts with a review.</span></h2>
  <div class="w-week">{"".join(cards)}</div>
  <div class="w-rv"><p class="w-rh"><i class="ph-bold ph-chat-circle-text"></i>What the Monday review shows</p><div class="w-ks">{tl}</div></div>
  <p class="n-src">{e(note)}</p>
</div></section>'''

    def calendar(self):
        P = self.P
        if not P.get("next"):
            return None
        mons = ""
        for m in P["next"][:2]:
            pills = ""
            for it in m["items"]:
                if it.get("asset"):
                    u = self.u(it["asset"])
                    pills += f'<span class="x-pill has"><img class="pth" src="{u}" alt="" data-full="{u}"><span class="pl">{e(it["label"])}</span><b>{e(it["by"])}</b></span>'
                else:
                    pills += f'<span class="x-pill"><span class="pl">{e(it["label"])}</span><b>{e(it["by"])}</b></span>'
            mons += f'<div class="x-mon"><h3>{e(m["month"])}</h3>{pills}</div>'
        head = P.get("next_headline") or [" and ".join(m["month"] for m in P["next"][:2]) + ",", "ready if we keep going."]
        pill = f'<p class="n-ext">{P["extend_pill"]}</p>' if P.get("extend_pill") else ""
        return f'''<section class="s dk x-center" data-id="calendar"><div class="in">
  {self.h2(head)}
  <div class="xgrid">{mons}</div>
  {pill}
</div></section>'''

    def feed(self):
        B, P = self.B, self.P
        t = (SHELL / "feed.tpl.html").read_text(encoding="utf-8")
        today = '<div class="ig-gr">' + "".join(f'<i><img src="{self.u(k)}" alt="" decoding="async"></i>' for k in B["feed_today"][:9]) + "</div>"
        make = '<div class="ig-gr">' + "".join(f'<i{self.full(k)}><img src="{self.u(self.B.get("posters", {}).get(k, k))}" alt="" decoding="async"></i>' for k in B["feed_makeover"][:9]) + "</div>"
        hl = '<div class="ig-hl">' + "".join(f'<span><img src="{self.u(k)}" alt="">{e(lab)}</span>' for k, lab in B.get("highlights", [])[:4]) + "</div>" if B.get("highlights") else ""
        bio = e(B.get("bio", "")).replace("\n", "<br>") + "<span>... more</span>"
        for k, v in {"avatar": self.u(B["avatar"]), "handle": e(B["ig"]), "name": e(B["name"]), "posts": e(B.get("posts", "")), "followers": e(B.get("followers", "")),
                     "following": e(B.get("following", "")), "cat": e(B.get("category_label", "")), "bio": bio, "link": e(B.get("website", "")),
                     "grid_today": today, "grid_make": make, "highlights": hl}.items():
            t = t.replace("{{" + k + "}}", str(v))
        hy = "".join(f'<div class="n-h"><i class="ph-bold {h[0]} n-ic"></i><span class="p">{e(h[1])}</span><i class="ph-bold ph-arrow-right n-ar"></i><span class="f">{e(h[2])}</span>'
                     f'<span class="k"><i class="ph-bold ph-chart-line-up"></i>{e(h[3])}</span></div>' for h in P["fixes"][:3])
        return f'''<section class="s cr" data-id="beforeafter"><div class="in">
  <h2>Your feed today, <span class="g">and after the makeover.</span></h2>
  <div class="n-ba" style="margin-top:22px">
    <div>{t}</div>
    <div><p class="n-hh"><span>Problem</span><span>Fix</span><span>How we track it</span></p><div class="n-hy">{hy}</div></div>
  </div>
</div></section>'''

    def launch(self):
        L = self.P.get("launch") or LAUNCH
        return f'''<section class="s dk" data-id="launch"><div class="in n-launch">
  <div><h2>{e(L["title"])}<br><span class="g">{e(L["sub"])}</span></h2></div>
  <div class="n-vid"><iframe src="{L["embed"]}" title="Meet Yobo" loading="lazy" allow="accelerometer; autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div>
</div></section>'''

    # ------------------------------------------------------------ lightbox + votes
    def captions(self):
        cap = {}

        def add(key, date, text):
            u = self.u(key)
            if u and text:
                cap[u] = [date, text]
        for k, v in self.B.get("captions", {}).items():
            add(k, v[0], v[1])
        for m in self.P.get("next", []):
            for it in m["items"]:
                if it.get("asset") and it.get("caption"):
                    add(it["asset"], it.get("date", ""), it["caption"])
        for p in self.P["posts"]:
            d = dt.date.fromisoformat(p["day"])
            ttl = p["title"].strip()
            add(p["asset"], f"{MONTHS[d.month - 1]} {d.day}", ttl + ("" if ttl[-1:] in ".?!" else ".") + " " + p.get("caption", "").strip())
        return cap

    def lightbox(self):
        B = self.B
        return ('<div class="lb" id="lb"><button class="x" aria-label="Close">&#x2715;</button>'
                f'<div class="igc" id="igc"><div class="igh"><img class="av" id="igav" alt=""><span class="nm">{e(B["ig"])}<small id="igloc">{e(B.get("location", ""))}</small></span><i class="ph-bold ph-dots-three mr"></i></div>'
                '<div class="igm" id="igm"></div>'
                '<div class="iga"><i class="ph ph-heart hrt" id="ighrt" title="Like"></i><i class="ph ph-chat-circle"></i><i class="ph ph-paper-plane-tilt"></i><i class="ph ph-bookmark-simple bk"></i></div>'
                '<p class="igt" id="igt"></p><p class="igd" id="igd"></p></div>'
                '<img alt="" class="lbi"><video playsinline controls preload="none"></video>'
                '<div class="vbar" id="vbar"><span>Would you post this?</span><button class="up" data-v="1"><i class="ph-bold ph-thumbs-up"></i>Like</button><button class="dn" data-v="-1"><i class="ph-bold ph-thumbs-down"></i>Dislike</button><span class="vtot" id="vtot"></span></div>'
                '<div class="lctl"><button class="lp" aria-label="Previous image">&larr;</button><span class="lc"></span><button class="ln" aria-label="Next image">&rarr;</button></div></div>')

    def votejs(self):
        B = self.B
        cfg = json.dumps({"cap": self.captions(), "reel": B.get("reel_notes", {}), "skip": B.get("reel_skip", {}), "tags": B.get("tags", ""),
                          "url": VOTE_URL, "f": VOTE_FIELDS, "av": self.u(B["avatar"]), "handle": B["ig"], "slug": B["slug"]}, ensure_ascii=False).replace("</", "<\\/")
        return r"""<script>(function(){var C=""" + cfg + r""";
var lb=document.getElementById('lb'),card=document.getElementById('igc'),slot=document.getElementById('igm'),im=lb.querySelector('img.lbi'),v=lb.querySelector('video'),
hrt=document.getElementById('ighrt'),vb=document.getElementById('vbar'),vt=document.getElementById('vtot'),cur='';
document.getElementById('igav').src=C.av;
var K=C.slug+'_votes_v1',V={};try{V=JSON.parse(localStorage.getItem(K)||'{}')}catch(x){}
function save(){try{localStorage.setItem(K,JSON.stringify(V))}catch(x){}}
function tot(){var u=0,d=0;for(var k in V){V[k].v>0?u++:d++}vt.textContent=(u||d)?('You liked '+u+', disliked '+d):''}
function rkey(u){for(var k in C.reel)if(u.indexOf(k)>-1)return k;return null}
function esc(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;')}
function paint(){var s=V[cur]?V[cur].v:0;vb.querySelectorAll('button').forEach(function(b){b.classList.toggle('on',+b.dataset.v===s)});hrt.classList.toggle('on',s>0);hrt.className=hrt.className.replace(/ph-fill|\bph\b(?=\s)/,'');hrt.classList.add(s>0?'ph-fill':'ph');tot()}
function vote(n){var old=V[cur]?V[cur].v:0;if(old===n){delete V[cur]}else{V[cur]={v:n,t:Date.now()}}save();paint();
 if(C.url){try{var c=C.cap[cur],r=rkey(cur),lab=c?c[1].split('. ')[0]:(r?('Reel '+r):cur.split('/').pop());
  var p=new URLSearchParams();p.append(C.f.post,/^https?:/.test(cur)?cur:new URL(cur,location.href).href);p.append(C.f.vote,V[cur]?(n>0?'Like':'Dislike'):'Removed '+(old>0?'like':'dislike'));p.append(C.f.viewer,vid());p.append(C.f.deck,C.slug+', '+(innerWidth<=760?'phone':'desktop'));
  fetch(C.url,{method:'POST',mode:'no-cors',body:p,keepalive:true}).catch(function(){})}catch(x){}}}
function vid(){var i='',k=C.slug+'_viewer';try{i=localStorage.getItem(k)||'';if(!i){i='viewer-'+Math.random().toString(36).slice(2,7);localStorage.setItem(k,i)}}catch(x){}return i||'unknown'}
vb.querySelectorAll('button').forEach(function(b){b.onclick=function(ev){ev.stopPropagation();vote(+b.dataset.v)}});
vb.onclick=function(ev){ev.stopPropagation()};
hrt.onclick=function(ev){ev.stopPropagation();vote(1);hrt.classList.remove('pop');void hrt.offsetWidth;hrt.classList.add('pop')};
card.onclick=function(ev){ev.stopPropagation()};
var lastTap=0;slot.addEventListener('click',function(ev){var n=Date.now();if(n-lastTap<320){if(!(V[cur]&&V[cur].v>0))vote(1);hrt.classList.remove('pop');void hrt.offsetWidth;hrt.classList.add('pop')}lastTap=n});
window.igUpd=function(u){cur=u;var c=C.cap[u]||null,r=rkey(u),own=c||r;
 lb.classList.toggle('ig',!!own);
 if(own){slot.appendChild(im);slot.appendChild(v);
  document.getElementById('igt').innerHTML=c?('<b>'+esc(C.handle)+'</b>'+esc(c[1])+' <span class="tg">'+esc(C.tags)+'</span>'):('<b>Reel style</b>'+esc(C.reel[r]));
  document.getElementById('igd').textContent=c?(c[0]||'Ready to post'):'Reference reel';
 }else{lb.insertBefore(im,vb);lb.insertBefore(v,vb)}
 v.dataset.skip=(r&&C.skip[r])||'';
 paint()};
v.addEventListener('timeupdate',function(){var s=+v.dataset.skip||0;if(s&&v.currentTime<s-0.1)v.currentTime=s});
tot()})();</script>"""

    # ------------------------------------------------------------ assemble
    def check(self):
        B, P, A = self.B, self.P, self.A
        need = {"brand.json": (B, ["name", "slug", "ig", "avatar", "assets", "cover_fan", "feed_today", "feed_makeover"]),
                "plan.json": (P, ["cover_sub", "cover_lead", "month", "headline", "start", "strip", "posts", "fixes"]),
                "audit.json": (A, ["headline", "source", "panels"])}
        bad = [f"{f}: missing '{k}'" for f, (d, ks) in need.items() for k in ks if not d.get(k)]
        if bad:
            sys.exit("\n".join(bad))
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", B["slug"]):
            sys.exit("brand.slug must be lowercase letters, digits and hyphens")
        if len(A["panels"]) != 3:
            self.warn.append(f'audit has {len(A["panels"])} panels, the slide is built for 3')
        if len(B["feed_makeover"]) < 9:
            self.warn.append(f'feed_makeover has {len(B["feed_makeover"])} of 9 tiles')
        if len(B["feed_today"]) < 9:
            print(f'NOTE feed_today has {len(B["feed_today"])} of 9 tiles (fine when the account has few posts)')
        for p in A["panels"]:
            if not p.get("shot") and not p.get("phone_img"):
                self.warn.append(f'audit panel "{p["title"]}" has no shot or phone_img')
        vids = sum(1 for p in P["posts"] if self.is_video(p["asset"]))
        print(f'plan: {len(P["posts"]) - vids} images + {vids} videos')

    def html(self):
        self.check()
        root = self.root()
        slides = [s for s in (self.cover(), self.audit(), self.diag(), self.market(), self.plan(), self.weekly(), self.calendar(), self.feed(),
                              (SHELL / "posts.html").read_text(encoding="utf-8"), (SHELL / "reels.html").read_text(encoding="utf-8"), self.launch()) if s]
        css = (SHELL / "deck.css").read_text(encoding="utf-8").replace("/*ROOT*/", root) + FIXES_CSS
        css += "\n.n-phimg{width:clamp(120px,9.6vw,150px);height:auto;display:block}\n"
        head = (SHELL / "head.html").read_text(encoding="utf-8")
        av = self.u(self.B["avatar"])
        for k, v in {"title": f'{e(self.B["name"])} x Yobo: audit and {e(self.P["month"])} plan', "favicon": f'<link rel="icon" href="{av}">',
                     "fonts": self.fonts(), "css": css}.items():
            head = head.replace("{{" + k + "}}", v)
        tail = (SHELL / "tail.html").read_text(encoding="utf-8")
        for k, v in {"lightbox": self.lightbox(), "n": str(len(slides)), "votejs": self.votejs()}.items():
            tail = tail.replace("{{" + k + "}}", v)
        h = head + "\n".join(slides) + tail
        vis = re.sub(r"<script.*?</script>|<style.*?</style>", "", h, flags=re.S)
        dash = [c for c in ("—", "–") if c in vis or c in json.dumps(self.captions(), ensure_ascii=False)]
        left = re.findall(r"\{\{\w+\}\}", h)
        if dash or left:
            sys.exit(f"build stopped: dashes {dash}, unfilled {left}. Use commas or full stops, never long dashes.")
        return h, len(slides)


import i18n  # noqa: E402
i18n.install(sys.modules[__name__])   # brand.json "lang": "id" -> Indonesian deck


def build(run, urls=None):
    d = Deck(run, urls)
    h, n = d.html()
    out = pathlib.Path(run) / "out"
    out.mkdir(exist_ok=True)
    if urls is None:
        (out / "assets").mkdir(exist_ok=True)
        for name, f in d.local.items():
            if not (out / "assets" / name).exists() or (out / "assets" / name).stat().st_mtime < f.stat().st_mtime:
                shutil.copy2(f, out / "assets" / name)
        (out / "index.html").write_text(h, encoding="utf-8")
    for w in d.warn:
        print("WARN", w)
    print(f"built {n} slides, {len(h):,} bytes, dash check: clean, warnings: {len(d.warn)}")
    return h, d


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if "--check" in sys.argv:
        d = Deck(sys.argv[1]); d.check(); print("\n".join("WARN " + w for w in d.warn) or "inputs ok")
    else:
        build(sys.argv[1])
