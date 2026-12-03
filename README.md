# DYNEO Supervision Dashboard

A Raspberry Pi 4 application for the Usine École production-line demonstrator. Node-RED serves the web dashboard, telemetry APIs and Poste 1 MQTT flow. A local Python camera service provides a low-latency MJPEG preview and an optional YOLO inference hook.

## Install on Raspberry Pi OS (64-bit)

```sh
git clone https://github.com/med-reda-nk/dyneo-supervision-dashboard.git
cd dyneo-supervision-dashboard
chmod +x install_raspberry_pi.sh
./install_raspberry_pi.sh
```

Open `http://<raspberry-pi-ip>:8080/dashboard`. The installer prepares Node-RED, installs the Aedes MQTT broker palette, loads the consolidated flow, installs Picamera2/OpenCV from Raspberry Pi OS packages, installs the Python dependencies in a system-package-aware virtual environment, and configures Nginx plus systemd services. Before replacing the active Node-RED flow, the installer creates a timestamped backup of existing flows and settings in the standard `.node-red` directory.

The app is reachable through Nginx on port 8080. Node-RED (1880) and the camera service (5001) bind to loopback; do not expose those ports directly. For remote access, put the Nginx endpoint behind the project's private Tailscale setup.

## Camera and YOLO

Connect a compatible CSI or USB camera to the Pi. The dashboard camera widget expects `/camera/stream`; Nginx forwards this to the Python service. Health is available at `/camera/health`, and detection JSON at `/camera/detections`.

No model weights are included. To enable the YOLO placeholder, install the optional dependencies described in `camera_service/README.md` and put a validated Ultralytics-compatible model at `camera_service/models/best.pt` (or set `YOLO_MODEL_PATH`). Without weights, camera viewing still works and the UI reports **YOLO · MODEL PLACEHOLDER**.

## Dependency files

- [`requirements.txt`](requirements.txt): pip requirements for the camera service.
- [`dashboard/package.json`](dashboard/package.json): optional local Three.js asset rebuild tooling. The production dashboard bundle is already committed; npm is not required to run it.
- Node-RED palette modules are installed by `install_raspberry_pi.sh`.
- Picamera2, OpenCV and NumPy come from Raspberry Pi OS apt packages to stay compatible with libcamera.

## Development and flow rebuild

After changing `dashboard/index.html` or its 3D source, build the bundle from `dashboard/` (`npm ci && npm run build`) and regenerate the runtime flow from the project root (`python tools/embed_dashboard.py`). The dashboard/API endpoints and Poste 1 MQTT acquisition nodes are kept together in the Node-RED flow. The script synchronizes both checked-in deployment filenames from that consolidated flow.

## Project documents

Functional analysis, architecture, PoC notes, ROI and source decisions are in [`docs/`](docs/). Asset attribution is in [`dashboard/ASSETS.md`](dashboard/ASSETS.md). Camera service setup is in [`camera_service/README.md`](camera_service/README.md).