"""Local preview of the DYNEO dashboard with the camera service (PC testing, no Node-RED/Nginx).

Serves dashboard/index.html and its assets, and forwards /camera/* to the camera
service (app.py) like Nginx does on the Pi. Node-RED APIs are not available here,
so the dashboard shows "API unavailable" — that is expected; only the camera
widget is being tested.

Usage (camera service must already run on port 5001):
    python tools/preview_dashboard.py
Then open http://127.0.0.1:8080/dashboard
"""
from __future__ import annotations

import os
from pathlib import Path

import requests
from flask import Flask, Response, abort, send_from_directory

ROOT = Path(__file__).resolve().parent.parent / "dashboard"
CAMERA = os.getenv("CAMERA_SERVICE_URL", "http://127.0.0.1:5001")
app = Flask(__name__)


@app.get("/")
@app.get("/dashboard")
def dashboard():
    return send_from_directory(ROOT, "index.html")


@app.get("/assets/<path:name>")
def assets(name):
    if not (ROOT / "assets" / name).is_file():
        abort(404)
    return send_from_directory(ROOT / "assets", name)


@app.get("/camera/<path:name>")
def camera(name):
    try:
        upstream = requests.get(f"{CAMERA}/camera/{name}", stream=True, timeout=(3, None))
    except requests.RequestException:
        return {"ok": False, "error": "camera service not running on " + CAMERA}, 503
    headers = {k: v for k, v in upstream.headers.items()
               if k.lower() in ("content-type", "cache-control")}
    return Response(upstream.iter_content(chunk_size=None), status=upstream.status_code, headers=headers)


@app.route("/api/<path:_>", methods=["GET", "PUT", "POST"])
def no_node_red(_):
    return {"ok": False, "error": "Node-RED is not running in local preview"}, 503


if __name__ == "__main__":
    from waitress import serve
    print("Dashboard preview: http://127.0.0.1:8080/dashboard")
    serve(app, host="127.0.0.1", port=int(os.getenv("PREVIEW_PORT", "8080")), threads=8)
