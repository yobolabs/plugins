"""Higgsfield spend guard for one brand-deck run. Hard cap: USD 10 per run (about 166 credits at USD 0.06).

    python ledger.py <run_dir> can <credits> "<what>"     exit 0 if it fits under the cap, exit 1 if not (then do NOT generate)
    python ledger.py <run_dir> add <credits> "<what>" [job_id]   record a generation that was started (failed jobs too, if charged)
    python ledger.py <run_dir> status                     spent, left, item list

Rule: call `can` before every generation and `add` right after starting it. Never raise the cap in the file;
only Garda can change it, in chat.
"""
import contextlib, datetime, json, os, pathlib, sys


@contextlib.contextmanager
def locked(run):
    """One ledger reader-writer at a time: parallel gen.py runs each add their row, none lost or half-read."""
    f = open(pathlib.Path(run) / "ledger.lock", "a+")
    try:
        try:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX)
        except ImportError:                      # Windows
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)
        yield
    finally:
        f.close()


def load(run):
    p = pathlib.Path(run) / "ledger.json"
    if not p.exists():
        sys.exit(f"no ledger in {run}; run init.py first")
    return p, json.loads(p.read_text(encoding="utf-8"))


def spent(L):
    return sum(i["credits"] for i in L["items"])


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    with locked(sys.argv[1]):
        run_cmd()


def run_cmd():
    p, L = load(sys.argv[1])
    cap = min(float(L.get("cap_usd", 10.0)), 10.0)   # the file can lower the cap, never raise it
    rate = float(L.get("usd_per_credit", 0.06))
    cap_cr = cap / rate
    cmd = sys.argv[2]
    if cmd == "status":
        s = spent(L)
        print(f"spent {s:.2f} credits (USD {s * rate:.2f}) of {cap_cr:.0f} credits (USD {cap:.2f}); left {cap_cr - s:.2f} credits")
        for i in L["items"]:
            print(f'  {i["credits"]:>6.2f}  {i["what"]}')
        return
    credits, what = float(sys.argv[3]), sys.argv[4]
    s = spent(L)
    if s + credits > cap_cr + 1e-9:
        print(f"STOP: {what} needs {credits:.2f} credits, only {cap_cr - s:.2f} left under the USD {cap:.0f} cap. Do not generate.")
        sys.exit(1)
    if cmd == "can":
        print(f"ok: {credits:.2f} credits fits, {cap_cr - s - credits:.2f} left after")
    elif cmd == "add":
        L["items"].append({"credits": credits, "what": what, "job": sys.argv[5] if len(sys.argv) > 5 else "", "at": datetime.datetime.now().isoformat(timespec="seconds")})
        tmp = p.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(L, indent=1, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, p)
        print(f"recorded. spent {s + credits:.2f} credits (USD {(s + credits) * rate:.2f}), left {cap_cr - s - credits:.2f}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
