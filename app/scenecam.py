"""Scene camera (behind the screen, facing the objects): finds objects and names them, in its own thread.

- YOLOE (open vocabulary) finds where the objects are; YOLO11n (COCO) is the fallback.
- Each object is tracked from frame to frame, and Claude names it once from a crop (app/namer.py), so a
  can becomes "Red Bull can" instead of "cup". Set NAME_OBJECTS=0 to keep the detector's class names.
Frames stay in memory only; nothing is written to disk.
"""

from __future__ import annotations

import os
import threading
import time
from pathlib import Path

import cv2
import numpy as np

from .gaze import Camera

ROOT = Path(__file__).resolve().parent.parent
YOLO_PATH = ROOT / "models" / "yolo11n.pt"
YOLOE_PATH = ROOT / "models" / "yoloe-11s-seg.pt"
YOLOE_PE = ROOT / "models" / "yoloe_pe.pt"      # cached text embeddings of the class words below

IGNORE = {"dining table", "bed", "couch", "chair", "laptop", "keyboard", "mouse", "tv", "potted plant", "hand", "person"}
SKIP_NAMES = ("marker", "pen", "pencil", "hand", "wall", "table", "cable", "laptop", "computer", "macbook", "monitor", "screen", "chair")   # named, but never offered
KEEP_S = 0.7          # keep a box this long after the detector last saw it (stops flicker)
REMEMBER_S = 30.0     # a name survives this long, so an object that blinks out keeps its name
NAME_AFTER_S = 0.4    # ask Claude once an object has been steady this long
SAME_LOOK = 0.75      # colour match needed to keep a name (same object 0.94+, Red Bull vs chips bag 0.55)
RECHECK_S = 1.5       # how often a named box is checked against the look it had when it was named


def _iou(a, b) -> float:
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, x1 - x0) * max(0.0, y1 - y0)
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua if ua > 0 else 0.0


def _look(frame: np.ndarray, box) -> np.ndarray | None:
    """Colour fingerprint of what is inside a box (hue and saturation), to tell a Red Bull can from a Ramlösa can."""
    h, w = frame.shape[:2]
    x0, y0, x1, y1 = box
    c = frame[int(max(0, y0) * h):int(min(1, y1) * h), int(max(0, x0) * w):int(min(1, x1) * w)]
    if c.size == 0:
        return None
    s = 64 / max(c.shape[:2])
    if s < 1:
        c = cv2.resize(c, (max(1, int(c.shape[1] * s)), max(1, int(c.shape[0] * s))))
    hist = cv2.calcHist([cv2.cvtColor(c, cv2.COLOR_BGR2HSV)], [0, 1], None, [30, 32], [0, 180, 0, 256])
    return cv2.normalize(hist, hist).flatten()


def _same_look(a: np.ndarray | None, b: np.ndarray | None) -> bool:
    return a is not None and b is not None and cv2.compareHist(a, b, cv2.HISTCMP_CORREL) >= SAME_LOOK


def _centre(b):
    return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


GENERIC = {"can", "cans", "bottle", "bar", "bag", "package", "packet", "box", "pack", "of"}


def _short(label: str) -> str:
    """What the label chip on the screen says: the brand without the kind of thing ("Red Bull can" -> "RED BULL"),
    so two drinks never look the same."""
    words = [w for w in label.split() if w.lower() not in GENERIC] or label.split()
    return " ".join(words[:3]).upper()[:16]

