"""Collect social facts for many brands with Apify, write facts.json per brand, then score.

  python apify_collect.py brands.csv [--date YYYY-MM-DD] [--out ROOT] [--max-ads 50]
  python apify_collect.py brands.csv --fixture DIR      # parse saved actor outputs, no Apify calls (testing)

brands.csv columns: brand,slug,ig,tiktok,fb_page_id,country,sell_dest[,maps,yelp]  (maps/yelp: see local_collect.py)
  sell_dest = ';'-separated places the brand sells, e.g. gofood;grabfood;shopeefood  (used for "ad destination")

Needs APIFY_TOKEN in the environment or in GTM/.env (never printed). Actors (pay per result):
  apify/instagram-profile-scraper     usernames -> profile + latestPosts
  clockworks/tiktok-profile-scraper   profiles -> recent videos with playCount + authorMeta
  curious_coder/facebook-ads-library-scraper  Ad Library URL (view_all_page_id) -> active ads
Raw actor output is saved next to facts.json (ig_raw.json, tt_raw.json, ads_raw.json) so a run can be re-parsed.
"""
import csv, datetime as dt, json, os, re, sys, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import seams  # noqa: E402
from audit import ROOT, ads_block, run_score  # noqa: E402

ACTORS = {"ig": "apify~instagram-profile-scraper",
          "tt": "clockworks~tiktok-profile-scraper",
          "ads": "curious_coder~facebook-ads-library-scraper"}
def _env_files():
    here = Path(__file__).resolve().parent
    seen = []
    for d in [Path.cwd(), *Path.cwd().parents, here, *here.parents]:
        f = d / ".env"
        if f not in seen:
            seen.append(f)
    return seen[:12]


def token():
    """APIFY_TOKEN from the environment, else the nearest .env (cwd upwards, then the script's folder upwards)."""
    if seams.proxy_on():     # job mode: the proxy holds the Apify key, the job credential is sent instead
        return seams.job_cred()
    t = os.environ.get("APIFY_TOKEN")
    for env in ([] if t else _env_files()):
        if env.exists():
            for line in env.read_text(encoding="utf-8").splitlines():
                if line.startswith("APIFY_TOKEN="):
                    t = line.split("=", 1)[1].strip().strip('"')
            if t:
                break
    if not t:
        sys.exit("APIFY_TOKEN not set: export it or put APIFY_TOKEN=... in a .env. Use --fixture DIR to test without Apify.")
    return t


def run_actor(actor, payload, tok, timeout=300):
    url = f"{seams.apify_api()}/v2/acts/{actor}/run-sync-get-dataset-items?timeout={timeout}"
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {tok}", "User-Agent": seams.UA})
    with urllib.request.urlopen(req, timeout=timeout + 30) as r:
        return json.loads(r.read())


def iso(x):
    if x is None:
        return None
    if isinstance(x, (int, float)):
        return dt.datetime.fromtimestamp(x, dt.timezone.utc).date().isoformat()
    return str(x)[:10]


def parse_ig(rows):
    p = rows[0] if rows else {}
    posts = p.get("latestPosts") or []
    return {"handle": p.get("username"), "followers": p.get("followersCount"), "posts_total": p.get("postsCount"),
            "bio": p.get("biography") or "", "link": p.get("externalUrl") or "",
            "recent_dates": [iso(x.get("timestamp")) for x in posts if x.get("timestamp")],
            "posts": [{"date": iso(x.get("timestamp")), "url": x.get("url"), "thumb": x.get("displayUrl"),
                       "type": {"Video": "video", "Sidecar": "carousel"}.get(x.get("type"), "image"),
                       "likes": x.get("likesCount") if (x.get("likesCount") or 0) >= 0 else None,  # -1 = hidden
                       "comments": x.get("commentsCount"), "views": x.get("videoViewCount") or x.get("videoPlayCount"),
                       "caption": (x.get("caption") or "")[:400]} for x in posts if x.get("timestamp")]}


def parse_tt(rows):
    rows = [r for r in rows if r.get("createTimeISO") or r.get("createTime")]
    rows.sort(key=lambda r: r.get("createTimeISO") or iso(r.get("createTime")), reverse=True)
    a = (rows[0].get("authorMeta") if rows else None) or {}
    return {"handle": a.get("name"), "followers": a.get("fans"), "likes": a.get("heart"),
            "bio": a.get("signature") or "", "link": a.get("bioLink") or "",
            "videos": [{"id": str(r.get("id")), "date": (r.get("createTimeISO") or iso(r.get("createTime")))[:10],
                        "views": r.get("playCount"), "likes": r.get("diggCount"), "comments": r.get("commentCount"),
                        "url": r.get("webVideoUrl"), "thumb": (r.get("videoMeta") or {}).get("coverUrl"),
                        "caption": (r.get("text") or "")[:400]} for r in rows]}


