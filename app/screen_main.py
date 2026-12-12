"""Blick, screen mode: the face camera tracks where you look on the screen; the scene camera behind
the screen films the objects; YOLO finds them; Claude turns the object you look at into a Swedish
question; a double blink says yes; board A speaks it or pages the caregiver.

    .venv/bin/python -m app.screen_main          # then open http://127.0.0.1:8000/look (F = fullscreen)

.env: FACE_CAM (default 1, the MacBook camera), SCENE_CAM (default 0, the iPhone; "phone" streams it from
Safari, which allows the 0.5x lens: see app/phonecam.py).
"""

from __future__ import annotations

import argparse
import os
import threading
import time

import numpy as np

from . import voice
from .calib import record
from .intent import NONE, Rules
from .main import CONFIRM_TAIL, ROOT, Blick
from .phrases import Phrases
from .scenecam import SceneCam
from .screengaze import DOTS, FIRST_SETTLE_S, RECORD_S, SETTLE_S, ScreenGaze

CAREGIVER = "person"
TILE = (0.84, 0.02, 0.99, 0.20)      # on-screen "PERSONAL" tile, top right (x0, y0, x1, y1)
SNAP = 0.12                           # gaze within this distance (screen units) of a box counts as on it
STICK = 1.6                           # the current target keeps hold until the gaze is this much further away


class PhraseMap(dict):
    """by_id for dynamic targets: any label maps to its Swedish phrase."""

    def __init__(self, phrases: Phrases):
        super().__init__()
        self.phrases = phrases

    def get(self, key, default=None):
        return self.phrases.get(key) if key and key != NONE else default

    def __getitem__(self, key):
        return self.phrases.get(key)

    def __contains__(self, key):
        return bool(key)


