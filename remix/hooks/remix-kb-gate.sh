#!/usr/bin/env bash
# UserPromptSubmit gate for remix-kb-push.mjs: decide "is this remix work" in the shell, so most prompts never start
# node. Node start can take seconds on a Mac under memory pressure, past the hook timeout, and the user sees a
# timeout notice on every prompt. Same rules as isRemix() in remix-kb-push.mjs; the node hook still checks again.
in=$(cat)
go=0
if [ "${REMIX_KB_HOOK:-}" = 1 ]; then
  go=1
elif [ -n "${COS_WORKER:-}" ]; then
  printf '%s' "$COS_WORKER" | grep -qiE 'remix|video|job|ad-?prod' && go=1
else
  printf '%s' "$in" | grep -qiwE '(remix[a-z]*|templates?|storyboards?|needs|teardowns?|briefs?|line[- ]?drawings?|sheets?|ready[- ]?ads?)' && go=1
  case "${CLAUDE_PROJECT_DIR:-} ${PWD:-}" in *[Rr][Ee][Mm][Ii][Xx]*) go=1 ;; esac
  compgen -e | grep -i remix | grep -qv '^REMIX_KB_' && go=1
fi
[ "$go" = 1 ] || exit 0
printf '%s' "$in" | exec node "$(dirname "$0")/remix-kb-push.mjs"