class SceneCam:
    def __init__(self, index, conf: float = 0.3, max_fps: float = 10.0, source=None):
        # 4:3 uses the whole sensor: a wider view than 16:9. `source` (a PhoneFeed) replaces the camera.
        self.camera = source if source is not None else Camera(index, 1920, 1440)
        self.model, self.kind = self._load_model()
        self.conf = conf if self.kind == "yolo" else 0.15
        self.min_dt = 1.0 / max_fps
        self.latest_frame: np.ndarray | None = None
        self._tracks: list[dict] = []        # {id, cls, box, conf, first, seen, name, asked}
        self._gone: list[dict] = []          # recently lost tracks, to hand their names on
        self._next_id = 1
        self._lock = threading.Lock()
        self.namer = None
        if os.environ.get("NAME_OBJECTS", "1") != "0":
            from .namer import Namer

            self.namer = Namer()
        self.detections: list[dict] = []
        self.fps = 0.0
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="scene", daemon=True)

    @staticmethod
    def _load_model():
        if YOLOE_PATH.exists() and YOLOE_PE.exists():
            try:
                import torch
                from ultralytics import YOLOE

                m = YOLOE(str(YOLOE_PATH))
                d = torch.load(YOLOE_PE)
                m.set_classes(d["names"], d["pe"])
                return m, "yoloe"
            except Exception as e:
                print(f"[scene] YOLOE failed ({e!r}); using YOLO11n")
        from ultralytics import YOLO

        return YOLO(str(YOLO_PATH)), "yolo"

    def start(self) -> "SceneCam":
        self._thread.start()
        return self

    def stop(self) -> None:
        self._stop.set()
        self.camera.close()

    # ---- tracking ----
    def _match(self, cls: str, box, conf: float, now: float, used: set, frame: np.ndarray) -> None:
        best, best_iou = None, 0.3
        for t in self._tracks:
            if t["id"] in used:
                continue
            i = _iou(t["box"], box)
            if i > best_iou:
                best, best_iou = t, i
        if best is not None:
            best["box"] = tuple(0.6 * n + 0.4 * o for n, o in zip(box, best["box"]))
            best["conf"], best["seen"] = conf, now
            used.add(best["id"])
            return
        t = {"id": self._next_id, "cls": cls, "box": box, "conf": conf, "first": now, "seen": now,
             "name": None, "asked": False, "look": None, "gen": 0, "checked": now}
        self._next_id += 1
        look = None
        for g in self._gone:      # same place, size and colours, recently lost: it is the same object
            if g["name"] is not None and _iou(g["box"], box) > 0.4:
                if look is None:
                    look = _look(frame, box)
                if not _same_look(g.get("look"), look):
                    continue      # something else was put there: name it fresh
                t["name"], t["asked"], t["look"] = g["name"], True, g["look"]
                self._gone.remove(g)
                break
        self._tracks.append(t)
        used.add(t["id"])

    def _ask_name(self, t: dict, frame: np.ndarray) -> None:
        h, w = frame.shape[:2]
        x0, y0, x1, y1 = t["box"]
        px, py = (x1 - x0) * 0.12, (y1 - y0) * 0.12
        crop = frame[int(max(0, y0 - py) * h):int(min(1, y1 + py) * h), int(max(0, x0 - px) * w):int(min(1, x1 + px) * w)]
        if crop.size == 0:
            return
        t["asked"] = True
        t["look"] = _look(frame, t["box"])
        t["gen"] += 1

        def done(name, t=t, gen=t["gen"]):
            with self._lock:
                if t["gen"] != gen:
                    return            # the box was re-asked since: this answer is about an older crop
                t["name"] = name if name is not None else t["cls"]
            if name:
                print(f"[scene] {t['cls']} -> {name}")

        self.namer.submit(crop.copy(), done, alive=lambda t=t: any(x is t for x in self._tracks))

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
            dets = []
            for b in res.boxes:
                cls = res.names[int(b.cls)]
                if cls in IGNORE:
                    continue
                x0, y0, x1, y1 = (float(v) for v in b.xyxy[0])
                box = (x0 / w, y0 / h, x1 / w, y1 / h)
                if box[3] - box[1] > 0.75 or (box[2] - box[0]) * (box[3] - box[1]) > 0.3:
                    continue                          # the laptop lid or the background, not a thing on the table
                dets.append((float(b.conf), cls, box))
            with self._lock:
                used: set = set()
                for c, cls, box in sorted(dets, reverse=True):
                    self._match(cls, box, c, now, used, frame)
                lost = [t for t in self._tracks if now - t["seen"] > KEEP_S]
                self._tracks = [t for t in self._tracks if now - t["seen"] <= KEEP_S]
                self._gone = [g for g in self._gone + lost if now - g["seen"] <= REMEMBER_S]
                for t in self._tracks:
                    if (t["name"] is not None and t["look"] is not None and now - t["checked"] >= RECHECK_S
                            and t["seen"] == now):
                        t["checked"] = now
                        if not _same_look(t["look"], _look(frame, t["box"])):
                            # the box slid onto another object (camera moved, things swapped): name it again
                            print(f"[scene] {t['name']} no longer looks the same, naming again")
                            t["name"], t["asked"], t["first"], t["gen"] = None, False, now, t["gen"] + 1
                    if self.namer is not None and not t["asked"] and now - t["first"] >= NAME_AFTER_S:
                        self._ask_name(t, frame)
                out = []
                for t in self._tracks:
                    if self.namer is not None and t["name"] is None:
                        continue                  # wait for the name, so the label does not jump
                    label = (t["name"] or t["cls"]).strip()
                    if not label or any(w in label.lower() for w in SKIP_NAMES):
                        continue                  # not something to ask for (a hand, the wall, a pen)
                    out.append({"label": label, "short": _short(label), "box": [round(x, 4) for x in t["box"]],
                                "conf": round(t["conf"], 2)})
                self.detections = out
            self.latest_frame = frame
            times = [t for t in times + [now] if now - t <= 1.0]
            self.fps = float(len(times))
            dt = time.monotonic() - t0
            if dt < self.min_dt:
                time.sleep(self.min_dt - dt)

    # ---- queries ----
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
