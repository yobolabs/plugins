#!/usr/bin/env bash
# ck-quiet: remix-kb-push skips a prompt starting ⟦CK⟧ (a keep-warm / check-in ping) before any KB query, even when
# forced on (REMIX_KB_HOOK=1); the outcome lands in the hook log as "ck". No network: the query base is a dead port.
set -uo pipefail
H="$(cd "$(dirname "${BASH_SOURCE[0]}")/../hooks" && pwd)"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
fail=0; ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
run() { printf '{"prompt":"%s","cwd":"/tmp"}' "$1" | HOME="$T" REMIX_KB_HOOK=1 REMIX_KB_BASE=http://127.0.0.1:9 node "$H/remix-kb-push.mjs"; }
o=$(run '⟦CK⟧ no reply'); l=$(tail -1 "$T/.claude/logs/remix-kb-push.log" 2>/dev/null)
{ [ -z "$o" ] && printf '%s' "$l" | grep -q "$(printf '\t')ck\$"; } && ok "⟦CK⟧ prompt skipped before the KB query (log: ck)" || bad "⟦CK⟧ prompt: out=${o:0:80} log=$l"
o=$(run 'remix this ad'); l=$(tail -1 "$T/.claude/logs/remix-kb-push.log" 2>/dev/null)
printf '%s' "$l" | grep -q "$(printf '\t')ck\$" && bad "a remix prompt logged ck" || ok "a remix prompt still queries the KB (log: ${l##*ms	})"
lane() { printf '{"prompt":"%s","cwd":"/tmp"}' "$2" | env -u REMIX_KB_HOOK HOME="$T" COS_WORKER="$1" REMIX_KB_BASE=http://127.0.0.1:9 node "$H/remix-kb-push.mjs"; }
o=$(lane m-skills-lead-63 'merge the remix storyboard proposal'); l=$(tail -1 "$T/.claude/logs/remix-kb-push.log" 2>/dev/null)
{ [ -z "$o" ] && printf '%s' "$l" | grep -q "$(printf '\t')skip$"; } && ok "a non-remix worker lane skips the push (log: skip)" || bad "non-remix lane: out=${o:0:80} log=$l"
o=$(lane m-remix-fix-11 'fix the storyboard'); l=$(tail -1 "$T/.claude/logs/remix-kb-push.log" 2>/dev/null)
printf '%s' "$l" | grep -q "$(printf '\t')skip$" && bad "a remix lane skipped" || ok "a remix lane still queries the KB (log: ${l##*ms	})"
exit $fail
