#!/usr/bin/env bash
# remix-kb-gate.sh starts node only for remix work: a fake node on PATH records each start.
set -uo pipefail
H="$(cd "$(dirname "${BASH_SOURCE[0]}")/../hooks" && pwd)"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/bin"
printf '%s\n' '#!/usr/bin/env bash' 'cat >/dev/null' 'echo started >> "$GATE_MARK"' > "$T/bin/node"
chmod +x "$T/bin/node"
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
[ -x "$H/remix-kb-gate.sh" ] || { echo "FAIL no gate script"; exit 1; }
run() {  # $1 prompt, rest: env assignments
  local p="$1"; shift; rm -f "$T/mark"
  printf '{"prompt":"%s","cwd":"/tmp"}' "$p" | env -i PATH="$T/bin:/usr/bin:/bin" HOME="$T" PWD=/tmp GATE_MARK="$T/mark" "$@" bash "$H/remix-kb-gate.sh"
  [ -f "$T/mark" ]
}
run 'fix the login page' && bad "plain prompt started node" || ok "plain prompt: no node start"
run 'remix this ad' && ok "remix prompt starts node" || bad "remix prompt did not start node"
run 'what does the storyboard need' && ok "trigger word starts node" || bad "trigger word did not start node"
run 'fix the login page' REMIX_KB_HOOK=1 && ok "forced on starts node" || bad "forced on did not start node"
run 'merge the remix proposal' COS_WORKER=m-skills-lead-9 && bad "non-remix worker started node" || ok "non-remix worker: no node start"
run 'fix the page' COS_WORKER=m-remix-fix-1 && ok "remix worker starts node" || bad "remix worker did not start node"
run 'fix the page' CLAUDE_PROJECT_DIR=/tmp/remix-app && ok "remix project dir starts node" || bad "remix project dir did not start node"
exit $fail
