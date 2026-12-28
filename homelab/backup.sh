#!/bin/bash
# Nightly encrypted backup with restic, including an optional Postgres dump.
# Any failure sends an alert and leaves the last-success time unchanged.
set -euo pipefail
EXPORTS=${EXPORTS:-/var/lib/homelab-backup/exports}
LAST_OK=${LAST_OK:-/var/lib/homelab-backup/last_ok}

finish() {
  code=$?
  [ $code -eq 0 ] && return
  echo "Backup failed (exit $code)" >&2
  [ -z "${ALERT_URL:-}" ] || curl -fsS -m 20 -d "Nightly backup failed" "$ALERT_URL" >/dev/null || true
}
trap finish EXIT

mkdir -p "$EXPORTS"
chmod 700 "$EXPORTS"
exec 9>"$EXPORTS/.lock"
flock -n 9 || { trap - EXIT; echo "A backup is already running" >&2; exit 1; }

# If a database is configured, a missing dump is a failure, never a skip.
if [ -n "${DB_CONTAINER:-}" ]; then
  dump="$EXPORTS/database.sql.gz"
  docker exec "$DB_CONTAINER" pg_dumpall --clean --if-exists --username="${DB_USER:-postgres}" | gzip > "$dump.tmp"
  gzip -dc "$dump.tmp" | tail -n 20 | grep "database cluster dump complete" >/dev/null || { echo "Database dump is incomplete" >&2; exit 1; }
  mv "$dump.tmp" "$dump"
fi

# One folder per line in BACKUP_LIST. A missing folder is a failure too.
paths=("$EXPORTS")
while IFS= read -r path || [ -n "$path" ]; do
  [[ -z "$path" || "$path" == \#* ]] && continue
  [ -e "$path" ] || { echo "Missing: $path" >&2; exit 1; }
  paths+=("$path")
done < "$BACKUP_LIST"

restic backup "${paths[@]}" --exclude='**/thumbs/**' --exclude='**/encoded-video/**' \
  --exclude='**/.cache/**' --exclude='**/node_modules/**' --exclude='**/__pycache__/**'
restic forget --keep-daily 7 --keep-weekly 4 --keep-monthly 6 --prune
date +%s > "$LAST_OK"
