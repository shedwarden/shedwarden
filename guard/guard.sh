#!/bin/sh
# Runs the guard and fails closed.
# Claude Code and agy let a tool call through when a hook crashes or times out.
# Claude Code blocks on exit code 2. agy ignores exit codes and needs a JSON answer.
dir=$(dirname "$(readlink -f "$0")")
timeout 5 python3 -I "$dir/pretool_guard.py" "$@" || {
  echo "Guard failed or timed out, so the call was blocked." >&2
  [ "${1:-}" = agy ] || exit 2
  echo '{"decision": "deny", "reason": "Guard failed or timed out"}'
}
