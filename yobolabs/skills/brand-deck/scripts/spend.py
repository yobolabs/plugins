"""Yobo spend step for one paid call in an outreach job (OUT-B3). Outside job mode it does nothing.

    python spend.py <run_dir> <image|video|audit> <credits> "<what>" [take_id]

POST {yobo}/api/v1/internal/outreach/jobs/{jobId}/spend   Authorization: Bearer <job credential>
body {"takeId": "<run slug>-<n>-<kind>", "kind": "image|video|audit", "credits": <number>, "what": "<text>"}
Idempotent on (jobId, takeId): the same take id again is not charged twice. Pass your own take id to repeat a take safely.

A refusal (409 payer_unset, a missing route, a network error) is a FACT, never a stop: it is printed as one line and
appended to <run_dir>/spend-facts.jsonl, and the exit code stays 0 so the run goes on. Put every fact in the final report.
"""
import datetime, hashlib, json, pathlib, sys, urllib.error, urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import seams  # noqa: E402


def spend(run, kind, credits, what, take=None):
    """Returns (status, body, take_id). status 0 = not in job mode or no answer."""
    run = pathlib.Path(run)
    url = seams.spend_url()
    if not url or not seams.proxy_on():
        return 0, {"skipped": "not_in_job_mode"}, ""
    slug = run.name
    take = take or f"{slug}-{kind}-" + hashlib.md5(f"{what}|{credits}".encode()).hexdigest()[:8]
    body = {"takeId": take, "kind": kind, "credits": float(credits), "what": what}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": "Bearer " + seams.job_cred(), "Content-Type": "application/json", "Accept": "application/json", "User-Agent": seams.UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            status, out = r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as ex:
        status = ex.code
        try:
            out = json.loads(ex.read() or b"{}")
        except ValueError:
            out = {}
    except Exception as ex:   # network: a fact
        status, out = 0, {"error": type(ex).__name__}
    fact = {"at": datetime.datetime.now().isoformat(timespec="seconds"), "takeId": take, "kind": kind, "credits": float(credits),
            "what": what, "status": status, "error": reason(out)}
    with open(run / "spend-facts.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(fact, ensure_ascii=False) + "\n")
    return status, out, take


def reason(out):
    """The refusal reason: the body's error or code field, else its key names (never values), else None."""
    if not isinstance(out, dict) or not out:
        return None
    return out.get("error") or out.get("code") or ("keys: " + ",".join(sorted(out)[:5]))


def main():
    if len(sys.argv) < 5 or sys.argv[2] not in ("image", "video", "audit"):
        sys.exit(__doc__)
    status, out, take = spend(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else None)
    if status == 0 and out.get("skipped"):
        print("spend: not in job mode, nothing to record")
    elif 200 <= status < 300:
        print(f"spend ok: take {take}")
    else:
        print(f"SPEND REFUSED (fact): the paid step does not run: take {take} status {status} error {reason(out)}")


if __name__ == "__main__":
    main()
