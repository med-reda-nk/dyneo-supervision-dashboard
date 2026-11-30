"""Local Raspberry Pi camera stream with an optional YOLO inference adapter."""
from __future__ import annotations

import os
import threading
import time
from pathlib import Path
from typing import Any

import cv2
from flask import Flask, Response, jsonify

app = Flask(__name__)
FRAME_SIZE = (1280, 720)
JPEG_QUALITY = int(os.getenv("CAMERA_JPEG_QUALITY", "82"))
MODEL_PATH = Path(os.getenv("YOLO_MODEL_PATH", str(Path(__file__).parent / "models" / "best.pt")))

class YoloDetector:
    """Optional Ultralytics YOLO adapter. No model is shipped with this project."""
    def __init__(self, model_path: Path) -> None:
        self.model_path = model_path
        self.model: Any = None
        self.error: str | None = None
        if not model_path.is_file():
            return
        try:
            from ultralytics import YOLO
            self.model = YOLO(str(model_path))
        except Exception as exc:
            self.error = f"Model load failed: {type(exc).__name__}"

    @property
    def status(self) -> str:
        if self.model is not None:
            return "ready"
        return "error" if self.error else "placeholder"

    def predict(self, frame):
        if self.model is None:
            return frame, []
        results = self.model.predict(frame, verbose=False, device=os.getenv("YOLO_DEVICE", "cpu"))
        result = results[0]
        detections = []
        for box in result.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            confidence = float(box.conf[0])
            class_id = int(box.cls[0])
            label = f"{self.model.names.get(class_id, class_id)} {confidence:.0%}"
            cv2.rectangle(frame, (x1, y1), (x2, y2), (128, 39, 108), 2)
            cv2.putText(frame, label, (x1, max(22, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, .55, (255, 255, 255), 2, cv2.LINE_AA)
            detections.append({"class_id": class_id, "label": str(self.model.names.get(class_id, class_id)), "confidence": round(confidence, 4), "box": [x1, y1, x2, y2]})
        return frame, detections

class CameraRuntime:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.frame_lock = threading.Condition()
        self.frame = None
        self.detections: list[dict[str, Any]] = []
        self.last_error: str | None = None
        self.started = False
        self.detector = YoloDetector(MODEL_PATH)
        from picamera2 import Picamera2
        self.camera = Picamera2()
        self.camera.configure(self.camera.create_video_configuration(main={"size": FRAME_SIZE, "format": "RGB888"}, controls={"FrameRate": 20}))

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
                rgb = self.camera.capture_array()
                frame = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
                frame_number += 1
                # Keep inference off most capture frames so the MJPEG feed remains responsive.
                if self.detector.model is not None and frame_number % 5 == 0:
                    _, self.detections = self.detector.predict(frame.copy())
                if self.detector.model is not None:
                    frame = self._draw_cached_boxes(frame)
                ok, encoded = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
                if ok:
                    with self.frame_lock:
                        self.frame = encoded.tobytes()
                        self.last_error = None
                        self.frame_lock.notify_all()
            except Exception as exc:
                self.last_error = type(exc).__name__
                time.sleep(.25)

    def _draw_cached_boxes(self, frame):
        for detection in self.detections:
            x1, y1, x2, y2 = detection["box"]
            label = f"{detection['label']} {detection['confidence']:.0%}"
            cv2.rectangle(frame, (x1, y1), (x2, y2), (128, 39, 108), 2)
            cv2.putText(frame, label, (x1, max(22, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, .55, (255, 255, 255), 2, cv2.LINE_AA)
        return frame

    def next_jpeg(self) -> bytes | None:
        with self.frame_lock:
            if self.frame is None:
                self.frame_lock.wait(timeout=2)
            return self.frame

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
    return jsonify({"ok": camera_ok, "camera": "ready" if camera_ok else "unavailable", "camera_error": runtime_error or (runtime.last_error if runtime else None), "yolo": runtime.detector.status if runtime else "unavailable", "model_configured": bool(runtime and runtime.detector.model), "detections": runtime.detections if runtime else []}), (200 if camera_ok else 503)

@app.get("/camera/detections")
def detections():
    if runtime is None:
        return jsonify({"ok": False, "detections": [], "error": runtime_error or "camera unavailable"}), 503
    return jsonify({"ok": True, "model": runtime.detector.status, "detections": runtime.detections})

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
        return jsonify({"ok": False, "error": "Pi camera unavailable", "detail": runtime_error}), 503
    response = Response(mjpeg_frames(), mimetype="multipart/x-mixed-replace; boundary=frame")
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Accel-Buffering"] = "no"
    return response

if __name__ == "__main__":
    from waitress import serve
    serve(app, host=os.getenv("CAMERA_BIND", "127.0.0.1"), port=int(os.getenv("CAMERA_PORT", "5001")), threads=8, channel_timeout=3600)
