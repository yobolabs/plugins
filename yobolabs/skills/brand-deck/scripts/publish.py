"""Upload the run's images and videos, create the Slides App deck (first time) and publish it.

Job mode (seams.proxy_on(), an outreach job): the deck is published as a Slides LANDING PAGE through yobo's outreach page
route (prepare -> content -> publish), never as a Slides app. Uploads still go through the slides proxy. The page url is
saved in deck.json and printed after "published and verified:".

    python publish.py <run_dir> --dry      upload nothing, publish nothing: list what would happen
    python publish.py <run_dir>            upload, create or update, publish, verify

Reads API_KEY (uploads) and APPS_API_KEY (apps) from the environment or a .env file (see README.md); never prints them.
Safety: updates only the prototype id saved in <run_dir>/deck.json. If the slug already exists and this run did not
create it, it stops instead of overwriting someone else's deck.
Garda approved auto-publish for decks made by /brand-deck (14 Dec 2026).
"""
import hashlib, html as htmllib, json, mimetypes, pathlib, re, shutil, sys, time, urllib.error, urllib.request, uuid

import deck
import seams

SLIDES = seams.slides_public()                 # public host: page checks only
SLIDES_API = seams.slides_api()                # API calls (the job proxy in job mode)
LIVE = seams.live_base() + "/proto/"
UA = seams.UA


from config import env  # noqa: E402


def deck_site():
    """The Slides site id a new deck is created on (the "deck" site, deck.pages.yobolabs.ai).
    In an outreach job the yobo proxy sets siteId itself (config row outreach.deck_site_id), so none is sent.
    Outside a job it comes from BRAND_DECK_SITE_ID (env or .env); an id is never written in this public repo."""
    if seams.proxy_on():
        return None
    return env("BRAND_DECK_SITE_ID")


def apps_key():
    """SLIDES_ADMIN_KEY can place a new page on a site; APPS_API_KEY cannot (its pages land on the default site)."""
    try:
        return env("SLIDES_ADMIN_KEY")
    except SystemExit:
        return env("APPS_API_KEY")


