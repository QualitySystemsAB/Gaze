"""Scene camera (behind the screen, facing the objects) + YOLO object detection, in its own thread.
Frames stay in memory only; nothing is written to disk.
"""

from __future__ import annotations

import threading
import time
from pathlib import Path

import numpy as np

from .gaze import Camera

ROOT = Path(__file__).resolve().parent.parent
YOLO_PATH = ROOT / "models" / "yolo11n.pt"

IGNORE = {"dining table", "bed", "couch", "chair", "laptop", "keyboard", "mouse", "tv", "potted plant"}
KEEP_S = 0.7          # keep a box this long after YOLO last saw it (stops flicker)


class SceneCam:
    def __init__(self, index: int, conf: float = 0.35, max_fps: float = 12.0):
        from ultralytics import YOLO

        self.camera = Camera(index)
        self.model = YOLO(str(YOLO_PATH))
        self.conf = conf
        self.min_dt = 1.0 / max_fps
        self.latest_frame: np.ndarray | None = None
        self._tracks: dict[str, dict] = {}    # label -> {box, conf, seen}
        self.detections: list[dict] = []
        self.fps = 0.0
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="scene", daemon=True)

    def start(self) -> "SceneCam":
        self._thread.start()
        return self

    def stop(self) -> None:
        self._stop.set()
        self.camera.close()

    def _run(self) -> None:
        last_seq, times = -1, []
        while not self._stop.is_set():
            seq, frame = self.camera.latest()
            if frame is None or seq == last_seq:
                time.sleep(0.005)
                continue
            last_seq = seq
            t0 = time.monotonic()
            h, w = frame.shape[:2]
            res = self.model.predict(frame, conf=self.conf, verbose=False, imgsz=640)[0]
            now = time.monotonic()
            best: dict[str, dict] = {}
            for b in res.boxes:
                label = self.model.names[int(b.cls)]
                if label in IGNORE:
                    continue
                c = float(b.conf)
                x0, y0, x1, y1 = (float(v) for v in b.xyxy[0])
                box = (x0 / w, y0 / h, x1 / w, y1 / h)
                if label not in best or c > best[label]["conf"]:
                    best[label] = {"box": box, "conf": c}
            for label, d in best.items():
                old = self._tracks.get(label)
                if old is not None:      # light smoothing so boxes do not jump
                    d["box"] = tuple(0.6 * n + 0.4 * o for n, o in zip(d["box"], old["box"]))
                d["seen"] = now
                self._tracks[label] = d
            self._tracks = {k: v for k, v in self._tracks.items() if now - v["seen"] <= KEEP_S}
            self.detections = [{"label": k, "box": [round(x, 4) for x in v["box"]], "conf": round(v["conf"], 2)}
                               for k, v in self._tracks.items()]
            self.latest_frame = frame
            times = [t for t in times + [now] if now - t <= 1.0]
            self.fps = float(len(times))
            dt = time.monotonic() - t0
            if dt < self.min_dt:
                time.sleep(self.min_dt - dt)

    def hit(self, gx: float, gy: float, pad: float = 0.05) -> str | None:
        """The detected object under the gaze point: smallest padded box that contains it."""
        hits = []
        for d in self.detections:
            x0, y0, x1, y1 = d["box"]
            if x0 - pad <= gx <= x1 + pad and y0 - pad <= gy <= y1 + pad:
                hits.append(((x1 - x0) * (y1 - y0), d["label"]))
        return min(hits)[1] if hits else None

    def boxes(self) -> list[tuple[str, tuple[float, float, float, float]]]:
        return [(d["label"], tuple(d["box"])) for d in self.detections]