class ScreenBlick(Blick):
    def __init__(self, strict: bool = False):
        from dotenv import load_dotenv

        load_dotenv(ROOT / ".env")
        face = int(os.environ.get("FACE_CAM", "1"))
        sc = os.environ.get("SCENE_CAM", "0").strip()
        self.scene_index: int | str = sc if sc == "phone" else int(sc)   # "phone": streamed from Safari (0.5x lens)
        super().__init__(strict=strict, camera_index=face)
        r = Rules.strict() if strict else Rules()
        r.caregiver_id, r.gap_s = CAREGIVER, 0.35
        self.rules = r
        self.engine.r = r
        self.engine.blinks.r = r
        self.phrases = Phrases()
        self.by_id = PhraseMap(self.phrases)
        self.sgaze = ScreenGaze.load()
        self.scene: SceneCam | None = None
        self.gaze_pt: tuple[float, float] | None = None
        self.gaze_target = NONE
        self.calib_dot: tuple[float, float] | None = None
        self.calib_err: float | None = self.sgaze.holdout_err() if self.sgaze is not None else None

    def start(self) -> "ScreenBlick":
        source = None
        if self.scene_index == "phone":
            from .phonecam import PhoneFeed, start_phone_server

            source = PhoneFeed()
            port = int(os.environ.get("PHONE_PORT", "8443"))
            start_phone_server(source, port)
            print(f"[phone] open https://<this Mac's IP>:{port}/ on the phone")
        self.scene = SceneCam(self.scene_index, source=source).start()
        super().start()
        threading.Thread(target=self._prefetch, daemon=True).start()
        self.note("start", "Skärmläge" + ("" if self.sgaze else ": tryck C för att kalibrera"))
        return self

    def _prefetch(self) -> None:
        """Ask Claude about every object as soon as YOLO sees it, and render its voice lines."""
        done: set[str] = set()
        while True:
            for d in list(self.scene.detections):
                p = self.phrases.get(d["label"])
                key = (d["label"], p["source"])
                if key not in done:
                    done.add(key)
                    try:
                        voice.pregenerate([p["question_sv"] + CONFIRM_TAIL, p["request_sv"]])
                    except Exception as e:
                        print(f"[voice] {e!r}")
            time.sleep(0.5)

    # ---- where the person looks ----
    def locate(self, s):
        g = self.sgaze.predict(s.features) if (self.sgaze is not None and s.face) else None
        self.gaze_pt = g
        target = NONE
        if g is not None:
            target = self._nearest(g)
        self.gaze_target = target
        return target, None

    def _nearest(self, g: tuple[float, float]) -> str:
        """Snap the gaze point to the nearest object (or the PERSONAL tile) within SNAP of it.
        The current target gets a bonus so the choice does not flicker between two objects."""
        x, y = g
        objs = self.scene.boxes() if self.scene is not None else []
        objs = [(lab, box) for lab, box in objs if self.phrases.ready(lab)]   # never ask before Claude has phrased it
        cands = [(CAREGIVER, TILE)] + objs
        best, best_key = NONE, None
        for label, (x0, y0, x1, y1) in cands:
            dist = float(np.hypot(max(x0 - x, 0.0, x - x1), max(y0 - y, 0.0, y - y1)))
            limit = SNAP * (STICK if label == self.gaze_target else 1.0)
            if dist > limit:
                continue
            key = (dist / (STICK if label == self.gaze_target else 1.0), (x1 - x0) * (y1 - y0))
            if best_key is None or key < best_key:
                best, best_key = label, key
        return best

    def ready(self) -> bool:
        return self.sgaze is not None and self.scene is not None

    # ---- calibration: 9 dots on the screen ----
    def run_calibration(self) -> None:
        with self.lock:
            if self.calibrating:
                return
            self.calibrating = True
            self.engine.reset()
        self.note("calib", "Skärmkalibrering: följ punkten med blicken")
        try:
            self.calib_dot = DOTS[0]
            self._prompt("Följ punkten med blicken")
            X, Y = [], []
            for i, (x, y) in enumerate(DOTS):
                self.calib_dot = (x, y)
                time.sleep(FIRST_SETTLE_S if i == 0 else SETTLE_S)
                smp = record(self.tracker, RECORD_S)
                X.extend(smp)
                Y.extend([(x, y)] * len(smp))
            self.calib_dot = None
            if len(X) < 50:
                self.note("error", "Kalibreringen såg inget ansikte. Kolla ansiktskameran.")
                return
            model, err, dropped = ScreenGaze.fit_best(np.array(X), np.array(Y))
            model.save()
            with self.lock:
                self.sgaze = model
                self.calib_err = err
            extra = f" ({len(dropped)} punkt(er) borttagna)" if dropped else ""
            self.note("calib", f"Kalibrerad: medelfel {err * 100:.0f} % av skärmen{extra}")
        finally:
            self.calib_dot = None
            with self.lock:
                self.calibrating = False
            self.a.state("IDLE")

    def run_drift_fix(self, target_id: str | None = None) -> None:
        if self.sgaze is None:
            return
        with self.lock:
            self.calibrating = True
        try:
            self.calib_dot = (0.5, 0.5)
            time.sleep(0.8)
            smp = record(self.tracker, 1.2)
            if len(smp):
                self.sgaze.recenter(smp)
                self.sgaze.save()
                self.note("calib", "Driftfix: mitten justerad")
        finally:
            self.calib_dot = None
            with self.lock:
                self.calibrating = False

    # ---- dashboard state ----
    def _update_snapshot(self, s, pred) -> None:
        super()._update_snapshot(s, pred)
        snap = self.snapshot
        dets = []
        for d in (self.scene.detections if self.scene else []):
            p = self.phrases.get(d["label"])
            dets.append({**d, "word": p["word"], "question": p["question_sv"], "source": p["source"]})
        snap["calibrated"] = self.sgaze is not None
        snap["targets"] = [{"id": d["label"], "word": d["word"], "name_sv": d["label"], "position_hint": ""} for d in dets]
        snap["caregiver_id"] = CAREGIVER
        snap["screen"] = {
            "gaze": None if self.gaze_pt is None else [round(self.gaze_pt[0], 3), round(self.gaze_pt[1], 3)],
            "target": self.gaze_target,
            "calib_dot": self.calib_dot,
            "detections": dets,
            "scene_fps": self.scene.fps if self.scene else 0.0,
            "tile": TILE,
            "error": None if self.calib_err is None else round(self.calib_err, 3),
        }


def main() -> None:
    import uvicorn

    from .server import create_app

    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()
    blick = ScreenBlick(strict=args.strict).start()
    uvicorn.run(create_app(blick), host="127.0.0.1", port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
