"""Where brand-deck talks to the outside. Defaults are today's hosts; nothing here switches behaviour.

Env (all optional, hosts only):
  BRAND_DECK_SLIDES_BASE   public Slides host            default https://slides.yobolabs.ai
  BRAND_DECK_LIVE_BASE     public deck host              default https://deck.pages.yobolabs.ai
  BRAND_DECK_APIFY_BASE    Apify API host                default https://api.apify.com

Job mode (an outreach job session): when BOTH of these are set, the Slides API, Apify and image/video generation
are called through the yobo job-credential proxy, with the job credential as the Bearer token. No other key is needed.
  BRAND_DECK_PROXY_BASE      {yobo}/api/v1/internal/outreach/jobs/{jobId}/proxy      (no trailing slash)
  BRAND_DECK_JOB_CRED_FILE   path of the job's job-credential file (read at every call, never printed)
  BRAND_DECK_SPEND_URL       optional; default is the proxy base with /proxy replaced by /spend
  BRAND_DECK_INPUTS_FILE     optional; the job's outreach-inputs.json, default &lt;parent of BRAND_DECK_WORK&gt;/outreach-inputs.json
                             (job_slug(): the deck slug is the merchant's, inputs.slug, else the slugified merchant name)
Proxy paths:  {proxy}/slides/<slides path>   {proxy}/apify/<apify path>   {proxy}/higgsfield/<path>
Page route (job mode only): the proxy base with /proxy replaced by /page. publish.py publishes the deck there as a Slides
landing page (prepare -> content -> publish), not as a Slides app; uploads still go through {proxy}/slides/api/upload.
Public page checks (publish.py) always use the public hosts above, never the proxy.
"""
import json
import os
import re
import sys

SLIDES_DEFAULT = "https://slides.yobolabs.ai"
LIVE_DEFAULT = "https://deck.pages.yobolabs.ai"
APIFY_DEFAULT = "https://api.apify.com"
UA = "brand-deck/1.0"   # the one User-Agent every outbound call sends; Cloudflare 1010 refuses the default Python-urllib one


def _e(name):
    return (os.environ.get(name) or "").strip().rstrip("/")


def proxy_base():
    b, f = _e("BRAND_DECK_PROXY_BASE"), (os.environ.get("BRAND_DECK_JOB_CRED_FILE") or "").strip()
    return b if (b and f) else ""


def proxy_on():
    return bool(proxy_base())


def job_cred():
    """The job credential, read now from its file. Never printed."""
    try:
        t = open(os.environ["BRAND_DECK_JOB_CRED_FILE"], encoding="utf-8").read().strip()
    except OSError:
        t = ""
    if not t:
        sys.exit("job mode: the job credential file is missing or empty")
    return t


def token(default_fn):
    """Bearer token for the call: the job credential in job mode, else whatever default_fn() gives (today's key)."""
    return job_cred() if proxy_on() else default_fn()


def slides_public():
    return _e("BRAND_DECK_SLIDES_BASE") or SLIDES_DEFAULT


def slides_api():
    return proxy_base() + "/slides" if proxy_on() else slides_public()


def live_base():
    return _e("BRAND_DECK_LIVE_BASE") or LIVE_DEFAULT


def apify_api():
    return proxy_base() + "/apify" if proxy_on() else (_e("BRAND_DECK_APIFY_BASE") or APIFY_DEFAULT)


def higgs_api():
    return proxy_base() + "/higgsfield" if proxy_on() else ""


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"['\u2019]", "", (s or "").lower())).strip("-")


def job_inputs():
    """Job mode only: the job inputs (outreach-inputs.json, written by job_intake.py outreach-inputs), else {}."""
    if not proxy_on():
        return {}
    p = _e("BRAND_DECK_INPUTS_FILE")
    if not p:
        w = _e("BRAND_DECK_WORK")
        p = os.path.join(os.path.dirname(w), "outreach-inputs.json") if w else ""
    try:
        v = json.load(open(p, encoding="utf-8")) if p else {}
    except (OSError, ValueError):
        v = {}
    return v if isinstance(v, dict) else {}


def job_slug():
    """Job mode: the merchant's deck slug: inputs.slug, else the slugified merchantName. Never a person's name. "" outside a job."""
    i = job_inputs()
    return slugify(i.get("slug") or "") or slugify(i.get("merchantName") or "")


def page_url():
    """Job mode: yobo's outreach page route ({yobo}/api/v1/internal/outreach/jobs/{jobId}/page), else ""."""
    if not proxy_on():
        return ""
    b = proxy_base()
    return (b[: -len("/proxy")] if b.endswith("/proxy") else b) + "/page"


def spend_url():
    u = _e("BRAND_DECK_SPEND_URL")
    if u or not proxy_on():
        return u
    b = proxy_base()
    return (b[: -len("/proxy")] if b.endswith("/proxy") else b) + "/spend"
