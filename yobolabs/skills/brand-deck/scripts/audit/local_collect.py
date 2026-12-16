"""Collect where customers look before they buy: Google Maps listing (+ nearby leader) and Yelp (US), with Apify.

  python local_collect.py brands.csv [--date YYYY-MM-DD] [--out ROOT]          # merge into each facts.json
  python local_collect.py brands.csv --fixture DIR                              # parse saved raw files, no Apify

brands.csv extra columns (all optional):
  maps   = Google Maps search text ("Aura Sushi and Hot Pot Huntington Beach") or a Google Maps URL.
           For chains, name one outlet (the flagship). Empty = skip Maps.
  yelp   = Yelp biz URL, or "auto" to search by brand + city from Maps. Empty = auto when country is US, else skip.

Writes facts.json keys `maps` and `yelp` (merged into an existing facts.json, or a new one), and saves raw actor output
(maps_raw.json, near_raw.json, yelp_raw.json, yelp_reviews_raw.json) so a run can be re-parsed with --fixture.
Cost (Dec 2026): ~USD 0.01-0.05 per brand (1 place + 40 reviews + 10 nearby places + Yelp page + 30 reviews).
"""
import csv, datetime as dt, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from apify_collect import run_actor, token  # noqa: E402
from audit import ROOT  # noqa: E402

MAPS = "compass~crawler-google-places"
YELP = "tri_angle~yelp-scraper"
YELP_REV = "tri_angle~yelp-review-scraper"


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def parse_maps(rows, near):
    if not rows:
        return None
    p = rows[0]
    reviews = [{"stars": _num(r.get("stars")), "date": (r.get("publishedAtDate") or "")[:10],
                "text": re.sub(r"\s+", " ", r.get("text") or r.get("textTranslated") or "")[:400]}
               for r in p.get("reviews") or [] if (r.get("text") or r.get("textTranslated"))]
    me = (p.get("placeId"), (p.get("title") or "").lower())
    others = [x for x in near or [] if x.get("placeId") != me[0] and (x.get("title") or "").lower() != me[1]
              and x.get("reviewsCount")]
    # compare like with like: prefer places whose main category is one of ours (a BBQ chain is not a sushi rival)
    generic = {"Restaurant", "Cafe", "Store", None}
    mine = [c for c in (p.get("categories") or [p.get("categoryName")]) if c not in generic]
    spec = mine[-1] if mine else None  # the most specific category is the one searched nearby
    others = ([x for x in others if x.get("categoryName") == spec]
              or [x for x in others if x.get("categoryName") in mine] or others)
    lead = max(others, key=lambda x: x["reviewsCount"]) if others else None
    hours = p.get("openingHours") or []
    return {
        "name": p.get("title"), "url": p.get("url"), "category": p.get("categoryName"),
        "address": p.get("address"), "city": p.get("city"), "country": p.get("countryCode"),
        "stars": p.get("totalScore"), "reviews": p.get("reviewsCount"), "price": p.get("price"),
        "website": p.get("website") or None, "phone": p.get("phone"), "photos": p.get("imagesCount"),
        "hours_listed": bool(hours), "hours": [f'{h.get("day", "")[:3]} {h.get("hours", "")}' for h in hours][:7],
        "image": p.get("imageUrl"), "location": p.get("location"),
        "tags": [{"title": t.get("title"), "count": t.get("count")} for t in (p.get("reviewsTags") or [])][:10],
        "distribution": p.get("reviewsDistribution"),
        "owner_replies": sum(1 for r in p.get("reviews") or [] if r.get("responseFromOwnerText")),
        "reviews_fetched": len(p.get("reviews") or []),
        "recent_reviews": reviews[:40],
        "leader": ({"name": lead.get("title"), "reviews": lead.get("reviewsCount"), "stars": lead.get("totalScore"),
                    "category": lead.get("categoryName")} if lead else None),
        "nearby_checked": len(others),
    }


def parse_yelp(rows, reviews):
    if not rows:
        return None
    y = rows[0]
    return {
        "name": y.get("name"), "url": y.get("directUrl"), "stars": y.get("aggregatedRating"),
        "reviews": y.get("reviewCount"), "price": y.get("priceRange"), "claimed": y.get("claimed"),
        "website": y.get("website") or None, "image": y.get("primaryPhoto"),
        "categories": [c if isinstance(c, str) else c.get("title") for c in y.get("categories") or []],
        "recent_reviews": [{"stars": _num(r.get("rating")), "date": (r.get("date") or "")[:10],
                            "text": re.sub(r"\s+", " ", r.get("text") or "")[:400],
                            "owner_reply": r.get("ownerResponse") not in (None, "", "None")}
                           for r in reviews or []][:30],
    }


