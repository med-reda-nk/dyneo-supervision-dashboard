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

## Snowshoe detector settings

The service uses the trained snowshoe model `models/best_ncnn_model/` (light NCNN export, 416 px, fast on the Pi CPU). The heavy `best.pt` is not versioned. A detection is only reported once the same tracked object has been visible for `YOLO_MIN_DURATION` seconds, which removes short false-positive flashes. `/camera/detections` returns `count` (number of snowshoes) and the boxes.

| Variable | Default | Meaning |
|---|---|---|
| `CAMERA_SOURCE` | `picamera` | `picamera`, a USB camera index (`0`, `2`, ...) or a video file path |
| `YOLO_MODEL_PATH` | `models/best_ncnn_model` | NCNN export folder (or a `.pt` file) |
| `YOLO_CONF` | `0.5` | minimum confidence |
| `YOLO_IMGSZ` | `416` | inference size, must match the NCNN export |
| `YOLO_EVERY_N` | `5` | run inference every N frames |
| `YOLO_MIN_DURATION` | `1.0` | seconds before a detection counts |

Test on a Windows PC with a USB camera (PowerShell, from `camera_service/`):

```powershell
$env:CAMERA_SOURCE="2"; python app.py
```
Then open `http://127.0.0.1:5001/camera/stream` and `http://127.0.0.1:5001/camera/detections`.

To see the camera inside the dashboard without Node-RED/Nginx, run in a second terminal (repo root): `python tools/preview_dashboard.py`, then open `http://127.0.0.1:8080/dashboard`.
