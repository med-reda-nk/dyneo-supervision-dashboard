#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_USER="${SUDO_USER:-$(id -un)}"
TARGET_HOME="$(getent passwd "$TARGET_USER" | cut -d: -f6)"
NR_DIR="$TARGET_HOME/.node-red"
CAMERA_DIR="$ROOT/camera_service"

if [[ "$EUID" -eq 0 ]]; then
  echo "Run this script as your normal Raspberry Pi user, not with sudo." >&2
  exit 1
fi
if [[ -z "$TARGET_HOME" || ! -f "$ROOT/flows/raspberry-pi.json" ]]; then
  echo "Run from a complete DYNEO repository checkout." >&2
  exit 1
fi

sudo apt-get update
sudo apt-get install -y curl git nginx python3-venv python3-picamera2 python3-opencv python3-numpy

if ! command -v node-red >/dev/null 2>&1; then
  bash <(curl -fsSL https://github.com/node-red/linux-installers/releases/latest/download/install-update-nodered-deb)
fi

mkdir -p "$NR_DIR"
BACKUP_DIR="$NR_DIR/dyneo-backup-$(date +%Y%m%d%H%M%S)"
mkdir -p "$BACKUP_DIR"
find "$NR_DIR" -maxdepth 1 -type f \( -name 'flows*.json' -o -name 'settings.js' \) -exec cp -a {} "$BACKUP_DIR/" \;
cp "$ROOT/flows/raspberry-pi.json" "$NR_DIR/flows.json"
if [[ ! -f "$NR_DIR/settings.js" ]]; then
  echo "Node-RED settings.js not found at $NR_DIR/settings.js" >&2
  exit 1
fi
python3 - "$NR_DIR/settings.js" <<'PYSETTINGS'
from pathlib import Path
import re
import sys
p = Path(sys.argv[1])
s = p.read_text()
s = re.sub(r'^[ \t]*(?:uiHost|flowFile)[ \t]*:.*?,?[ \t]*$', '', s, flags=re.MULTILINE)
start = s.find('module.exports = {')
if start < 0:
    raise SystemExit('Cannot safely update Node-RED settings.js; restore it from the backup and set uiHost and flowFile manually.')
insert_at = start + len('module.exports = {')
s = s[:insert_at] + '\n    uiHost: "127.0.0.1",\n    flowFile: "flows.json",' + s[insert_at:]
p.write_text(s)
PYSETTINGS

npm install --prefix "$NR_DIR" @flowfuse/node-red-dashboard node-red-contrib-aedes
sudo systemctl restart nodered.service

python3 -m venv --system-site-packages "$CAMERA_DIR/.venv"
"$CAMERA_DIR/.venv/bin/pip" install --upgrade pip
"$CAMERA_DIR/.venv/bin/pip" install -r "$ROOT/requirements.txt"
sudo tee /etc/systemd/system/dyneo-camera.service >/dev/null <<UNIT
[Unit]
Description=DYNEO Raspberry Pi camera and optional YOLO service
After=network.target

[Service]
Type=simple
User=$TARGET_USER
WorkingDirectory=$CAMERA_DIR
Environment=CAMERA_BIND=127.0.0.1
Environment=CAMERA_PORT=5001
Environment=YOLO_MODEL_PATH=$CAMERA_DIR/models/best_ncnn_model
ExecStart=$CAMERA_DIR/.venv/bin/python $CAMERA_DIR/app.py
Restart=on-failure
RestartSec=3
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
UNIT

sudo install -m 0644 "$ROOT/camera_service/nginx-dyneo.conf" /etc/nginx/sites-available/dyneo
sudo ln -sfn /etc/nginx/sites-available/dyneo /etc/nginx/sites-enabled/dyneo
sudo nginx -t
sudo systemctl daemon-reload
sudo systemctl enable --now nodered.service dyneo-camera.service nginx
sudo systemctl restart nodered.service dyneo-camera.service nginx

echo "DYNEO is starting. Open http://$(hostname -I | awk '{print $1}'):8080/dashboard"
echo "Check services with: sudo systemctl status nodered dyneo-camera nginx"
echo "Node-RED and camera ports bind to loopback; Nginx exposes only the dashboard routes."
echo "Optional YOLO: install camera_service/requirements-yolo.txt in the camera venv and place approved weights at camera_service/models/best_ncnn_model."