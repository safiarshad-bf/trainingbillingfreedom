#!/usr/bin/env bash
# Daily SQLite backup, keeps 30 days. Add to cron as root:
#   15 2 * * * /srv/bf-training/app/deploy/backup.sh
set -euo pipefail
DB=/srv/bf-training/data/db.sqlite3
DEST=/srv/bf-training/backups
mkdir -p "$DEST"
/srv/bf-training/venv/bin/python - "$DB" "$DEST/db-$(date +%F).sqlite3" <<'PY'
import sqlite3, sys
src, dst = sqlite3.connect(sys.argv[1]), sqlite3.connect(sys.argv[2])
src.backup(dst); dst.close(); src.close()
PY
find "$DEST" -name 'db-*.sqlite3' -mtime +30 -delete
