"""Camera thread + MediaPipe FaceLandmarker: one gaze feature vector and a blink signal per frame.

Everything runs locally. Frames are never written to disk.

Smoke test:
    .venv/bin/python -m app.gaze              # prints fps, eye-look blendshapes, head yaw/pitch
    .venv/bin/python -m app.gaze --guided     # also asks (aloud) to look left/right/up/down and prints a summary
"""

from __future__ import annotations

import argparse
import math
import os
import subprocess
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions, vision

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "models" / "face_landmarker.task"

LOOK_KEYS = [
    "eyeLookInLeft", "eyeLookOutLeft", "eyeLookUpLeft", "eyeLookDownLeft",
    "eyeLookInRight", "eyeLookOutRight", "eyeLookUpRight", "eyeLookDownRight",
]
IRIS_KEYS = ["irisXR", "irisYR", "irisXL", "irisYL"]
HEAD_KEYS = ["yaw", "pitch", "roll"]
FEATURE_NAMES = LOOK_KEYS + IRIS_KEYS + HEAD_KEYS

# Landmark ids (478-point mesh with iris). "R" is the eye around 33/133, "L" the one around 362/263.
IRIS_R, IRIS_L = 468, 473
CORNERS_R, CORNERS_L = (33, 133), (362, 263)
LIDS_R, LIDS_L = (159, 145), (386, 374)
EYE_DRAW_IDS = [IRIS_R, IRIS_L, *CORNERS_R, *CORNERS_L, *LIDS_R, *LIDS_L]

# Head angles are in degrees; scale them so they sit in roughly the same range as blendshapes (0..1).
HEAD_SCALE = 1.0 / 30.0


@dataclass
class GazeSample:
    t: float                      # time.monotonic() of the frame
    face: bool                    # a face was found
    features: np.ndarray          # smoothed, len(FEATURE_NAMES); zeros when face is False
    raw: np.ndarray               # unsmoothed features
    blink_l: float = 0.0
    blink_r: float = 0.0
    yaw_deg: float = 0.0
    pitch_deg: float = 0.0
    roll_deg: float = 0.0
    eye_points: list = field(default_factory=list)  # [(x_px, y_px)] for EYE_DRAW_IDS, for the dashboard
    fps: float = 0.0

    @property
    def blink(self) -> float:
        return max(self.blink_l, self.blink_r)

    def as_dict(self) -> dict:
        return {name: float(v) for name, v in zip(FEATURE_NAMES, self.features)}


def _euler_from_matrix(m: np.ndarray) -> tuple[float, float, float]:
    """Yaw, pitch, roll in degrees from the rotation part of a 4x4 transform."""
    r = m[:3, :3]
    sy = math.hypot(r[0, 0], r[1, 0])
    pitch = math.degrees(math.atan2(r[2, 1], r[2, 2]))
    yaw = math.degrees(math.atan2(-r[2, 0], sy))
    roll = math.degrees(math.atan2(r[1, 0], r[0, 0]))
    return yaw, pitch, roll


def _iris_in_eye(pts: np.ndarray, iris: int, corners: tuple[int, int], lids: tuple[int, int]) -> tuple[float, float]:
    """Iris centre inside the eye: x along the corner-to-corner axis (0..1), y across it.

    y is the offset of the iris from the midpoint between the lids, divided by the lid opening,
    so it stays comparable between people and distances.
    """
    c1, c2 = pts[corners[0]], pts[corners[1]]
    axis = c2 - c1
    width2 = float(axis @ axis) or 1e-6
    p = pts[iris]
    x = float((p - c1) @ axis) / width2
    up, low = pts[lids[0]], pts[lids[1]]
    height = float(np.linalg.norm(low - up)) or 1e-6
    mid = (up + low) / 2.0
    normal = np.array([-axis[1], axis[0]]) / math.sqrt(width2)
    y = float((p - mid) @ normal) / max(height, 0.15 * math.sqrt(width2))
    return x, y


