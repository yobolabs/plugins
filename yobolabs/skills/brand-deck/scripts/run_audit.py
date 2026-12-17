"""Run the social audit for one run folder: collect with Apify, score, draw the phone cards.

    python run_audit.py <run_dir>            needs <run_dir>/brands.csv (one row; columns as audit/brands.example.csv)
    python run_audit.py <run_dir> --collect  collect and score only
    python run_audit.py <run_dir> --visual   draw only (after you filled the todo stats in story.json)

Prints the audit folder. Cost is about USD 0.10 of Apify per brand.
Job mode: the collect first asks the yobo spend step for the audit take; a refusal prints one SPEND REFUSED line and exits 3
with no Apify call (the job goes on with the free steps).
"""
import datetime, json, os, pathlib, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import config  # noqa: E402

AUD = config.SCRIPTS / "audit"


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    run = pathlib.Path(sys.argv[1])
    meta = json.loads((run / "run.json").read_text(encoding="utf-8"))
    root = pathlib.Path(meta.get("audit_root") or config.audit_root())
    root.mkdir(parents=True, exist_ok=True)
    csv = run / "brands.csv"
    if not csv.exists():
        sys.exit(f"missing {csv}: write one row, columns as {AUD / 'brands.example.csv'}")
    env = dict(os.environ, AUDIT_ROOT=str(root), PYTHONIOENCODING="utf-8")
    import seams  # noqa: E402
    tok = None if seams.proxy_on() else config.env("APIFY_TOKEN", required="--visual" not in sys.argv)   # job mode: the proxy holds it
    if tok:
        env["APIFY_TOKEN"] = tok
    today = datetime.date.today().isoformat()
    if "--visual" not in sys.argv:
        r = subprocess.run([sys.executable, str(AUD / "apify_collect.py"), str(csv)], env=env)
        if r.returncode == 3:    # spend refused the audit take: apify_collect printed the fact and made no Apify call
            sys.exit(3)
        if r.returncode:
            sys.exit("collect failed")
    dirs = sorted((d for d in root.glob(f"*/{today}") if (d / "facts.json").exists()), key=lambda d: d.stat().st_mtime)
    if not dirs:
        sys.exit(f"no audit folder for today under {root}")
    adir = dirs[-1]
    if "--collect" not in sys.argv:
        r = subprocess.run([sys.executable, str(AUD / "visual.py"), str(adir)], env=env)
        if r.returncode:
            sys.exit("visual failed (the facts are still saved): " + str(adir))
    meta["audit_dir"] = str(adir)
    (run / "run.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    print("audit folder:", adir)


if __name__ == "__main__":
    main()
