"""Dashboard: / (live view), /video (camera with eye points, localhost only, never stored),
/ws (state at 10 Hz), and a few control endpoints.
"""

from __future__ import annotations

import asyncio
import threading
import time
from pathlib import Path

import cv2
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

STATIC = Path(__file__).resolve().parent / "static"


def create_app(blick) -> FastAPI:
    app = FastAPI(title="Blick")
    app.mount("/static", StaticFiles(directory=STATIC), name="static")

    @app.get("/")
    def index():
        return FileResponse(STATIC / "index.html")

    @app.get("/video")
    def video():
        def frames():
            last = None
            while True:
                frame = blick.tracker.latest_frame
                s = blick.tracker.latest
                if frame is None or frame is last:
                    time.sleep(0.02)
                    continue
                last = frame
                img = frame.copy()
                if s is not None and s.face:
                    for x, y in s.eye_points:
                        cv2.circle(img, (int(x), int(y)), 5, (80, 255, 120), -1)
                h, w = img.shape[:2]
                img = cv2.resize(img, (640, int(640 * h / w)))
                ok, jpg = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 70])
                if ok:
                    yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpg.tobytes() + b"\r\n"
                time.sleep(1 / 15)

        return StreamingResponse(frames(), media_type="multipart/x-mixed-replace; boundary=frame")

    @app.get("/look")
    def look():
        return FileResponse(STATIC / "look.html")

    @app.get("/scene")
    def scene():
        def frames():
            last = None
            while True:
                sc = getattr(blick, "scene", None)
                frame = sc.latest_frame if sc is not None else None
                if frame is None or frame is last:
                    time.sleep(0.02)
                    continue
                last = frame
                h, w = frame.shape[:2]
                img = cv2.resize(frame, (1280, int(1280 * h / w)))
                ok, jpg = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 75])
                if ok:
                    yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpg.tobytes() + b"\r\n"
                time.sleep(1 / 20)

        return StreamingResponse(frames(), media_type="multipart/x-mixed-replace; boundary=frame")

    @app.websocket("/ws")
    async def ws(sock: WebSocket):
        await sock.accept()
        try:
            while True:
                await sock.send_json(blick.snapshot)
                await asyncio.sleep(0.1)
        except (WebSocketDisconnect, RuntimeError):
            pass

    def bg(fn, *args):
        threading.Thread(target=fn, args=args, daemon=True).start()
        return JSONResponse({"ok": True})

    @app.post("/api/calibrate")
    def api_calibrate():
        return bg(blick.run_calibration)

    @app.post("/api/drift")
    def api_drift(target: str | None = None):
        return bg(blick.run_drift_fix, target)

    @app.post("/api/pause")
    def api_pause():
        blick.set_paused(not blick.paused)
        return JSONResponse({"paused": blick.paused})

    @app.post("/api/test-request")
    def api_test_request(target: str):
        if target not in blick.by_id:
            return JSONResponse({"ok": False, "error": "unknown target"}, status_code=400)
        return bg(blick.test_request, target)

    @app.post("/api/time")
    def api_time(tod: str = "auto"):
        """Demo: pick the time of day (morgon, dag, kvall, natt) or auto (the clock). Screen mode only."""
        if not hasattr(blick, "set_time_of_day"):
            return JSONResponse({"ok": False, "error": "screen mode only"}, status_code=400)
        try:
            blick.set_time_of_day(None if tod == "auto" else tod)
        except ValueError as e:
            return JSONResponse({"ok": False, "error": str(e)}, status_code=400)
        return {"ok": True, "tod": blick.phrases.tod}

    @app.post("/api/test-menu")
    def api_test_menu(target: str):
        """Rehearsal: open the choice menu for an object without gaze (screen mode)."""
        if not hasattr(blick, "_open_menu"):
            return JSONResponse({"ok": False, "error": "screen mode only"}, status_code=400)
        p = blick.by_id.get(target)
        if not p.get("options"):
            return JSONResponse({"ok": False, "error": "no choices yet for this object"}, status_code=400)
        with blick.lock:
            blick._open_menu(target, p, {})
        return {"ok": True}

    return app
