"""Where things live on this machine. Nothing here is specific to one person's computer.

Work folder   BRAND_DECK_WORK, else ./brand-deck-work under the folder you run from. Runs are in <work>/runs/<slug>.
Client folder CSM_ROOT if set; else the Yobo Ops shared drive when Google Drive for desktop is mounted
              (G:\\Shared drives\\Ops\\CSM on Windows, ~/Library/CloudStorage/GoogleDrive-*/Shared drives/Ops/CSM on Mac);
              else <work>/clients.
Keys          read from the environment first, then from a .env file: BRAND_DECK_ENV, the folder you run from and its
              parents, the work folder, the skill folder. Keys are never printed.
"""
import glob, os, pathlib, re, sys

HOME = pathlib.Path(__file__).resolve().parent.parent      # the skill folder
SCRIPTS = HOME / "scripts"


def work():
    p = pathlib.Path(os.environ.get("BRAND_DECK_WORK") or (pathlib.Path.cwd() / "brand-deck-work"))
    p.mkdir(parents=True, exist_ok=True)
    return p


def csm_root():
    """(path, is_shared_drive)"""
    if os.environ.get("CSM_ROOT"):
        return pathlib.Path(os.environ["CSM_ROOT"]), True
    for c in [r"G:\Shared drives\Ops\CSM"] + glob.glob(os.path.expanduser("~/Library/CloudStorage/GoogleDrive-*/Shared drives/Ops/CSM")):
        if pathlib.Path(c).is_dir():
            return pathlib.Path(c), True
    return work() / "clients", False


def audit_root():
    root, shared = csm_root()
    return (root / "_audits") if shared else (work() / "audits")


def _env_files():
    out = []
    if os.environ.get("BRAND_DECK_ENV"):
        out.append(pathlib.Path(os.environ["BRAND_DECK_ENV"]))
    cwd = pathlib.Path.cwd()
    for d in [cwd, *cwd.parents, work(), HOME]:
        f = d / ".env"
        if f not in out:
            out.append(f)
    return [f for f in out if f.is_file()]


def env(name, required=True):
    v = os.environ.get(name)
    if v:
        return v.strip()
    for f in _env_files():
        for line in f.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = re.match(r"\s*(?:export\s+)?" + re.escape(name) + r"\s*=\s*(.*)", line)
            if m and m.group(1).strip().strip("\"'"):
                return m.group(1).strip().strip("\"'")
    if required:
        sys.exit(f"{name} is not set. Put {name}=... in a .env file (copy .env.example) or export it. See README.md.")
    return ""


if __name__ == "__main__":      # python config.py  -> shows what this machine will use, never the key values
    root, shared = csm_root()
    print("skill folder :", HOME)
    print("work folder  :", work())
    print("client folder:", root, "(Ops shared drive)" if shared else "(local, the Ops drive is not mounted)")
    print("audit folder :", audit_root())
    print(".env files   :", ", ".join(str(f) for f in _env_files()) or "none found")
    import seams
    if seams.proxy_on():
        print("job mode     : Slides, Apify and generation go through the job proxy; no keys needed")
        sys.exit(0)
    for k in ("APIFY_TOKEN", "API_KEY", "SLIDES_ADMIN_KEY", "APPS_API_KEY"):
        print(f"{k:13}:", "set" if env(k, required=False) else "MISSING")
