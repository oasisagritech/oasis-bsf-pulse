#!/usr/bin/env bash
# Start one logging session. Every start writes a new file, because logger.py never appends.
set -euo pipefail
source /etc/bsf-pulse/session.env
python3 /opt/bsf-pulse/clockcheck.py   # exit 1 while the clock reads before 2026: systemd retries
mkdir -p /var/lib/bsf-pulse
FILE="/var/lib/bsf-pulse/${BIN}-$(date -u +%Y%m%dT%H%M%SZ).jsonl"
echo "Logging to $FILE"
exec /opt/bsf-pulse/venv/bin/python /opt/bsf-pulse/logger.py "$PORT" "$FILE" \
  --zero "$ZERO" --counts-per-kg "$COUNTS_PER_KG"