# "28 outlets", "(DINE-IN) 28 OUTLETS", "27 Dine-In", "12 cabang"
OUTLETS = re.compile(r"(\d{1,4})\s*\+?\s*\(?(?:dine[- ]?in|outlets?|stores?|branches|cabang|gerai)"
                     r"|\(?dine[- ]?in\)?\s*(\d{1,4})", re.I)


def outlet_count(bio):
    m = OUTLETS.search(bio or "")
    return (m.group(1) or m.group(2)) if m else None


def auto_facts(ig, tt, sell):
    facts = []
    n_ig, n_tt = outlet_count(ig.get("bio")), outlet_count(tt.get("bio"))
    if n_ig and n_tt and n_ig != n_tt:
        facts.append({"label": "Outlet count", "text": f"Instagram says {n_ig}, TikTok says {n_tt}", "flag": True})
    for name, p in (("Instagram", ig), ("TikTok", tt)):
        if not p.get("handle"):  # platform not audited
            continue
        link = (p.get("link") or "").lower()
        if not link:
            facts.append({"label": f"{name} link", "text": "no link in bio", "flag": True})
        elif sell and not any(s in link for s in sell):
            facts.append({"label": f"{name} link", "text": f"{link[:40]}, not a place to buy", "flag": False})
    return facts


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def lib_url(country, **q):
    from urllib.parse import urlencode
    return "https://www.facebook.com/ads/library/?" + urlencode(
        {"active_status": "active", "ad_type": "all", "country": country or "ALL", "media_type": "all", **q})


def fetch_ads(row, tok, max_ads):
    """-> (rows, page_id). With fb_page_id: that page's active ads. Without: exact-phrase search on the brand name,
    keep the page whose name or FB URL matches the brand/IG handle. If the page view returns nothing (unpublished
    page, as with Se'i), fall back to the name-search rows of that page."""
    country, page_id = row.get("country"), (row.get("fb_page_id") or "").strip()
    # Always run the name search: it finds the page when we have no ID, and is the fallback when the page view is
    # empty. Facebook names often use a curly apostrophe (Se’Indonesia), so try spelling variants until one hits.
    b = row["brand"]
    variants = list(dict.fromkeys([b, b.replace("'", "’"), b.replace("’", "'"), re.sub(r"['’]", "", b)]))
    want = {norm(b), norm(row.get("ig")), norm(row.get("tiktok"))} - {""}

    def hit(r):
        s = r.get("snapshot") or {}
        if page_id:
            return str(r.get("page_id")) == page_id
        return norm(r.get("page_name")) in want or any(w and w in norm(s.get("page_profile_uri")) for w in want)

    kw_rows = []
    for v in variants:
        found = [r for r in run_actor(ACTORS["ads"], {"urls": [{"url": lib_url(country, q=f'"{v}"',
                                                                                 search_type="keyword_exact_phrase")}],
                                                      "count": max_ads}, tok) if hit(r)]
        if found:
            kw_rows = found
            break
    if not page_id and kw_rows:
        pages = [str(r.get("page_id")) for r in kw_rows]
        page_id = max(set(pages), key=pages.count)
        kw_rows = [r for r in kw_rows if str(r.get("page_id")) == page_id]
    if not page_id:
        return [], ""
    rows = run_actor(ACTORS["ads"], {"urls": [{"url": lib_url(country, view_all_page_id=page_id, search_type="page")}],
                                     "count": max_ads}, tok)
    if not rows:  # name-search totals count the whole search, not this page
        rows = [{k: v for k, v in r.items() if k != "total"} for r in kw_rows]
    return rows, page_id


