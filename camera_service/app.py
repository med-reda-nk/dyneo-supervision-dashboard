"""Local camera stream with a YOLO snowshoe detector (Raspberry Pi or PC)."""
from __future__ import annotations

import os
import threading
import time
from pathlib import Path
from typing import Any

import cv2
from flask import Flask, Response, jsonify, request

app = Flask(__name__)
FRAME_SIZE = (1280, 720)
JPEG_QUALITY = int(os.getenv("CAMERA_JPEG_QUALITY", "82"))
MODELS_DIR = Path(__file__).parent / "models"
# Light NCNN export (fast on the Pi) is the default; a .pt file can still be set with YOLO_MODEL_PATH.
MODEL_PATH = Path(os.getenv("YOLO_MODEL_PATH", str(MODELS_DIR / "best_ncnn_model")))

# Camera source: "auto" prefers Pi CSI when available, otherwise OpenCV, or an explicit source:
# a camera index ("0", "2", ...) for USB cameras such as the RealSense, or a video file path.
CAMERA_SOURCE = os.getenv("CAMERA_SOURCE", "auto")
CAMERA_DEVICE = os.getenv("CAMERA_DEVICE", "0")

# Detection settings
YOLO_CONF = float(os.getenv("YOLO_CONF", "0.5"))                   # minimum confidence
YOLO_IMGSZ = int(os.getenv("YOLO_IMGSZ", "416"))                   # must match the NCNN export size
YOLO_EVERY_N = int(os.getenv("YOLO_EVERY_N", "5"))                 # run inference every N frames
YOLO_MIN_DURATION = float(os.getenv("YOLO_MIN_DURATION", "1.0"))   # s before a detection counts
YOLO_MAX_GAP = float(os.getenv("YOLO_MAX_GAP", "1.0"))             # s before a lost track is dropped
YOLO_HOLD = float(os.getenv("YOLO_HOLD", "0.5"))                   # s a confirmed box stays if it flickers


class YoloDetector:
    """Ultralytics YOLO adapter with tracking and a persistence filter.

    A detection is only reported once the same tracked object has been seen for
    YOLO_MIN_DURATION seconds, which removes short false-positive flashes.
    """

    def __init__(self, model_path: Path) -> None:
        self.model_path = model_path
        self.model: Any = None
        self.error: str | None = None
        self.tracks: dict[int, dict[str, Any]] = {}
        if not model_path.exists():  # .pt file or NCNN/ONNX export folder
            return
        try:
            from ultralytics import YOLO
            self.model = YOLO(str(model_path), task="detect")
        except Exception as exc:
            self.error = f"Model load failed: {type(exc).__name__}"

    @property
    def status(self) -> str:
        if self.model is not None:
            return "ready"
        return "error" if self.error else "placeholder"

    def predict(self, frame) -> list[dict[str, Any]]:
        if self.model is None:
            return []
        now = time.monotonic()
        result = self.model.track(
            frame, conf=YOLO_CONF, imgsz=YOLO_IMGSZ, persist=True, tracker="bytetrack.yaml",
            device=os.getenv("YOLO_DEVICE", "cpu"), verbose=False,
        )[0]

        if result.boxes.id is not None:
            ids = result.boxes.id.int().tolist()
            for box, conf, cls, tid in zip(result.boxes.xyxy.tolist(), result.boxes.conf.tolist(),
                                           result.boxes.cls.int().tolist(), ids):
                track = self.tracks.setdefault(tid, {"first": now})
                track.update(last=now, box=[int(v) for v in box], conf=float(conf), cls=int(cls))

        # Forget tracks not seen for too long (their timer restarts if they come back)
        self.tracks = {k: v for k, v in self.tracks.items() if now - v["last"] <= YOLO_MAX_GAP}

        detections = []
        for tid, t in self.tracks.items():
            if now - t["first"] >= YOLO_MIN_DURATION and now - t["last"] <= YOLO_HOLD:
                detections.append({
                    "id": tid,
                    "class_id": t["cls"],
                    "label": str(self.model.names.get(t["cls"], t["cls"])),
                    "confidence": round(t["conf"], 4),
                    "box": t["box"],
                })
        return detections


class OpenCVCamera:
    """USB camera (e.g. RealSense colour stream) or video file through OpenCV."""

    def __init__(self, source: str) -> None:
        self.is_file = not source.isdigit()
        if self.is_file:
            self.cap = cv2.VideoCapture(source)
        else:
            backend = cv2.CAP_DSHOW if os.name == "nt" else cv2.CAP_ANY
            self.cap = cv2.VideoCapture(int(source), backend)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_SIZE[0])
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_SIZE[1])
        if not self.cap.isOpened():
            raise RuntimeError(f"Cannot open camera source {source!r}")
        self.delay = 1 / (self.cap.get(cv2.CAP_PROP_FPS) or 30) if self.is_file else 0

    def start(self) -> None:
        pass

    def read_bgr(self):
        ok, frame = self.cap.read()
        if not ok and self.is_file:  # loop video files for testing
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ok, frame = self.cap.read()
        if not ok:
            raise RuntimeError("Frame grab failed")
        if self.delay:
            time.sleep(self.delay)
        return frame


