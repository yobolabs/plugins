#!/usr/bin/env bash
# brand-deck bootstrap: ONE venv, reused by every run. Safe to run again and again (a no-op when ready).
#
#   BD_PY="$(bash scripts/bootstrap.sh)"      # stdout = the venv python path, nothing else. Logs go to stderr.
#
# Venv folder   BRAND_DECK_VENV, else ~/.cache/brand-deck/venv
# Base python   BRAND_DECK_PYTHON, else python3 (3.10 or newer). Never bare "python" (can be 2.7) and never a bare
#               "pip" (Homebrew and other system pythons refuse it: externally managed).
# Installs      requirements.txt (next to this scripts folder) into the venv only; re-installs only when that file changes.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REQ="$HERE/../requirements.txt"
VENV="${BRAND_DECK_VENV:-$HOME/.cache/brand-deck/venv}"
BASE="${BRAND_DECK_PYTHON:-python3}"
VPY="$VENV/bin/python"
log() { echo "brand-deck bootstrap: $*" >&2; }

[ -f "$REQ" ] || { log "requirements.txt not found at $REQ"; exit 2; }
command -v "$BASE" >/dev/null 2>&1 || { log "$BASE not found on PATH. Install Python 3.10 or newer (python3)."; exit 2; }
"$BASE" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' \
  || { log "$BASE is $("$BASE" -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null || echo unknown), need 3.10 or newer."; exit 2; }

if command -v shasum >/dev/null 2>&1; then WANT="$(shasum -a 256 "$REQ" | cut -d' ' -f1)"
elif command -v sha256sum >/dev/null 2>&1; then WANT="$(sha256sum "$REQ" | cut -d' ' -f1)"
else WANT="$(cksum "$REQ" | cut -d' ' -f1,2 | tr ' ' '-')"; fi
STAMP="$VENV/.brand-deck-requirements.sha"

ready() { [ -x "$VPY" ] && [ -f "$STAMP" ] && [ "$(cat "$STAMP")" = "$WANT" ] && "$VPY" -c 'import PIL, pptx' >/dev/null 2>&1; }

if ready; then echo "$VPY"; exit 0; fi

# one builder at a time (two job sessions on one Mac); wait up to 5 minutes, then take over a stale lock
LOCK="$VENV.lock"
mkdir -p "$(dirname "$VENV")"
n=0
until mkdir "$LOCK" 2>/dev/null; do
  if ready; then echo "$VPY"; exit 0; fi
  n=$((n + 1))
  if [ "$n" -gt 150 ]; then log "stale lock $LOCK, taking over"; rm -rf "$LOCK"; mkdir "$LOCK" 2>/dev/null || true; break; fi
  sleep 2
done
trap 'rm -rf "$LOCK"' EXIT

if ready; then echo "$VPY"; exit 0; fi

if [ ! -x "$VPY" ] || ! "$VPY" -c 'import sys' >/dev/null 2>&1; then
  log "creating venv $VENV with $BASE"
  rm -rf "$VENV"
  "$BASE" -m venv "$VENV" >&2
fi

log "installing requirements.txt into the venv"
export PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_INPUT=1
"$VPY" -m pip install --quiet -r "$REQ" >&2
"$VPY" -c 'import PIL, pptx' >&2
printf '%s' "$WANT" > "$STAMP"
echo "$VPY"
