# Raspberry Pi camera service

This Python service captures a Pi CSI/USB camera with Picamera2 and emits an MJPEG preview. It binds to loopback by default; expose only the required `/camera/` routes through the same-origin reverse proxy used for the dashboard.

## Raspberry Pi OS setup

```sh
sudo apt update
sudo apt install -y python3-picamera2 python3-opencv python3-numpy python3-venv nginx
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -r requirements.txt
python app.py
```

Check `http://127.0.0.1:5001/camera/health` and stream `http://127.0.0.1:5001/camera/stream`. The dashboard-facing paths should be proxied as `/camera/` on the same origin using `nginx-dyneo.conf`. Install that Nginx sample as a site and open `http://<pi-address>:8080/dashboard`. Keep Node-RED (1880) and the camera service (5001) bound to loopback/private access.

## Run as a service

Copy `dyneo-camera.service` to `/etc/systemd/system/`, edit its project path and service user, then run `sudo systemctl daemon-reload && sudo systemctl enable --now dyneo-camera`.

## YOLO placeholder

No weights are included. Put a validated Ultralytics-compatible `.pt` model at `camera_service/models/best.pt`, or set `YOLO_MODEL_PATH`. Then install optional `requirements-yolo.txt` in an environment compatible with the Pi’s CPU architecture. The service returns `yolo: placeholder` and no detections until both model and runtime are available. It annotates preview frames and exposes JSON at `/camera/detections`. Validate model classes and confidence thresholds before using detections for quality decisions.
