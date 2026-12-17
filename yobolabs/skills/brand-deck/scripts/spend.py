"""Yobo spend step for one paid call in an outreach job (OUT-B3). Outside job mode it does nothing.

    python spend.py <run_dir> <image|video|audit> <credits> "<what>" [take_id]

POST {yobo}/api/v1/internal/outreach/jobs/{jobId}/spend   Authorization: Bearer <job credential>
body {"takeId": "<run slug>-<n>-<kind>", "kind": "image|video|audit", "credits": <number>, "what": "<text>"}
Idempotent on (jobId, takeId): the same take id again is not charged twice. Pass your own take id to repeat a take safely.

A refusal (409 payer_unset, a missing route, a network error) is a FACT for the report and a STOP for that one paid take:
it is printed as one line and appended to <run_dir>/spend-facts.jsonl, and this command's exit code stays 0 so the job goes on
with its free steps. Every paid call asks the one shared check, gate(), and does not run when it says refused: gen.py (each
image and video) and audit/apify_collect.py (the audit collect, so run_audit.py too). Put every fact in the final report.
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


AUDIT_CREDITS, AUDIT_WHAT = 1.7, "social audit"   # the audit take SKILL.md asks for; same take id again is not charged twice


def gate(run, kind, credits, what, take=None):
    """The one check every paid call in job mode makes first. Returns (ok, take_id, fact_line).
    ok is True when the spend answered 2xx, or outside job mode (nothing to ask: behaviour unchanged).
    ok is False on any other answer, a network error included: the caller must make no paid call for this take
    and print fact_line, which names the take and the reason (it is also in <run>/spend-facts.jsonl)."""
    status, out, take = spend(run, kind, credits, what, take)
    if status == 0 and isinstance(out, dict) and out.get("skipped"):
        return True, take, ""
    if 200 <= status < 300:
        return True, take, ""
    return False, take, f"SPEND REFUSED (fact): take {take} ({what}) status {status} error {reason(out)}: not run, free steps go on"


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