class Camera:
    """Reads frames in its own thread and keeps only the latest one."""

    def __init__(self, index: int, width: int = 1280, height: int = 720):
        self.cap = cv2.VideoCapture(index, cv2.CAP_AVFOUNDATION)
        if not self.cap.isOpened():
            raise RuntimeError(
                f"Could not open webcam {index}. Check WEBCAM_INDEX and that this terminal app has "
                "Camera access (System Settings > Privacy & Security > Camera)."
            )
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self._lock = threading.Lock()
        self._frame: np.ndarray | None = None
        self._seq = 0
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="camera", daemon=True)
        self._thread.start()

    def _run(self) -> None:
        while not self._stop.is_set():
            ok, frame = self.cap.read()
            if not ok:
                time.sleep(0.01)
                continue
            with self._lock:
                self._frame = frame
                self._seq += 1

    def latest(self) -> tuple[int, np.ndarray | None]:
        with self._lock:
            return self._seq, self._frame

    def close(self) -> None:
        self._stop.set()
        self._thread.join(timeout=1.0)
        self.cap.release()


class GazeTracker:
    """Camera + FaceLandmarker in a background thread. Read `latest` or register a callback."""

    def __init__(self, camera_index: int | None = None, ema: float = 0.5, mirror: bool = True):
        if camera_index is None:
            camera_index = int(os.environ.get("WEBCAM_INDEX", "0") or 0)
        self.camera_index = camera_index
        self.ema = ema                      # weight of the newest frame (1.0 = no smoothing)
        self.mirror = mirror                # flip the image so it reads like a mirror on the dashboard
        options = vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(MODEL_PATH)),
            running_mode=vision.RunningMode.VIDEO,
            num_faces=1,
            output_face_blendshapes=True,
            output_facial_transformation_matrixes=True,
        )
        self.landmarker = vision.FaceLandmarker.create_from_options(options)
        self.camera = Camera(camera_index)
        self.latest: GazeSample | None = None
        self.latest_frame: np.ndarray | None = None   # BGR, for the dashboard only; never stored
        self._callbacks = []
        self._smoothed: np.ndarray | None = None
        self._last_ts_ms = 0
        self._times: list[float] = []
        self._stop = threading.Event()
        self.paused = False
        self._thread = threading.Thread(target=self._run, name="gaze", daemon=True)

    def start(self) -> "GazeTracker":
        self._thread.start()
        return self

    def on_sample(self, fn) -> None:
        self._callbacks.append(fn)

    def stop(self) -> None:
        self._stop.set()
        self._thread.join(timeout=2.0)
        self.camera.close()
        self.landmarker.close()

    def _run(self) -> None:
        last_seq = -1
        while not self._stop.is_set():
            if self.paused:
                time.sleep(0.05)
                continue
            seq, frame = self.camera.latest()
            if frame is None or seq == last_seq:
                time.sleep(0.002)
                continue
            last_seq = seq
            if self.mirror:
                frame = cv2.flip(frame, 1)
            sample = self._process(frame)
            self.latest = sample
            self.latest_frame = frame
            for fn in self._callbacks:
                try:
                    fn(sample)
                except Exception as e:  # a bad consumer must not stop the camera
                    print(f"[gaze] callback error: {e!r}")

    def _process(self, frame_bgr: np.ndarray) -> GazeSample:
        now = time.monotonic()
        ts_ms = max(int(now * 1000), self._last_ts_ms + 1)
        self._last_ts_ms = ts_ms
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        result = self.landmarker.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), ts_ms)

        self._times.append(now)
        self._times = [t for t in self._times if now - t <= 1.0]
        fps = float(len(self._times))

        if not result.face_landmarks:
            self._smoothed = None
            zeros = np.zeros(len(FEATURE_NAMES))
            return GazeSample(t=now, face=False, features=zeros, raw=zeros, fps=fps)

        h, w = frame_bgr.shape[:2]
        lms = result.face_landmarks[0]
        pts = np.array([(p.x * w, p.y * h) for p in lms], dtype=np.float64)
        shapes = {c.category_name: c.score for c in result.face_blendshapes[0]}
        yaw, pitch, roll = _euler_from_matrix(np.array(result.facial_transformation_matrixes[0]))

        xr, yr = _iris_in_eye(pts, IRIS_R, CORNERS_R, LIDS_R)
        xl, yl = _iris_in_eye(pts, IRIS_L, CORNERS_L, LIDS_L)
        raw = np.array(
            [shapes.get(k, 0.0) for k in LOOK_KEYS]
            + [xr, yr, xl, yl]
            + [yaw * HEAD_SCALE, pitch * HEAD_SCALE, roll * HEAD_SCALE]
        )
        if self._smoothed is None:
            self._smoothed = raw.copy()
        else:
            self._smoothed = self.ema * raw + (1.0 - self.ema) * self._smoothed

        return GazeSample(
            t=now, face=True, features=self._smoothed.copy(), raw=raw,
            blink_l=float(shapes.get("eyeBlinkLeft", 0.0)), blink_r=float(shapes.get("eyeBlinkRight", 0.0)),
            yaw_deg=yaw, pitch_deg=pitch, roll_deg=roll,
            eye_points=[(float(pts[i][0]), float(pts[i][1])) for i in EYE_DRAW_IDS],
            fps=fps,
        )