def collect(row, date, root, fixture=None, max_ads=50):
    out = root / row["slug"] / date
    out.mkdir(parents=True, exist_ok=True)
    sell = [s.strip().lower() for s in (row.get("sell_dest") or "").split(";") if s.strip()]
    raw = {}
    tok = None
    if fixture:
        for k in ("ig", "tt", "ads"):
            fp = Path(fixture) / row["slug"] / f"{k}_raw.json"
            raw[k] = json.loads(fp.read_text(encoding="utf-8")) if fp.exists() else []
    else:
        tok = token()
        if row.get("ig"):
            raw["ig"] = run_actor(ACTORS["ig"], {"usernames": [row["ig"]], "resultsLimit": 24}, tok)
        if row.get("tiktok"):
            raw["tt"] = run_actor(ACTORS["tt"], {"profiles": [row["tiktok"]], "resultsPerPage": 20,
                                                 "shouldDownloadVideos": False, "shouldDownloadCovers": False}, tok)
        raw["ads"], row["fb_page_id"] = fetch_ads(row, tok, max_ads)
        for k, v in raw.items():
            (out / f"{k}_raw.json").write_text(json.dumps(v, ensure_ascii=False), encoding="utf-8")
    ig, tt = parse_ig(raw.get("ig") or []), parse_tt(raw.get("tt") or [])
    ads_rows = raw.get("ads")
    # No rows is NOT proof of no ads: an unpublished page hides its ads from the Ad Library website (Se'i, 9 Dec:
    # 0 here, 46 via the Meta Ad Library API). Leave it unscored and say so.
    ads = ads_block(ads_rows) if ads_rows else {"active": None, "items": []}
    ads.update({"page_id": row.get("fb_page_id"), "country": row.get("country")})
    facts = auto_facts(ig, tt, sell)
    if not ads_rows and row.get("fb_page_id"):
        facts.append({"label": "Meta ads", "text": "none visible on the Ad Library website; the page may be unpublished. "
                      "Check with the Meta Ad Library tool, then: audit.py ads <result.json> --into facts.json", "flag": False})
    if isinstance(ads_rows, list) and any(r.get("page_is_deleted") for r in ads_rows):
        facts.append({"label": "Facebook page", "text": "unpublished or deleted, yet its ads are still running", "flag": True})
    f = {"brand": row["brand"], "slug": row["slug"], "date": date, "collected_by": "apify",
         "sell_dest": sell, "ig": ig, "tiktok": tt, "ads": ads, "facts": facts}
    try:  # Google Maps + Yelp (where customers look before they buy); optional columns maps / yelp
        from local_collect import add_local
        add_local(row, out, f, None if fixture else tok, fixture)
    except Exception as e:
        print(f"{row.get('slug')}: maps/yelp skipped ({type(e).__name__}: {e})")
    (out / "facts.json").write_text(json.dumps(f, indent=2, ensure_ascii=False), encoding="utf-8")
    return out / "facts.json"


def main(a):
    sys.stdout.reconfigure(encoding="utf-8")
    if not a:
        print(__doc__)
        return
    date = a[a.index("--date") + 1] if "--date" in a else dt.date.today().isoformat()
    root = Path(a[a.index("--out") + 1]) if "--out" in a else ROOT
    fixture = a[a.index("--fixture") + 1] if "--fixture" in a else None
    max_ads = int(a[a.index("--max-ads") + 1]) if "--max-ads" in a else 50
    rows = list(csv.DictReader(open(a[0], encoding="utf-8-sig")))
    if not fixture and seams.proxy_on():    # job mode: the audit take must be paid for first; refused = no Apify call (exit 3)
        import spend as spend_mod
        ok, _take, fact = spend_mod.gate(Path(a[0]).resolve().parent, "audit", spend_mod.AUDIT_CREDITS, spend_mod.AUDIT_WHAT)
        if not ok:
            print(fact)
            sys.exit(3)
    done = []
    for r in rows:
        try:
            fp = collect(r, date, root, fixture, max_ads)
            done.append(run_score(fp))
        except Exception as e:  # one bad brand must not stop the batch
            print(f"{r.get('slug')}: FAILED {type(e).__name__}: {e}")
    if done:
        summary = root / f"_summary_{date}.csv"
        keys = list(done[0]["scores"])
        rows_out = {s["brand"]: [s["brand"], s["total"]] + [s["scores"][k] for k in keys] for s in done}
        if summary.exists():      # keep the day's rows from other runs (several people may audit on the same day)
            with open(summary, newline="", encoding="utf-8") as fh:
                for old in list(csv.reader(fh))[1:]:
                    if old and old[0] not in rows_out:
                        rows_out[old[0]] = old
        def _tot(r):
            try:
                return -float(r[1])
            except (TypeError, ValueError):
                return 0
        with open(summary, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["brand", "total"] + keys)
            for r in sorted(rows_out.values(), key=_tot):
                w.writerow(r)
        print("summary ->", summary)


if __name__ == "__main__":
    main(sys.argv[1:])
