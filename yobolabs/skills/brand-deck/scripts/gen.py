"""One paid image or video generation for a brand-deck run, in job mode: ledger, spend step, generate, wait, download.

    python gen.py <run_dir> image <id> --prompt-file F [--ref URL ...] [--aspect 4:5] [--credits 1.25] [--out PATH]
    python gen.py <run_dir> video <id> --prompt-file F --start URL [--duration 5] [--credits 12.5] [--out PATH]

Order, every time: ledger.py can (exit 1 = STOP, nothing generated) -> spend.py step (a refusal is a fact, not a stop)
-> submit -> wait -> download -> ledger.py add. Default out: <run>/gen/raw/<id>.png (image) or <id>.mp4 (video).
Reference photos: upload with publish.upload() first and pass the https links as --ref / --start.

Only for job mode (the yobo proxy). Outside a job, use the Higgsfield connector as SKILL.md step 6 says.

Proxy calls ({proxy} = BRAND_DECK_PROXY_BASE, Authorization: Bearer <job credential>):
  POST {proxy}/higgsfield/generate    {"kind":"image|video","model":"gpt-image-2.6|magi-2","prompt":"...","aspect_ratio":"4:5|9:16",
                                       "quality":"high","resolution":"1k","references":["https://..."],"start_image":"https://...",
                                       "duration":5,"takeId":"<take id>"}      -> {"id": "<generation id>"}
  GET  {proxy}/higgsfield/jobs/<id>   -> {"status":"queued|running|completed|failed","url":"https://...(result file)","error":"..."}
"""
import argparse, json, pathlib, subprocess, sys, time, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import seams  # noqa: E402
import spend as spend_mod  # noqa: E402

MODEL = {"image": "gpt-image-2.6", "video": "magi-2"}
DEFAULT_CREDITS = {"image": 1.25, "video": 12.5}


def call(method, path, body=None, timeout=120):
    req = urllib.request.Request(seams.higgs_api() + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + seams.job_cred(), "Content-Type": "application/json", "Accept": "application/json", "User-Agent": seams.UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as ex:
        try:
            return ex.code, json.loads(ex.read() or b"{}")
        except ValueError:
            return ex.code, {}
    except (urllib.error.URLError, TimeoutError, OSError) as ex:
        return 0, {"error": f"{type(ex).__name__}: {ex}"}      # no answer (timeout, connection): the wait loop polls again


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run"); ap.add_argument("kind", choices=("image", "video")); ap.add_argument("id")
    ap.add_argument("--prompt-file", required=True); ap.add_argument("--ref", action="append", default=[]); ap.add_argument("--start")
    ap.add_argument("--aspect"); ap.add_argument("--duration", type=int, default=5); ap.add_argument("--credits", type=float)
    ap.add_argument("--out"); ap.add_argument("--wait-s", type=int, default=900)
    a = ap.parse_args()
    if not seams.proxy_on():
        sys.exit("gen.py is for job mode only (BRAND_DECK_PROXY_BASE and BRAND_DECK_JOB_CRED_FILE). Use the Higgsfield connector otherwise.")
    run = pathlib.Path(a.run)
    credits = a.credits or DEFAULT_CREDITS[a.kind]
    what = f"{a.id} {a.kind}"
    if subprocess.run([sys.executable, str(HERE / "ledger.py"), str(run), "can", str(credits), what]).returncode:
        sys.exit(1)        # ledger said STOP: do not generate
    status, out, take = spend_mod.spend(run, a.kind, credits, what, f"{run.name}-{a.id}")
    if not 200 <= status < 300:
        # a refused take does not run: record the fact, make no paid call
        sys.exit(f"spend: REFUSED status {status} {out.get('error') if isinstance(out, dict) else ''} (fact): not generating {what}; use the free fallback")
    print("spend: ok")
    body = {"kind": a.kind, "model": MODEL[a.kind], "prompt": pathlib.Path(a.prompt_file).read_text(encoding="utf-8"),
            "aspect_ratio": a.aspect or ("4:5" if a.kind == "image" else "9:16"), "quality": "high", "resolution": "1k",
            "references": a.ref, "takeId": take or f"{run.name}-{a.id}"}
    if a.kind == "video":
        body.update({"start_image": a.start, "duration": a.duration})
    code, r = call("POST", "/generate", body)
    if code not in (200, 201, 202) or not r.get("id"):
        sys.exit(f"generate refused ({code}): {r.get('error') if isinstance(r, dict) else ''}")
    gid = r["id"]
    subprocess.run([sys.executable, str(HERE / "ledger.py"), str(run), "add", str(credits), what, str(gid)], check=True)   # charged once started
    end = time.time() + a.wait_s
    while time.time() < end:
        code, r = call("GET", f"/jobs/{gid}", timeout=330)   # a video GET waits up to outreach.video_poll_seconds (route max 300 s)
        st = r.get("status") if isinstance(r, dict) else None
        if st == "completed" and r.get("url"):
            break
        if code == 0 or code >= 500:
            print(f"poll {gid}: no answer ({code}), polling again")
        elif st == "failed" or code >= 400:
            sys.exit(f"generation {gid} failed ({code}): {r.get('error') if isinstance(r, dict) else ''}")
        time.sleep(10)
    else:
        sys.exit(f"generation {gid} not done after {a.wait_s}s (charged, ledger has it). Job id {gid}: report it, do not resubmit.")
    out_p = pathlib.Path(a.out) if a.out else run / "gen" / "raw" / f"{a.id}.{'png' if a.kind == 'image' else 'mp4'}"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(r["url"], headers={"User-Agent": seams.UA}), timeout=280) as resp:
        out_p.write_bytes(resp.read())
    print(f"generated {a.id}: {out_p}")
    print(f"result url {a.id}: {r['url']}")   # public https (yobo rehosts it): a video's asset link, a still's --start link


if __name__ == "__main__":
    main()
