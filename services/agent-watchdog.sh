#!/bin/bash
# Alerts once when a bot goes offline, and once when it is back.
# It never restarts anything or answers prompts.
set -u
STATE_ROOT=${STATE_ROOT:-/var/lib}
MAX_AGE=${MAX_AGE:-300}

send() {
  echo "$1"
  if [ -z "${ALERT_URL:-}" ]; then echo "ALERT_URL is not set" >&2; return 1; fi
  curl -fsS -m 20 -d "$1" "$ALERT_URL" >/dev/null
}

for bot in agent-bot agent2-bot; do
  [ -d "$STATE_ROOT/$bot" ] || continue # never started on this machine
  flag=$STATE_ROOT/agent-watchdog/$bot.down
  last=$(cat "$STATE_ROOT/$bot/heartbeat" 2>/dev/null)
  [[ "$last" =~ ^[0-9]+$ ]] || last=0
  age=$(( $(date +%s) - last ))
  # The flag changes only after the alert went out, so a failed alert is retried.
  if [ "$age" -gt "$MAX_AGE" ]; then
    [ -e "$flag" ] || { send "$bot is offline" && touch "$flag"; }
  elif [ -e "$flag" ]; then
    send "$bot is back" && rm -f "$flag"
  fi
done
