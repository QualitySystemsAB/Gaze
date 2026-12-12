"""Gaze on the screen: a 9-dot calibration maps the face features to a point (x, y) in 0..1 screen
coordinates with ridge regression (numpy). Saved to data/screen_calib.json.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

from .gaze import FEATURE_NAMES

ROOT = Path(__file__).resolve().parent.parent
SCREEN_CALIB = ROOT / "data" / "screen_calib.json"

# 3x3 outer grid plus 4 inner dots, centre first so the eyes start in a natural place
DOTS = [(0.5, 0.5), (0.1, 0.1), (0.5, 0.1), (0.9, 0.1), (0.7, 0.3), (0.3, 0.3), (0.1, 0.5), (0.3, 0.7),
        (0.7, 0.7), (0.9, 0.5), (0.9, 0.9), (0.5, 0.9), (0.1, 0.9)]
SETTLE_S = 0.9
RECORD_S = 1.1
QUAD: list[int] = []               # squared terms overfit with 13 dots: a plain linear model generalises better
ALPHAS = (3.0, 10.0, 30.0, 100.0)  # ridge strengths tried; the best on held-out dots wins
FIRST_SETTLE_S = 2.0               # the first dot gets longer: the eyes have to find the screen


def _expand(z: np.ndarray) -> np.ndarray:
    z = np.atleast_2d(z)
    return np.hstack([z, z[:, QUAD] ** 2, np.ones((len(z), 1))])


class ScreenGaze:
    def __init__(self, X: np.ndarray, Y: np.ndarray, bias: np.ndarray | None = None, alpha: float = 30.0):
        self.X = np.asarray(X, dtype=np.float64)
        self.Y = np.asarray(Y, dtype=np.float64)
        self.bias = np.zeros(2) if bias is None else np.asarray(bias, dtype=np.float64)
        self.alpha = alpha
        self.mu = self.X.mean(0)
        self.sd = self.X.std(0) + 1e-3
        A = _expand((self.X - self.mu) / self.sd)
        reg = alpha * np.eye(A.shape[1])
        reg[-1, -1] = 0.0
        self.W = np.linalg.solve(A.T @ A + reg, A.T @ self.Y)
        self._smooth: np.ndarray | None = None
        resid = A @ self.W - self.Y
        self.train_err = float(np.sqrt((resid ** 2).sum(1)).mean())   # mean error in screen units

    def holdout_err(self) -> float:
        """Mean error on each dot when the model is fitted without that dot (honest, unlike train_err)."""
        dots = np.unique(self.Y.round(4), axis=0)
        errs = []
        for t in dots:
            m = np.abs(self.Y - t).sum(1) < 1e-6
            if m.all() or not m.any():
                continue
            g = ScreenGaze(self.X[~m], self.Y[~m], alpha=self.alpha)
            p = np.mean([g.raw(x) for x in self.X[m]], axis=0)
            errs.append(float(np.linalg.norm(p - t)))
        return float(np.mean(errs)) if errs else float("nan")

    @staticmethod
    def _dot_errors(X: np.ndarray, Y: np.ndarray, alpha: float) -> dict:
        out = {}
        for t in np.unique(Y.round(4), axis=0):
            m = np.abs(Y - t).sum(1) < 1e-6
            if m.all() or not m.any():
                continue
            g = ScreenGaze(X[~m], Y[~m], alpha=alpha)
            p = np.mean([g.raw(x) for x in X[m]], axis=0)
            out[tuple(t)] = float(np.linalg.norm(p - t))
        return out

    @classmethod
    def fit_best(cls, X: np.ndarray, Y: np.ndarray) -> tuple["ScreenGaze", float, list]:
        """Pick the ridge strength by held-out dots, drop up to 2 dots the eyes clearly missed, refit.
        Returns (model, held-out error, dropped dots)."""
        X, Y = np.asarray(X, float), np.asarray(Y, float)
        best = min(ALPHAS, key=lambda a: np.mean(list(cls._dot_errors(X, Y, a).values())))
        errs = cls._dot_errors(X, Y, best)
        med = float(np.median(list(errs.values())))
        bad = sorted((e, t) for t, e in errs.items() if e > max(0.15, 2 * med))[::-1][:2]
        dropped = [t for _, t in bad]
        keep = np.ones(len(Y), bool)
        for t in dropped:
            keep &= ~(np.abs(Y - np.array(t)).sum(1) < 1e-6)
        X, Y = X[keep], Y[keep]
        err = float(np.mean(list(cls._dot_errors(X, Y, best).values())))
        return cls(X, Y, alpha=best), err, dropped

    def raw(self, f: np.ndarray) -> np.ndarray:
        return (_expand((np.asarray(f) - self.mu) / self.sd) @ self.W)[0] + self.bias

    def predict(self, f: np.ndarray, ema: float = 0.25) -> tuple[float, float]:
        p = np.clip(self.raw(f), -0.05, 1.05)
        self._smooth = p if self._smooth is None else ema * p + (1 - ema) * self._smooth
        return float(self._smooth[0]), float(self._smooth[1])

    def recenter(self, samples: np.ndarray, target=(0.5, 0.5)) -> None:
        """Drift fix: look at the centre dot; shift every prediction by the difference."""
        self.bias = np.zeros(2)
        got = np.mean([self.raw(s) for s in samples], axis=0)
        self.bias = np.asarray(target) - got

    def save(self, path: Path = SCREEN_CALIB) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"features": FEATURE_NAMES, "X": self.X.tolist(), "Y": self.Y.tolist(),
                                    "bias": self.bias.tolist(), "alpha": self.alpha, "saved": time.time()}))

    @classmethod
    def load(cls, path: Path = SCREEN_CALIB) -> "ScreenGaze | None":
        if not path.exists():
            return None
        d = json.loads(path.read_text())
        if d.get("features") != FEATURE_NAMES:
            return None
        return cls(np.array(d["X"]), np.array(d["Y"]), np.array(d["bias"]), alpha=d.get("alpha", 30.0))
