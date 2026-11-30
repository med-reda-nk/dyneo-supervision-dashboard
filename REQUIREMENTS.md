# Node-RED and camera stack requirements

## Supported runtime

- Raspberry Pi 4 with 64-bit Raspberry Pi OS.
- Node.js 20 LTS or later and Node-RED 4.x (installed by the official Raspberry Pi installer).
- A current browser supporting JavaScript, WebGL 2 and MJPEG `<img>` streams.

## Python camera service

The root `requirements.txt` is a valid pip requirements file and includes `camera_service/requirements.txt` (Flask and Waitress). Install platform camera bindings from apt, not pip:

```sh
sudo apt install -y python3-picamera2 python3-opencv python3-numpy python3-venv
python3 -m venv --system-site-packages camera_service/.venv
camera_service/.venv/bin/pip install -r requirements.txt
```

Picamera2, OpenCV and NumPy are supplied by Raspberry Pi OS because they depend on the Raspberry Pi camera/libcamera stack. See [`camera_service/README.md`](camera_service/README.md). YOLO weights and Ultralytics are optional; no trained model is shipped.

## Node-RED palettes

The combined runtime flow requires `@flowfuse/node-red-dashboard` and `node-red-contrib-aedes`. The installer adds these to a dedicated Node-RED user directory and installs `flows/raspberry-pi.json`.

## One-command deployment

Run `./install_raspberry_pi.sh` as the normal Pi user. It configures Node-RED, the local camera service, Nginx routes and systemd services. The dashboard is exposed on port 8080; Node-RED and Python camera ports remain loopback-only.

## Optional Three.js rebuild

Production 3D assets are prebuilt. To rebuild, install the locked dependencies from `dashboard/package-lock.json` and run `npm run build` in `dashboard/`, then run `python tools/embed_dashboard.py` at the repository root.