class PiCamera:
    """Raspberry Pi CSI camera through Picamera2."""

    def __init__(self) -> None:
        from picamera2 import Picamera2
        self.camera = Picamera2()
        self.camera.configure(self.camera.create_video_configuration(
            main={"size": FRAME_SIZE, "format": "RGB888"}, controls={"FrameRate": 20}))

    def start(self) -> None:
        self.camera.start()

    def read_bgr(self):
        return cv2.cvtColor(self.camera.capture_array(), cv2.COLOR_RGB2BGR)


class CameraRuntime:
    def __init__(self) -> None:
        self.frame_lock = threading.Condition()
        self.frame = None
        self.detections: list[dict[str, Any]] = []
        self.last_error: str | None = None
        self.started = False
        self.detector = YoloDetector(MODEL_PATH)
        if CAMERA_SOURCE == "picamera":
            self.camera = PiCamera()
        elif CAMERA_SOURCE == "auto" and os.name != "nt":
            try:
                self.camera = PiCamera()
            except Exception:
                self.camera = OpenCVCamera(CAMERA_DEVICE)
        else:
            self.camera = OpenCVCamera(CAMERA_DEVICE if CAMERA_SOURCE == "auto" else CAMERA_SOURCE)

    def start(self) -> None:
        if self.started:
            return
        self.camera.start()
        self.started = True
        threading.Thread(target=self._capture_loop, name="camera-capture", daemon=True).start()

    def _capture_loop(self) -> None:
        frame_number = 0
        while True:
            try:
                frame = self.camera.read_bgr()
                frame_number += 1
                # Keep inference off most capture frames so the MJPEG feed remains responsive.
                if self.detector.model is not None and frame_number % YOLO_EVERY_N == 0:
                    self.detections = self.detector.predict(frame.copy())
                if self.detector.model is not None:
                    frame = self._draw_overlay(frame)
                ok, encoded = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
                if ok:
                    with self.frame_lock:
                        self.frame = encoded.tobytes()
                        self.last_error = None
                        self.frame_lock.notify_all()
            except Exception as exc:
                self.last_error = type(exc).__name__
                time.sleep(.25)

    def _draw_overlay(self, frame):
        for detection in self.detections:
            x1, y1, x2, y2 = detection["box"]
            label = f"{detection['label']} {detection['confidence']:.0%}"
            cv2.rectangle(frame, (x1, y1), (x2, y2), (128, 39, 108), 2)
            cv2.putText(frame, label, (x1, max(22, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, .55, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.rectangle(frame, (10, 10), (300, 60), (0, 0, 0), -1)
        cv2.putText(frame, f"Snowshoes: {len(self.detections)}", (20, 46),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2, cv2.LINE_AA)
        return frame

    def next_jpeg(self) -> bytes | None:
        # Wait for the next captured frame instead of resending the same one in a busy loop
        with self.frame_lock:
            self.frame_lock.wait(timeout=2)
            return self.frame


@app.after_request
def allow_local_dashboard(response):
    origin = request.headers.get("Origin", "")
    allowed = {"http://127.0.0.1:1880", "http://localhost:1880"}
    configured = os.getenv("DASHBOARD_ORIGIN", "")
    if configured:
        allowed.add(configured.rstrip("/"))
    if origin in allowed:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Vary"] = "Origin"
        response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


@app.route("/camera/health", methods=["OPTIONS"])
@app.route("/camera/detections", methods=["OPTIONS"])
@app.route("/camera/stream", methods=["OPTIONS"])
def camera_preflight():
    return ("", 204)


runtime: CameraRuntime | None = None
runtime_error: str | None = None
try:
    runtime = CameraRuntime()
    runtime.start()
except Exception as exc:
    runtime_error = type(exc).__name__


@app.get("/camera/health")
def health():
    camera_ok = runtime is not None and runtime.frame is not None
    detections = runtime.detections if runtime else []
    return jsonify({
        "ok": camera_ok,
        "camera": "ready" if camera_ok else "unavailable",
        "camera_source": CAMERA_SOURCE,
        "camera_error": runtime_error or (runtime.last_error if runtime else None),
        "yolo": runtime.detector.status if runtime else "unavailable",
        "model_configured": bool(runtime and runtime.detector.model),
        "count": len(detections),
        "detections": detections,
    }), (200 if camera_ok else 503)


@app.get("/camera/detections")
def detections():
    if runtime is None:
        return jsonify({"ok": False, "count": 0, "detections": [], "error": runtime_error or "camera unavailable"}), 503
    return jsonify({"ok": True, "model": runtime.detector.status, "count": len(runtime.detections), "detections": runtime.detections})


def mjpeg_frames():
    while True:
        frame = runtime.next_jpeg() if runtime else None
        if frame is None:
            time.sleep(.1)
            continue
        yield b"--frame\r\nContent-Type: image/jpeg\r\nCache-Control: no-store\r\n\r\n" + frame + b"\r\n"


@app.get("/camera/stream")
def stream():
    if runtime is None:
        return jsonify({"ok": False, "error": "Camera unavailable", "detail": runtime_error}), 503
    response = Response(mjpeg_frames(), mimetype="multipart/x-mixed-replace; boundary=frame")
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Accel-Buffering"] = "no"
    return response


if __name__ == "__main__":
    from waitress import serve
    serve(app, host=os.getenv("CAMERA_BIND", "127.0.0.1"), port=int(os.getenv("CAMERA_PORT", "5001")), threads=8, channel_timeout=3600)