def api(method, path, body=None, timeout=280):
    req = urllib.request.Request(SLIDES_API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + seams.token(apps_key), "Content-Type": "application/json", "Accept": "application/json", "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            d = json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as ex:
        return ex.code, {"error": ex.read()[:300].decode("utf-8", "replace")}
    return 200, d.get("data", d)


def upload(path):
    path = pathlib.Path(path)  # callers pass a str or a Path
    if path.suffix.lower() not in (".png", ".jpg", ".jpeg", ".svg", ".webp", ".gif"):
        sys.exit(f"{path.name}: the Slides upload takes images only. Host the video elsewhere (see SKILL.md step 6) and put its https link in brand.json assets.")
    data = path.read_bytes()
    ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    bnd = uuid.uuid4().hex
    safe = re.sub(r"[^A-Za-z0-9._-]", "-", path.name)
    body = (f'--{bnd}\r\nContent-Disposition: form-data; name="file"; filename="{safe}"\r\nContent-Type: {ctype}\r\n\r\n').encode() + data + f"\r\n--{bnd}--\r\n".encode()
    req = urllib.request.Request(SLIDES_API + "/api/upload", data=body, method="POST",
                                 headers={"Authorization": "Bearer " + seams.token(lambda: env("API_KEY")), "Content-Type": "multipart/form-data; boundary=" + bnd, "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=280) as r:
        out = json.loads(r.read())
    url = out.get("url") or (out.get("data") or {}).get("url")
    if not url:
        sys.exit(f"upload failed for {path.name}: {str(out)[:200]}")
    return url


def public_url(slug):
    """Where the page really opens for a visitor: the deck site if it is there, else wherever Slides forwards to. None if nowhere."""
    for u in (LIVE + slug, SLIDES + "/proto/" + slug):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                if r.status == 200 and b"<title>" in r.read(4000):
                    return r.geturl()
        except Exception:
            pass
    return None


# ---- job mode: the deck as a Slides landing page (yobo page route) ----

JS_TYPES = ("", "text/javascript", "application/javascript", "module")


def page_content(doc, cid=None):
    """Pure: a full deck html document -> the Puck content of a landing page holding it in one CustomCode block.
    html = stylesheet <link> tags + the <body> inner html without scripts or styles; css = every <style> text;
    js = the inline scripts, in order (the body's classes are put back on <body> first). An external <script src> stops."""
    t = re.search(r"<title[^>]*>(.*?)</title>", doc, re.S | re.I)
    title = htmllib.unescape(t.group(1).strip()) if t else ""
    css = "\n".join(s.strip("\n") for s in re.findall(r"<style[^>]*>(.*?)</style>", doc, re.S | re.I))
    links = [l for l in re.findall(r"<link\b[^>]*>", doc, re.I) if re.search(r"""\brel\s*=\s*["']?stylesheet\b""", l, re.I)]
    js = []
    for attrs, code in re.findall(r"<script\b([^>]*)>(.*?)</script>", doc, re.S | re.I):
        if re.search(r"\bsrc\s*=", attrs, re.I):
            raise ValueError("the deck has an external <script src>; a landing page carries inline scripts only")
        ty = re.search(r"""\btype\s*=\s*["']?([^"'\s>]+)""", attrs, re.I)
        if (ty.group(1).lower() if ty else "") in JS_TYPES and code.strip():
            js.append(code.strip("\n"))
    b = re.search(r"<body\b([^>]*)>(.*?)(?:</body>|$)", doc, re.S | re.I)
    body = b.group(2) if b else re.sub(r"(?is)<!doctype[^>]*>|<head\b.*?</head>|</?html\b[^>]*>", "", doc)
    body = re.sub(r"(?is)<script\b.*?</script>|<style\b.*?</style>", "", body).strip()
    cls = re.search(r"""\bclass\s*=\s*["']([^"']*)["']""", b.group(1)) if b else None
    if cls and cls.group(1).split():
        js.insert(0, "document.body.classList.add(" + ",".join(json.dumps(c) for c in cls.group(1).split()) + ");")
    return {"root": {"props": {"title": title}},
            "content": [{"type": "CustomCode", "props": {
                "id": cid or "CustomCode-" + str(uuid.uuid4()), "html": "\n".join(links + [body]), "css": css, "js": "\n;\n".join(js),
                "backgroundColor": "transparent", "minHeight": "auto", "maxWidth": "full", "borderRadius": "0", "overflow": "visible"}}],
            "zones": {}}


def page_api(action, extra=None, timeout=280):
    """POST {action, ...} to yobo's outreach page route with the job credential. -> (status, body)."""
    req = urllib.request.Request(seams.page_url(), method="POST", data=json.dumps(dict({"action": action}, **(extra or {}))).encode(),
                                 headers={"Authorization": "Bearer " + seams.job_cred(), "Content-Type": "application/json", "Accept": "application/json", "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            d = json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as ex:
        return ex.code, {"error": ex.read()[:300].decode("utf-8", "replace")}
    return 200, d.get("data", d)


def page_live(url):
    """The published page answers 200 for a visitor."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
            return r.status == 200
    except Exception:
        return False


def publish_job_page(run, html):
    """Job mode: prepare the job's landing page, write the deck into it, publish, check it opens. -> meta (saved in deck.json)."""
    code, r = page_api("prepare")
    if code == 200 and r.get("prototypeId") and not r.get("micrositeId"):
        sys.exit("page prepare answered a Slides app (yobo config outreach.template_prototype_id is set); the deck needs the landing page kind")
    if code != 200 or not r.get("micrositeId"):
        sys.exit(f"page prepare failed ({code}): {str(r)[:300]}")
    content = page_content(html)
    code, w = page_api("content", {"content": content})
    if code != 200 or not w.get("ok"):
        sys.exit(f"page content failed ({code}): {str(w)[:300]}")
    code, p = page_api("publish")
    url = p.get("url") if code == 200 else None
    if not url:
        sys.exit(f"page publish failed ({code}): {str(p)[:300]}")
    meta_p = run / "deck.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
    meta.update({"kind": "page", "siteId": r.get("siteId"), "micrositeId": r["micrositeId"], "subdomain": r.get("subdomain"),
                 "url": url, "published": time.strftime("%Y-%m-%d %H:%M"), "verified": page_live(url)})
    meta_p.write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return meta


def copy_to_csm(run, B):
    rj = run / "run.json"
    if rj.exists():
        csm = pathlib.Path(json.loads(rj.read_text(encoding="utf-8")).get("csm", ""))
        if csm.is_dir():
            (csm / "deck").mkdir(exist_ok=True)
            shutil.copy2(run / "out" / "published.html", csm / "deck" / f"{B['slug']}-deck_{time.strftime('%Y-%m-%d')}.html")
            (csm / "_data" / "brand-deck").mkdir(parents=True, exist_ok=True)   # own subfolder: never touch other _data files
            for n in ("brand.json", "audit.json", "plan.json", "ledger.json", "deck.json", "run.json"):
                if (run / n).exists():
                    shutil.copy2(run / n, csm / "_data" / "brand-deck" / n)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    run = pathlib.Path(sys.argv[1])
    dry = "--dry" in sys.argv
    d = deck.Deck(run)
    d.check()
    B = d.B
    want = seams.job_slug()
    if want and not re.fullmatch(re.escape(want) + r"(-[0-9]+)?", B["slug"]):
        sys.exit(f"job mode: brand.slug {B['slug']!r} is not the merchant's slug from the job inputs. Set brand.slug to {want!r}.")

    # 1. uploads (cached by file content, so reruns only send what changed)
    cache_p = run / "uploads.json"
    cache = json.loads(cache_p.read_text(encoding="utf-8")) if cache_p.exists() else {}
    urls, todo = {}, []
    for rel in d.files():
        f = run / rel
        if not f.exists():
            sys.exit(f"file missing: {rel}")
        h = hashlib.md5(f.read_bytes()).hexdigest()
        if cache.get(rel, {}).get("md5") == h:
            urls[rel] = cache[rel]["url"]
        else:
            todo.append((rel, f, h))
    print(f"files: {len(urls)} already uploaded, {len(todo)} to upload")
    if dry:
        for rel, f, _ in todo:
            print(f"  would upload {rel} ({f.stat().st_size / 1024:.0f} KB)")
        if seams.proxy_on():
            print("would publish as a landing page through", seams.page_url())
        else:
            print(f"would publish to {LIVE}{B['slug']}", "(update)" if (run / "deck.json").exists() else "(new deck)")
        deck.build(run)
        return
    for rel, f, h in todo:
        urls[rel] = upload(f)
        cache[rel] = {"md5": h, "url": urls[rel]}
        cache_p.write_text(json.dumps(cache, indent=1), encoding="utf-8")
        print("  uploaded", rel)

    # 2. build with public URLs
    html, d2 = deck.build(run, urls)
    if d2.warn:
        sys.exit("not publishing with warnings; fix them or remove the missing parts first")
    (run / "out" / "published.html").write_text(html, encoding="utf-8")

    if seams.proxy_on():   # job mode: a landing page through yobo's page route, never a Slides app
        meta = publish_job_page(run, html)
        copy_to_csm(run, B)
        print("published and verified:" if meta["verified"] else "PUBLISH NOT VERIFIED:", meta["url"])
        sys.exit(0 if meta["verified"] else 1)

    # 3. create or update
    meta_p = run / "deck.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
    if not meta.get("id"):
        code, r = api("POST", "/api/v1/prototypes", dict({"name": B["name"], "slug": B["slug"], "language": "html", "html": html,
                                                     "description": f"{B['name']} x Yobo: audit and {d.P['month']} plan"},
                                                    **({"siteId": site} if (site := deck_site()) else {})))
        if code == 409:
            sys.exit(f"A deck with the name or slug '{B['slug']}' already exists and was not made by this run. "
                     f"Not overwriting it. Set a different brand.slug (for example {B['slug']}-2) or ask Garda.")
        if code not in (200, 201) or not r.get("id"):
            sys.exit(f"create failed ({code}): {str(r)[:300]}")
        meta = {"id": r["id"], "slug": r.get("slug", B["slug"]), "created": time.strftime("%Y-%m-%d %H:%M")}
        meta_p.write_text(json.dumps(meta, indent=1), encoding="utf-8")
        print("created prototype", meta["id"])
    else:
        try:
            code, r = api("PATCH", f"/api/v1/prototypes/{meta['id']}", {"html": html})
            if code != 200:
                sys.exit(f"update failed ({code}): {str(r)[:300]}")
        except Exception as ex:   # the save can land even when the read times out; the check below decides
            print("update call ended with", type(ex).__name__, "- checking what the server has")

    # 4. confirm the save, publish, confirm again
    code, r = api("GET", f"/api/v1/prototypes/{meta['id']}")
    if code != 200 or r.get("html") != html:
        sys.exit("the server does not hold this build yet; run publish.py again")
    code, r = api("POST", f"/api/v1/prototypes/{meta['id']}/publish", {})
    if code != 200:
        sys.exit(f"publish failed ({code}): {str(r)[:300]}")
    code, r = api("GET", f"/api/v1/prototypes/{meta['id']}")
    ok = code == 200 and r.get("status") == "published" and r.get("html") == html
    slug = r.get("slug", meta["slug"])
    wanted, where = LIVE + slug, public_url(slug)
    meta.update({"url": where or wanted, "deck_site_url": wanted, "on_deck_site": where == wanted,
                 "published": r.get("publishedAt"), "verified": bool(ok and where)})
    ok = meta["verified"]
    meta_p.write_text(json.dumps(meta, indent=1), encoding="utf-8")

    # 5. copy to the CSM folder
    copy_to_csm(run, B)
    print("published and verified:" if ok else "PUBLISH NOT VERIFIED:", meta["url"])
    if ok and not meta["on_deck_site"]:
        print("NOTE: the page is live, but NOT on the deck site. New pages made through the API land on the default site.\n"
              f"      The site can only be set when a page is created (SLIDES_ADMIN_KEY + siteId). To get {wanted}, delete deck.json's id and publish again, then unpublish the old copy. Do not send the link above to a customer.")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