def fetch(row, tok, out):
    raw = {}
    q = (row.get("maps") or "").strip()
    if q:
        payload = {"maxCrawledPlacesPerSearch": 1, "maxReviews": 40, "reviewsSort": "newest", "language": "en",
                   "scrapeReviewsPersonalData": False}
        payload.update({"startUrls": [{"url": q}]} if q.startswith("http") else {"searchStringsArray": [q]})
        raw["maps"] = run_actor(MAPS, payload, tok)
        p = (raw["maps"] or [{}])[0]
        loc, cats = p.get("location"), p.get("categories") or [p.get("categoryName")]
        cats = [c for c in cats if c not in ("Restaurant", "Cafe", "Store", None)] or cats
        if loc and cats and cats[-1]:
            # nearby leader: same category within 3 km, 10 places (no reviews = cheap)
            raw["near"] = run_actor(MAPS, {"searchStringsArray": [cats[-1]], "maxCrawledPlacesPerSearch": 10,
                                           "language": "en", "customGeolocation": {
                                               "type": "Point", "coordinates": [loc["lng"], loc["lat"]], "radiusKm": 3}}, tok)
    y = (row.get("yelp") or "").strip()
    if not y and (row.get("country") or "").upper() == "US":
        y = "auto"
    if y:
        if y.startswith("http"):
            raw["yelp"] = run_actor(YELP, {"directUrls": [y], "maxImages": 0}, tok)
        else:
            city = ((raw.get("maps") or [{}])[0].get("city") or "") + ", " + ((raw.get("maps") or [{}])[0].get("state") or "")
            raw["yelp"] = run_actor(YELP, {"searchTerms": [row["brand"]], "locations": [city.strip(", ") or row.get("country")],
                                           "searchLimit": 1, "maxImages": 0}, tok)
        url = (raw["yelp"] or [{}])[0].get("directUrl")
        if url:
            raw["yelp_reviews"] = run_actor(YELP_REV, {"startUrls": [{"url": url}], "maxReviewsPerUrl": 30}, tok)
    for k, v in raw.items():
        (out / f"{k}_raw.json").write_text(json.dumps(v, ensure_ascii=False), encoding="utf-8")
    return raw


def load_fixture(fixture, slug):
    raw = {}
    for k in ("maps", "near", "yelp", "yelp_reviews"):
        fp = Path(fixture) / slug / f"{k}_raw.json"
        if fp.exists():
            raw[k] = json.loads(fp.read_text(encoding="utf-8"))
    return raw


def add_local(row, out, f, tok=None, fixture=None):
    """Mutates facts dict f with maps/yelp blocks. Returns f."""
    if (row.get("maps") or "").strip().lower() in ("none", "online", "-"):      # online-only brand: no place to look up
        return f
    if not (row.get("maps") or row.get("yelp") or (row.get("country") or "").upper() == "US"):
        return f
    raw = load_fixture(fixture, row["slug"]) if fixture else fetch(row, tok or token(), out)
    f["maps"] = parse_maps(raw.get("maps"), raw.get("near"))
    f["yelp"] = parse_yelp(raw.get("yelp"), raw.get("yelp_reviews"))
    # name check: a search can land on the wrong place
    for k in ("maps", "yelp"):
        b = f.get(k)
        if b and b.get("name"):
            a = re.sub(r"[^a-z0-9]", "", row["brand"].lower())[:6]
            if a and a not in re.sub(r"[^a-z0-9]", "", b["name"].lower()):
                f.setdefault("facts", []).append({"label": f"{k.title()} match", "flag": False,
                                                  "text": f'search found "{b["name"]}": check it is the right place'})
    return f


def main(a):
    sys.stdout.reconfigure(encoding="utf-8")
    if not a:
        print(__doc__)
        return
    date = a[a.index("--date") + 1] if "--date" in a else dt.date.today().isoformat()
    root = Path(a[a.index("--out") + 1]) if "--out" in a else ROOT
    fixture = a[a.index("--fixture") + 1] if "--fixture" in a else None
    tok = None if fixture else token()
    for r in csv.DictReader(open(a[0], encoding="utf-8-sig")):
        out = root / r["slug"] / date
        out.mkdir(parents=True, exist_ok=True)
        fp = out / "facts.json"
        f = json.loads(fp.read_text(encoding="utf-8")) if fp.exists() else {
            "brand": r["brand"], "slug": r["slug"], "date": date, "collected_by": "apify", "facts": []}
        try:
            add_local(r, out, f, tok, fixture)
        except Exception as e:
            print(f"{r['slug']}: local FAILED {type(e).__name__}: {e}")
            continue
        fp.write_text(json.dumps(f, indent=2, ensure_ascii=False), encoding="utf-8")
        m, y = f.get("maps") or {}, f.get("yelp") or {}
        print(f"{r['brand']}: maps {m.get('stars')}★ {m.get('reviews')} reviews (leader {(m.get('leader') or {}).get('reviews')})"
              f" | yelp {y.get('stars')}★ {y.get('reviews')}")


if __name__ == "__main__":
    main(sys.argv[1:])
