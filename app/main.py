"""Blick: starts everything. Camera + gaze, classifier, intent, board A (+ pager on USB if present),
router, and the dashboard on http://127.0.0.1:8000

    .venv/bin/python -m app.main            # add --strict for the stricter ask rules
"""

from __future__ import annotations

import argparse
import os
import threading
import time
from collections import deque
from pathlib import Path

from dotenv import load_dotenv

from . import voice
from .board import BoardLink
from .calib import CALIB_PATH, GazeClassifier, calibrate, load_targets, record
from .gaze import GazeTracker
from .intent import NONE, IntentEngine, Learner, Rules, load_log
from .router import Router

ROOT = Path(__file__).resolve().parent.parent
CONFIRM_TAIL = " Blinka två gånger för ja."


def question_for(t: dict) -> str:
    return (t.get("question_sv") or f"Vill du ha {t['name_sv']}?") + CONFIRM_TAIL


BEDSIDE_MAC = os.environ.get("BEDSIDE_MAC", "44:1B:F6:77:A7:7C").upper()
PAGER_MAC = os.environ.get("PAGER_MAC", "44:1B:F6:77:76:FC").upper()


class Blick:
    def __init__(self, strict: bool = False, camera_index: int | None = None):
        load_dotenv(ROOT / ".env")
        self.person = os.environ.get("PERSON", "anna")
        self.targets = load_targets()
        self.by_id = {t["id"]: t for t in self.targets}
        self.learner = Learner()
        self.learner.fit(load_log(self.person))
        self.rules = Rules.strict() if strict else Rules()
        self.engine = IntentEngine(self.rules, self.person, self.learner)
        self.clf = GazeClassifier.load() if CALIB_PATH.exists() else None
        self.a = BoardLink("A", os.environ.get("BOARD_A_PORT"), on_event=self.on_board_event)
        bport = os.environ.get("BOARD_B_PORT")
        self.b = BoardLink("B", bport, on_event=self.on_board_event) if bport else None
        self.router = Router(self.a, self.b, notify=self.note)
        self.tracker = GazeTracker(camera_index=camera_index)
        self.lock = threading.RLock()
        self.log: deque = deque(maxlen=40)
        self.paused = False
        self.calibrating = False
        self._qdone = False
        self.intent_view = {"state": "watch", "target": None, "progress": 0.0, "blinks": 0}
        self.snapshot: dict = {}

    # ---------------------------------------------------------------- lifecycle
    def start(self) -> "Blick":
        self.a.start()
        if self.b is not None:
            self.b.start()
            self.a.call("whoami")        # the replies tell us if the USB ports are swapped
            self.b.call("whoami")
        phrases = [question_for(t) for t in self.targets if t["id"] != self.rules.caregiver_id]
        phrases += [t["request_sv"] for t in self.targets] + ["Okej.", "Hjälp kommer."]
        phrases += [f"Titta på {t['name_sv']}" for t in self.targets] + ["Titta runt fritt", "Klart"]
        threading.Thread(target=voice.pregenerate, args=(phrases,), daemon=True).start()
        self.tracker.on_sample(self.on_sample)
        self.tracker.start()
        threading.Thread(target=self._ticker, daemon=True).start()
        self.note("start", "Blick startad" + ("" if self.clf else ": kalibrera först"))
        if self.a.online:
            self.a.state("IDLE")
        return self

    def _ticker(self) -> None:
        while True:
            with self.lock:
                self.router.tick()
            time.sleep(0.1)

    def note(self, kind: str, text: str) -> None:
        self.log.appendleft({"t": time.strftime("%H:%M:%S"), "kind": kind, "text": text})
        print(f"[{kind}] {text}")

    # ---------------------------------------------------------------- per frame
    def locate(self, s):
        """Which target the person looks at in this frame: (target id or NONE, classifier prediction)."""
        pred = self.clf.predict(s.features) if (self.clf is not None and s.face) else None
        return (pred.target if pred else NONE), pred

    def ready(self) -> bool:
        return self.clf is not None

    def on_sample(self, s) -> None:
        with self.lock:
            target, pred = self.locate(s)
            self._update_snapshot(s, pred)
            if self.paused or self.calibrating or not self.ready():
                return
            if self._qdone:
                self._qdone = False
                self.engine.question_done(s.t)
            if self.router.busy and self.engine.state == "watch":
                return
            if self.intent_view["state"] in ("yes", "routed", "spoken", "coming"):
                # the request is finished (spoken, answered or done at the bed): back to watching
                self.intent_view.update(state="watch", target=None, progress=0.0)
                self.a.state("IDLE")
            for e in self.engine.update(s.t, target, s.blink):
                self.handle(e)

    def handle(self, e: dict) -> None:
        kind = e["type"]
        t = self.by_id.get(e.get("target") or "", {})
        word = t.get("word", "")
        iv = self.intent_view
        if kind == "focus":
            iv.update(state="focus", target=e["target"], progress=e["progress"])
            self.a.state("FOCUS", word, int(round(e["progress"] * 9)))
        elif kind == "idle":
            iv.update(state="watch", target=None, progress=0.0)
            self.a.state("IDLE")
        elif kind == "ask":
            iv.update(state="ask", target=e["target"], progress=1.0, blinks=0)
            self.a.state("ASK", word)
            self.note("ask", f"{word}? {self._why(e['signals'])}")
            self.a.say(question_for(t), done=self._question_said)
        elif kind == "blink":
            iv["blinks"] = e["n"]
        elif kind == "yes":
            iv.update(state="yes", target=e["target"], progress=1.0)
            self.note("yes", f"{word}: ja (dubbelblink)")
            route = self.router.request(t)
            iv.update(state="spoken" if route == "spoken" else "routed")
        elif kind == "no":
            iv.update(state="watch", target=None, progress=0.0)
            self.note("no", f"{word}: inget svar, frågar inte igen på en stund")
            self.a.state("IDLE")
            self.a.say("Okej.")

    def _question_said(self, ok: bool) -> None:
        self._qdone = True
        if self.intent_view["state"] == "ask":
            self.intent_view["state"] = "confirm"

    @staticmethod
    def _why(sig: dict) -> str:
        parts = []
        if sig.get("pattern"):
            parts.append("blick på personal och tillbaka")
        if sig.get("dwell_s", 0) >= 1.5:
            parts.append(f"tittade {sig['dwell_s']:.1f} s")
        if sig.get("returns", 0) >= 3:
            parts.append(f"{sig['returns']} återkomster")
        return "(" + ", ".join(parts) + ")" if parts else ""

    # ---------------------------------------------------------------- boards
    def on_board_event(self, name: str, key: str, value) -> None:
        with self.lock:
            if key == "mac":
                print(f"[{name}] mac {value}")
                if (name == "B" and str(value).upper() == BEDSIDE_MAC) or (name == "A" and str(value).upper() == PAGER_MAC):
                    self._swap_boards()
                return
            if key == "bedside_min_distance" and name == "B":
                self._swap_boards()           # only the bedside unit has the distance sensor
            if key == "bedside_min_distance":
                self.router.on_distance(int(value))
            elif key == "staff_coming":
                if self.router.active is not None:
                    self.router.on_staff_coming()
                    self.intent_view.update(state="coming")
            elif key == "care_done":
                self.router.on_care_done()
                self.engine.reset()
                self.intent_view.update(state="watch", target=None, progress=0.0)
            elif key == "care_pause":
                self.set_paused(bool(int(value)), from_board=True)
            elif key == "page_failed":
                self.note("error", "Personsökaren svarade inte (10 försök)")

    def _swap_boards(self) -> None:
        """The USB ports came up the other way round: A must be the bedside unit (the patient's speaker)."""
        if self.b is None:
            return
        self.a, self.b = self.b, self.a
        self.a.name, self.b.name = "A", "B"
        self.router.a, self.router.b = self.a, self.b
        self.note("boards", "A och B var omkastade (USB-portarna), bytte: sängenheten talar nu")

    def set_paused(self, paused: bool, from_board: bool = False) -> None:
        with self.lock:
            self.paused = paused
            self.tracker.paused = paused
            self.engine.reset()
            self.router.cancel()
            self.a.flush_speech()
            if not from_board:
                self.a.state("PAUSE" if paused else "IDLE")
            self.intent_view.update(state="paused" if paused else "watch", target=None, progress=0.0)
            self.note("pause", "Blick pausad" if paused else "Blick igång igen")

    # ---------------------------------------------------------------- calibration
    def _prompt(self, text: str) -> None:
        done = threading.Event()
        if self.a.online:
            self.a.say(text, done=lambda ok: done.set())
            done.wait(8.0)
        else:
            voice.play_on_laptop(text)

    def run_calibration(self) -> None:
        with self.lock:
            if self.calibrating:
                return
            self.calibrating = True
            self.engine.reset()
        self.note("calib", "Kalibrering startar")
        try:
            clf = calibrate(self.tracker, self.targets, self._prompt)
            clf.save()
            with self.lock:
                self.clf = clf
            self.note("calib", f"Kalibrerad: {len(self.targets)} mål")
        finally:
            with self.lock:
                self.calibrating = False
            self.a.state("IDLE")

    def run_drift_fix(self, target_id: str | None = None) -> None:
        if self.clf is None:
            return
        tid = target_id or self.targets[0]["id"]
        with self.lock:
            self.calibrating = True
        try:
            self._prompt(f"Titta på {self.by_id[tid]['name_sv']}")
            samples = record(self.tracker, 2.0, settle=0.4)
            if len(samples):
                self.clf.drift_fix(tid, samples)
                self.clf.save()
                self.note("calib", f"Driftfix mot {self.by_id[tid]['word']}")
        finally:
            with self.lock:
                self.calibrating = False

    def test_request(self, target_id: str) -> None:
        """Rehearsal button: route a request without gaze (as if a double blink said yes)."""
        with self.lock:
            t = self.by_id[target_id]
            self.note("test", f"Testförfrågan {t['word']}")
            self.router.request(t)

    # ---------------------------------------------------------------- dashboard state
    def _update_snapshot(self, s, pred) -> None:
        r = self.router
        self.snapshot = {
            "fps": round(s.fps, 1), "face": s.face, "calibrated": self.clf is not None,
            "paused": self.paused, "calibrating": self.calibrating,
            "gaze": {"target": pred.target if pred else NONE,
                     "confidence": round(pred.confidence, 2) if pred else 0.0,
                     "probs": {k: round(v, 3) for k, v in (pred.probs if pred else {}).items()}},
            "blink": round(s.blink, 2),
            "intent": dict(self.intent_view),
            "presence": {"mm": r.distance_mm, "present": r.present},
            "request": None if r.active is None else {
                "word": r.active["word"], "waiting_s": round(time.monotonic() - r.active["since"], 1),
                "escalated": r.active["escalated"]},
            "boards": {"a": self.a.online, "b": bool(self.b and self.b.online)},
            "learned": {"n": self.learner.n, "strongest": self.learner.strongest(),
                        "demo": any(row.get("demo") for row in load_log_cached(self.person))},
            "log": list(self.log)[:14],
            "targets": [{k: t.get(k) for k in ("id", "word", "name_sv", "position_hint")} for t in self.targets],
            "caregiver_id": self.rules.caregiver_id,
            "rules": "strict" if self.rules.returns_n > 10 else "normal",
        }


_log_cache: dict = {"t": 0.0, "rows": []}


def load_log_cached(person: str) -> list:
    if time.monotonic() - _log_cache["t"] > 5.0:
        _log_cache["rows"] = load_log(person)
        _log_cache["t"] = time.monotonic()
    return _log_cache["rows"]


def main() -> None:
    import uvicorn

    from .server import create_app

    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()
    blick = Blick(strict=args.strict).start()
    uvicorn.run(create_app(blick), host="127.0.0.1", port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
