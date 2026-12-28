#!/bin/bash
# Alerts when the last good backup is older than MAX_HOURS.
set -u
LAST_OK=${LAST_OK:-/var/lib/homelab-backup/last_ok}
last=$(cat "$LAST_OK" 2>/dev/null)
[[ "$last" =~ ^[0-9]+$ ]] || last=0
hours=$(( ($(date +%s) - last) / 3600 ))
if [ "$hours" -ge "${MAX_HOURS:-26}" ]; then
  echo "No good backup in the last ${MAX_HOURS:-26} hours" >&2
  [ -z "${ALERT_URL:-}" ] || curl -fsS -m 20 -d "No recent backup" "$ALERT_URL" >/dev/null
  exit 1
fi
echo "Last good backup: ${hours}h ago"
