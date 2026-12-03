# Raspberry Pi camera service

This Python service captures a Raspberry Pi CSI camera or a USB/laptop camera with OpenCV, runs the bundled snowshoe NCNN model when available, and emits an MJPEG preview. It binds to loopback by default; expose only the required `/camera/` routes through the same-origin reverse proxy used for the dashboard.

## Raspberry Pi OS setup

```sh
sudo apt update
sudo apt install -y python3-picamera2 python3-opencv python3-numpy python3-venv nginx
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -r requirements-yolo.txt
python app.py
```

Check `http://127.0.0.1:5001/camera/health` and stream `http://127.0.0.1:5001/camera/stream`. The dashboard-facing paths should be proxied as `/camera/` on the same origin using `nginx-dyneo.conf`. Install that Nginx sample as a site and open `http://<pi-address>:8080/dashboard`. Keep Node-RED (1880) and the camera service (5001) bound to loopback/private access.

## Run as a service

Copy `dyneo-camera.service` to `/etc/systemd/system/`, edit its project path and service user, then run `sudo systemctl daemon-reload && sudo systemctl enable --now dyneo-camera`.


## Laptop webcam preview (Windows development)

Install the Windows camera dependencies in a virtual environment and start the same service with OpenCV device index 0:

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements-windows.txt
.venv\Scripts\python app.py
```

The dashboard on `http://127.0.0.1:1880/dashboard` defaults to `http://127.0.0.1:5001/camera/stream` for laptop preview. Set `CAMERA_DEVICE=1` to choose another OpenCV camera index. If the webcam cannot open, close other camera apps and try another device index.

## Snowshoe detector

The repository includes an NCNN snowshoe model at `models/best_ncnn_model/`. The service loads it by default and exposes detections at `/camera/detections`. The optional `requirements-yolo.txt` supports an Ultralytics `.pt` model when needed; set `YOLO_MODEL_PATH` to select a different model. Validate model classes and confidence thresholds before using detections for quality decisions.

## Snowshoe detector settings

The service uses the trained snowshoe model `models/best_ncnn_model/` (light NCNN export, 416 px, fast on the Pi CPU). The heavy `best.pt` is not versioned. A detection is only reported once the same tracked object has been visible for `YOLO_MIN_DURATION` seconds, which removes short false-positive flashes. `/camera/detections` returns `count` (number of snowshoes) and the boxes.

| Variable | Default | Meaning |
|---|---|---|
| `CAMERA_SOURCE` | `auto` | `auto` selects Pi CSI where available and otherwise OpenCV; set `picamera`, a camera index (`0`, `2`, ...) or a video file path to override |
| `CAMERA_DEVICE` | `0` | OpenCV camera index used by `auto` fallback and Windows laptop setup |
| `YOLO_MODEL_PATH` | `models/best_ncnn_model` | NCNN export folder (or a `.pt` file) |
| `YOLO_CONF` | `0.5` | minimum confidence |
| `YOLO_IMGSZ` | `416` | inference size, must match the NCNN export |
| `YOLO_EVERY_N` | `5` | run inference every N frames |
| `YOLO_MIN_DURATION` | `1.0` | seconds before a detection counts |

Test on a Windows PC with a USB camera (PowerShell, from `camera_service/`):

```powershell
$env:CAMERA_SOURCE="auto"; $env:CAMERA_DEVICE="0"; python app.py
```
Then open `http://127.0.0.1:5001/camera/stream` and `http://127.0.0.1:5001/camera/detections`.

To see the camera inside the dashboard without Node-RED/Nginx, run in a second terminal (repo root): `python tools/preview_dashboard.py`, then open `http://127.0.0.1:8080/dashboard`.
