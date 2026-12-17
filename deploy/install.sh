#!/usr/bin/env bash
# Installs the BSF-Pulse host logger on Raspberry Pi OS Bookworm (Raspberry Pi 5).
# Flash the Pico 2 first (README, Install and calibrate, step 1). Run from the repository root:
#   sudo ./deploy/install.sh
set -euo pipefail
[ "$(id -u)" -eq 0 ] || { echo "Run with sudo"; exit 1; }
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CFG=/boot/firmware/config.txt

apt-get update
apt-get install -y python3-venv
# Pi 5 clock: charge the official rechargeable RTC battery (SC1163). Never with a non-rechargeable cell.
grep -q "^dtparam=rtc_bbat_vchg" "$CFG" || echo "dtparam=rtc_bbat_vchg=3000000" >> "$CFG"

id bsfpulse >/dev/null 2>&1 || useradd --system --groups dialout --create-home bsfpulse
mkdir -p /opt/bsf-pulse/deploy /etc/bsf-pulse /var/lib/bsf-pulse
cp "$ROOT"/logger.py "$ROOT"/clockcheck.py "$ROOT"/check_run.py /opt/bsf-pulse/
cp "$ROOT"/deploy/run_session.sh /opt/bsf-pulse/deploy/
chmod 755 /opt/bsf-pulse/deploy/run_session.sh
[ -f /etc/bsf-pulse/session.env ] || cp "$ROOT"/deploy/session.example.env /etc/bsf-pulse/session.env
python3 -m venv /opt/bsf-pulse/venv
/opt/bsf-pulse/venv/bin/pip install pyserial
chown -R bsfpulse:bsfpulse /var/lib/bsf-pulse

cp "$ROOT"/deploy/bsf-pulse.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable bsf-pulse

echo "Installed. Next:"
echo "  1. ls -l /dev/serial/by-id/   then  sudo nano /etc/bsf-pulse/session.env   (port, bin, zero, counts per kg)"
echo "  2. sudo reboot                (logging starts; files in /var/lib/bsf-pulse)"
echo "  3. python3 /opt/bsf-pulse/clockcheck.py and journalctl -u bsf-pulse -f"
