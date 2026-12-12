"""Per-person calibration and the gaze-to-target classifier (numpy only).

Calibration: for each target, prompt "Titta på <target>", record 2.5 s, drop the first 0.5 s.
Then 5 s of looking around freely gives samples for "somewhere else".

Classifier: standardise features, k-NN (k = 7) over the target samples. A frame is `none`
when its distance to the nearest target cluster is above a threshold learned from the
calibration spread, or when the free-look samples win the vote.

    .venv/bin/python -m app.calib --run            # calibrate in the terminal (voice on the laptop)
    .venv/bin/python -m app.calib --test 5         # look at each target 5 times in random order
"""

from __future__ import annotations

import argparse
import json
import random
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .gaze import FEATURE_NAMES, GazeSample, GazeTracker

ROOT = Path(__file__).resolve().parent.parent
CALIB_PATH = ROOT / "data" / "calib.json"
NONE = "none"

RECORD_S = 2.5
SETTLE_S = 0.5
FREE_S = 5.0
K = 7


@dataclass
class Prediction:
    target: str            # target id or "none"
    confidence: float      # 0..1, share of the k neighbours that agree, scaled by distance
    probs: dict            # target id -> probability (sums to <= 1; the rest is "none")
    distance: float        # standardised distance to the nearest target centroid


class GazeClassifier:
    def __init__(self, X: np.ndarray, y: list[str], free: np.ndarray | None = None, offset: np.ndarray | None = None):
        self.X_raw = np.asarray(X, dtype=np.float64)
        self.y = list(y)
        self.free_raw = np.asarray(free, dtype=np.float64) if free is not None and len(free) else np.zeros((0, X.shape[1]))
        self.offset = np.zeros(self.X_raw.shape[1]) if offset is None else np.asarray(offset, dtype=np.float64)
        self.targets = list(dict.fromkeys(self.y))
        self._fit()

    def _fit(self) -> None:
        self.mu = self.X_raw.mean(axis=0)
        self.sd = self.X_raw.std(axis=0) + 1e-3
        self.Xs = (self.X_raw - self.mu) / self.sd
        self.Fs = (self.free_raw - self.mu) / self.sd if len(self.free_raw) else self.free_raw
        ys = np.array(self.y)
        self.centroids = {t: self.Xs[ys == t].mean(axis=0) for t in self.targets}
        # threshold: a generous percentile of each sample's distance to its own centroid
        own = np.array([np.linalg.norm(x - self.centroids[t]) for x, t in zip(self.Xs, self.y)])
        self.threshold = float(np.percentile(own, 95) * 1.6) if len(own) else 3.0

    def _std(self, f: np.ndarray) -> np.ndarray:
        return (np.asarray(f, dtype=np.float64) + self.offset - self.mu) / self.sd

    def predict(self, features: np.ndarray) -> Prediction:
        z = self._std(features)
        cdist = {t: float(np.linalg.norm(z - c)) for t, c in self.centroids.items()}
        nearest_t = min(cdist, key=cdist.get)
        nearest_d = cdist[nearest_t]

        # k-NN over target samples plus free-look samples (labelled none)
        pool = self.Xs if not len(self.Fs) else np.vstack([self.Xs, self.Fs])
        labels = self.y + [NONE] * len(self.Fs)
        d = np.linalg.norm(pool - z, axis=1)
        idx = np.argsort(d)[:K]
        votes: dict[str, float] = {}
        for i in idx:
            w = 1.0 / (d[i] + 1e-3)
            votes[labels[i]] = votes.get(labels[i], 0.0) + w
        total = sum(votes.values()) or 1.0
        probs = {t: votes.get(t, 0.0) / total for t in self.targets}

        # far from every target: fade every probability towards "none"
        far = max(0.0, min(1.0, (nearest_d - self.threshold * 0.6) / (self.threshold * 0.4)))
        probs = {t: p * (1.0 - far) for t, p in probs.items()}
        best = max(probs, key=probs.get) if probs else NONE
        conf = probs.get(best, 0.0)
        if nearest_d > self.threshold or conf < 0.5:
            return Prediction(NONE, 1.0 - conf, probs, nearest_d)
        return Prediction(best, conf, probs, nearest_d)

    # ---- drift fix: look at one known target for 2 s, shift every feature by the difference ----
    def drift_fix(self, target: str, samples: np.ndarray) -> np.ndarray:
        ys = np.array(self.y)
        expected = self.X_raw[ys == target].mean(axis=0)
        got = np.asarray(samples, dtype=np.float64).mean(axis=0)
        self.offset = expected - got
        return self.offset

    # ---- persistence ----
    def to_json(self) -> dict:
        return {"features": FEATURE_NAMES, "X": self.X_raw.tolist(), "y": self.y,
                "free": self.free_raw.tolist(), "offset": self.offset.tolist(), "saved": time.time()}

    def save(self, path: Path = CALIB_PATH) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_json()))

    @classmethod
    def load(cls, path: Path = CALIB_PATH) -> "GazeClassifier":
        d = json.loads(path.read_text())
        if d.get("features") != FEATURE_NAMES:
            raise ValueError("calibration was made with other features: recalibrate")
        return cls(np.array(d["X"]), d["y"], np.array(d["free"]), np.array(d["offset"]))


