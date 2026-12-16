"""Start a brand-deck run: make the run folder and the client folder.

    python init.py --name "Aura Sushi" --ig aurasushiandhotpot --market US --category "F&B" [--status Prospect] [--site aurasushi.com] [--slug aura-sushi]

Run folder (working files):    <work>/runs/<slug>/
Client folder (lasting record): <client root>/<Market>/<Category>/<Status>/<Name>/   (see config.py for where that is)
An existing client folder with the same business name is reused wherever it sits; nothing in it is overwritten.
Prints the paths to use in the next steps.
"""
import argparse, datetime, json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import config  # noqa: E402
import seams  # noqa: E402

MARKETS = ("ID", "US", "Other")
CATEGORIES = ("F&B", "Beauty & Clinic", "Health & Wellness", "Apparel", "Services", "Other")
STATUSES = ("Paid User", "MQL", "Prospect")


def find_existing(root, name):
    """Look only where a business folder can be: <Market>/<Category>/<Status>/<Name> (no drive-wide scan)."""
    for m in MARKETS:
        for c in CATEGORIES:
            for s in STATUSES:
                p = root / m / c / s / name
                if p.is_dir():
                    return p
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--ig", default="")
    ap.add_argument("--site", default="")
    ap.add_argument("--market", required=True, choices=MARKETS)
    ap.add_argument("--category", required=True, choices=CATEGORIES)
    ap.add_argument("--status", default="Prospect", choices=STATUSES)
    ap.add_argument("--slug", default="")
    a = ap.parse_args()

    slug = a.slug or re.sub(r"[^a-z0-9]+", "-", re.sub(r"['\u2019]", "", a.name.lower())).strip("-")
    if seams.proxy_on() and seams.job_slug():   # job mode: the deck slug is the merchant's (job inputs), never a contact's name
        if slug != seams.job_slug():
            print(f"job mode: slug {seams.job_slug()!r} from the job inputs (not {slug!r})")
        slug = seams.job_slug()
    run = config.work() / "runs" / slug
    for d in ("photos", "shots", "gen", "out"):
        (run / d).mkdir(parents=True, exist_ok=True)

    root, shared = config.csm_root()
    folder_name = re.sub(r'[<>:"/\\|?*]', "", a.name).strip()
    csm = find_existing(root, folder_name) or (root / a.market / a.category / a.status / folder_name)
    is_new = not csm.exists()
    for d in ("_data", "assets", "deck"):
        (csm / d).mkdir(parents=True, exist_ok=True)

    meta = {"name": a.name, "slug": slug, "ig": a.ig.lstrip("@"), "site": a.site, "market": a.market, "category": a.category, "status": a.status,
            "csm": str(csm), "audit_root": str(config.audit_root()), "started": datetime.date.today().isoformat()}
    mp = run / "run.json"
    if mp.exists():
        old = json.loads(mp.read_text(encoding="utf-8"))
        meta = {**old, **{k: v for k, v in meta.items() if v}, "started": old.get("started", meta["started"])}
    mp.write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    lp = run / "ledger.json"
    if not lp.exists():
        lp.write_text(json.dumps({"cap_usd": 10.0, "usd_per_credit": 0.06, "items": []}, indent=1), encoding="utf-8")
    print("run folder   :", run)
    print("client folder:", csm, "(new)" if is_new else "(already there, reused)",
          "" if shared else "[local: the Ops shared drive is not mounted on this machine]")
    print("client has   :", ", ".join(sorted(p.name for p in csm.iterdir())))
    print("audit root   :", meta["audit_root"])


if __name__ == "__main__":
    main()