# ---------------------------------------------------------------- smoke test

def _fmt(sample: GazeSample) -> str:
    if not sample.face:
        return f"fps {sample.fps:4.1f}  no face"
    f = sample.as_dict()
    look = " ".join(f"{k.replace('eyeLook', '').replace('Left', 'L').replace('Right', 'R')}={f[k]:.2f}"
                    for k in LOOK_KEYS)
    return (f"fps {sample.fps:4.1f}  yaw {sample.yaw_deg:+6.1f}  pitch {sample.pitch_deg:+6.1f}  "
            f"blink {sample.blink:.2f}  {look}")


def _say(text: str) -> None:
    subprocess.Popen(["say", "-v", "Alva", text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main() -> None:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    ap = argparse.ArgumentParser()
    ap.add_argument("--camera", type=int, default=None)
    ap.add_argument("--seconds", type=float, default=15.0)
    ap.add_argument("--guided", action="store_true", help="say left/right/up/down and summarise each phase")
    args = ap.parse_args()

    tracker = GazeTracker(camera_index=args.camera).start()
    print(f"camera {tracker.camera_index}, model {MODEL_PATH.name}")
    try:
        if args.guided:
            phases = [("mitten", "Titta rakt fram"), ("vänster", "Titta åt vänster"),
                      ("höger", "Titta åt höger"), ("upp", "Titta upp"), ("ner", "Titta ner"),
                      ("mitten2", "Titta rakt fram igen")]
            rows = []
            time.sleep(1.5)
            for name, prompt in phases:
                _say(prompt)
                time.sleep(1.2)                 # speech + eye travel
                buf = []
                end = time.monotonic() + 2.0
                while time.monotonic() < end:
                    s = tracker.latest
                    if s is not None and s.face and (not buf or buf[-1].t != s.t):
                        buf.append(s)
                    time.sleep(0.01)
                if buf:
                    feats = np.mean([b.features for b in buf], axis=0)
                    yaw = np.mean([b.yaw_deg for b in buf]); pitch = np.mean([b.pitch_deg for b in buf])
                    rows.append((name, len(buf), yaw, pitch, feats))
                    print(f"{name:8s} n={len(buf):3d}  yaw {yaw:+6.1f} pitch {pitch:+6.1f}  " +
                          " ".join(f"{k}={v:.2f}" for k, v in zip(FEATURE_NAMES[:12], feats[:12])))
                else:
                    print(f"{name:8s} no face")
            _say("Klart")
            fps = tracker.latest.fps if tracker.latest else 0.0
            print(f"\nreal fps at the end: {fps:.1f}")
        else:
            end = time.monotonic() + args.seconds
            next_print = 0.0
            while time.monotonic() < end:
                s = tracker.latest
                if s is not None and time.monotonic() >= next_print:
                    print(_fmt(s), flush=True)
                    next_print = time.monotonic() + 0.5
                time.sleep(0.02)
    finally:
        tracker.stop()


if __name__ == "__main__":
    main()