# ---------------------------------------------------------------- recording

def record(tracker: GazeTracker, seconds: float, settle: float = 0.0) -> np.ndarray:
    """Collect smoothed feature vectors with a face for `seconds`, dropping the first `settle`."""
    out, last_t = [], None
    start = time.monotonic()
    end = start + seconds
    while time.monotonic() < end:
        s: GazeSample | None = tracker.latest
        if s is not None and s.face and s.t != last_t and s.t - start >= settle:
            out.append(s.features.copy())
            last_t = s.t
        time.sleep(0.005)
    return np.array(out)


def calibrate(tracker: GazeTracker, targets: list[dict], prompt) -> GazeClassifier:
    """targets: [{"id", "name_sv"}]. prompt(text) speaks or shows the instruction and returns when said."""
    X, y = [], []
    for t in targets:
        prompt(f"Titta på {t['name_sv']}")
        samples = record(tracker, RECORD_S, settle=SETTLE_S)
        print(f"  {t['id']:10s} {len(samples)} samples")
        X.extend(samples)
        y.extend([t["id"]] * len(samples))
    prompt("Titta runt fritt")
    free = record(tracker, FREE_S, settle=0.3)
    print(f"  {'(free)':10s} {len(free)} samples")
    prompt("Klart")
    return GazeClassifier(np.array(X), y, free)


def hit_test(tracker: GazeTracker, clf: GazeClassifier, targets: list[dict], prompt, reps: int = 5) -> float:
    """Look at each target `reps` times in random order; majority vote over 1.5 s after settling."""
    order = [t for t in targets for _ in range(reps)]
    random.shuffle(order)
    hits, per = 0, {t["id"]: [0, 0] for t in targets}
    for t in order:
        prompt(f"Titta på {t['name_sv']}")
        frames = record(tracker, 1.5, settle=0.6)
        preds = [clf.predict(f).target for f in frames]
        guess = max(set(preds), key=preds.count) if preds else NONE
        ok = guess == t["id"]
        hits += ok
        per[t["id"]][0] += ok
        per[t["id"]][1] += 1
        print(f"  {t['id']:10s} -> {guess:10s} {'ok' if ok else 'MISS'}")
    rate = hits / len(order)
    print("per target:", {k: f"{a}/{b}" for k, (a, b) in per.items()})
    print(f"hit rate {hits}/{len(order)} = {rate:.0%}")
    return rate


def load_targets() -> list[dict]:
    import yaml

    scene = ROOT / "data" / "scene.json"
    if scene.exists():
        return json.loads(scene.read_text())["targets"]
    return yaml.safe_load((ROOT / "targets.yaml").read_text())["targets"]


def say_prompt(text: str) -> None:
    subprocess.run(["say", "-v", "Alva", text])


def main() -> None:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true", help="calibrate and save")
    ap.add_argument("--test", type=int, default=0, help="hit test with N repetitions per target")
    ap.add_argument("--camera", type=int, default=None)
    args = ap.parse_args()

    targets = load_targets()
    tracker = GazeTracker(camera_index=args.camera).start()
    time.sleep(1.5)
    try:
        if args.run:
            t0 = time.monotonic()
            clf = calibrate(tracker, targets, say_prompt)
            clf.save()
            print(f"calibrated {len(targets)} targets in {time.monotonic() - t0:.1f} s, threshold {clf.threshold:.2f}")
        if args.test:
            clf = GazeClassifier.load()
            hit_test(tracker, clf, targets, say_prompt, reps=args.test)
    finally:
        tracker.stop()


if __name__ == "__main__":
    main()
