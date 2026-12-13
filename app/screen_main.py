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
from .intent import NONE, BlinkDetector, Rules
from .main import CONFIRM_TAIL, ROOT, Blick
from .phrases import TIMES, Phrases
from .scenecam import SceneCam
from .screengaze import DOTS, FIRST_SETTLE_S, RECORD_S, SETTLE_S, ScreenGaze

CAREGIVER = "person"
TILE = (0.84, 0.02, 0.99, 0.20)      # on-screen "PERSONAL" tile, top right (x0, y0, x1, y1)
SNAP = 0.12                           # gaze within this distance (screen units) of a box counts as on it
STICK = 1.6                           # the current target keeps hold until the gaze is this much further away
# Choice menu: after looking at an object, Claude's 3 choices plus "Avbryt" fill the screen as big tiles.
MENU_TILES = [(0.05, 0.22, 0.48, 0.55), (0.52, 0.22, 0.95, 0.55), (0.05, 0.59, 0.48, 0.92), (0.52, 0.59, 0.95, 0.92)]
MENU_DWELL_S = 1.2                    # look at a tile this long to pick it
MENU_CONFIRM_S = 6.0                  # then blink twice within this time, or the pick is dropped
MENU_TIMEOUT_S = 15.0                 # nothing picked: the menu closes
CANCEL = {"word": "AVBRYT", "label_sv": "Avbryt", "request_sv": "", "cancel": True}
# Fixed "ONT" tile, top left: pain needs no object and no Claude call (pain is about a quarter of what
# intubated patients try to say, and over a third of those attempts fail). Opens the same choice menu.
PAIN = "ont"
PAIN_TILE = (0.01, 0.07, 0.16, 0.25)
PAIN_PHRASE = {
    "id": PAIN, "word": "ONT", "name_sv": "smärtan", "question_sv": "Har du ont?", "request_sv": "Jag har ont.",
    "menu_sv": "Hur ont har du?", "source": "fast",
    "options": [
        {"word": "ONT LITE", "label_sv": "Lite ont", "request_sv": "Jag har lite ont."},
        {"word": "ONT MKT", "label_sv": "Mycket ont", "request_sv": "Jag har mycket ont. Kan någon komma?"},
        {"word": "ONT MAX", "label_sv": "Värsta", "request_sv": "Jag har värsta tänkbara smärta. Kom nu!"},
    ],
}


class PhraseMap(dict):
    """by_id for dynamic targets: any label maps to its Swedish phrase."""

    def __init__(self, phrases: Phrases):
        super().__init__()
        self.phrases = phrases

    def get(self, key, default=None):
        if key == PAIN:
            return PAIN_PHRASE
        return self.phrases.get(key) if key and key != NONE else default

    def __getitem__(self, key):
        return PAIN_PHRASE if key == PAIN else self.phrases.get(key)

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
        self.menu: dict | None = None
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
        done: set[tuple] = set()
        try:
            p = PAIN_PHRASE
            voice.pregenerate([p["menu_sv"]] + [x for o in p["options"] for x in (o["label_sv"] + "? Blinka två gånger.", o["request_sv"])])
        except Exception as e:
            print(f"[voice] {e!r}")
        while True:
            for tod in dict.fromkeys([self.phrases.tod, *TIMES]):      # the time of day in use first
                for d in list(self.scene.detections):
                    p = self.phrases.get(d["label"], tod)
                    key = (d["label"], tod, p["source"], p.get("tod"))
                    if key not in done:
                        done.add(key)
                        try:
                            lines = [p["question_sv"] + CONFIRM_TAIL, p["request_sv"], p.get("menu_sv", "")]
                            for o in p.get("options", []):
                                lines += [o["label_sv"] + "? Blinka två gånger.", o["request_sv"]]
                            voice.pregenerate([x for x in lines if x])
                        except Exception as e:
                            print(f"[voice] {e!r}")
            time.sleep(0.5)

    def set_time_of_day(self, tod: str | None) -> None:
        """Demo: pick morning, day, evening or night (None = the clock). The choices for each object follow."""
        self.phrases.set_tod(tod)
        t = self.phrases.tod
        self.note("time", f"Tid på dygnet: {TIMES[t][0]}" + (" (klockan)" if tod is None else ""))

    # ---- choice menu ----
    def handle(self, e: dict) -> None:
        if e["type"] == "ask" and e.get("target") not in (None, CAREGIVER):
            p = self.by_id.get(e["target"])
            if p.get("options"):
                self._open_menu(e["target"], p, e.get("signals", {}))
                return
        super().handle(e)

    def _open_menu(self, label: str, p: dict, signals: dict) -> None:
        self.engine.reset()
        opts = list(p["options"][:3]) + [CANCEL]
        self.menu = {"target": label, "title": p.get("menu_sv") or p["question_sv"], "opts": opts,
                     "since": time.monotonic(), "look": None, "look_since": 0.0, "sel": None, "sel_since": 0.0,
                     "blinks": [], "bd": BlinkDetector(self.rules)}
        self.intent_view.update(state="menu", target=label, progress=1.0, blinks=0)
        self.a.state("ASK", p["word"])
        self.note("ask", f"{p['word']}: välj med blicken ({', '.join(o['label_sv'] for o in opts[:3])}) {self._why(signals)}")
        self.a.say(self.menu["title"])

    def _close_menu(self, say: str | None = "Okej.") -> None:
        self.menu = None
        self.engine.reset()
        self.intent_view.update(state="watch", target=None, progress=0.0, blinks=0)
        self.a.state("IDLE")
        if say:
            self.a.say(say)

    def _menu_step(self, t: float, g, blink: float) -> None:
        m = self.menu
        if m is None:
            return
        look = None
        if g is not None:
            for i, (x0, y0, x1, y1) in enumerate(MENU_TILES[:len(m["opts"])]):
                if x0 - 0.03 <= g[0] <= x1 + 0.03 and y0 - 0.03 <= g[1] <= y1 + 0.03:
                    look = i
                    break
        if look != m["look"]:
            m["look"], m["look_since"] = look, t
        if m["sel"] is None and t - m["since"] > MENU_TIMEOUT_S:
            self.note("no", f"{m['target']}: inget valt")
            self._close_menu()
            return
        if look is not None and look != m["sel"] and t - m["look_since"] >= MENU_DWELL_S:
            o = m["opts"][look]
            if o.get("cancel"):
                self.note("no", f"{m['target']}: avbröt")
                self._close_menu()
                return
            m["sel"], m["sel_since"], m["blinks"] = look, t, []
            self.a.state("ASK", o["word"])
            self.a.say(o["label_sv"] + "? Blinka två gånger.")
        if m["sel"] is not None:
            if t - m["sel_since"] > MENU_CONFIRM_S:
                m["sel"] = None
                return
            if m["bd"].update(t, blink) and t - m["sel_since"] > 0.3:
                m["blinks"] = [b for b in m["blinks"] if t - b <= self.rules.double_blink_s] + [t]
                self.intent_view["blinks"] = len(m["blinks"])
                if len(m["blinks"]) >= 2:
                    o = m["opts"][m["sel"]]
                    target = {"id": m["target"], "word": o["word"], "request_sv": o["request_sv"]}
                    self.note("yes", f"{o['word']}: ja (dubbelblink)")
                    self.menu = None
                    self.engine.reset()
                    route = self.router.request(target)
                    self.intent_view.update(state="spoken" if route == "spoken" else "routed", target=m["target"])

    def on_sample(self, s) -> None:
        with self.lock:
            if self.menu is not None and not (self.paused or self.calibrating):
                g = self.sgaze.predict(s.features) if (self.sgaze is not None and s.face) else None
                self.gaze_pt = g
                self._update_snapshot(s, None)
                self._menu_step(s.t, g, s.blink)
                return
        super().on_sample(s)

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
        cands = [(CAREGIVER, TILE), (PAIN, PAIN_TILE)] + objs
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
        tod = self.phrases.tod
        snap["time_of_day"] = {"key": tod, "label": TIMES[tod][0], "auto": self.phrases.override is None,
                               "choices": [{"key": k, "label": v[0]} for k, v in TIMES.items()]}
        snap["screen"] = {
            "gaze": None if self.gaze_pt is None else [round(self.gaze_pt[0], 3), round(self.gaze_pt[1], 3)],
            "target": self.gaze_target,
            "calib_dot": self.calib_dot,
            "detections": dets,
            "scene_fps": self.scene.fps if self.scene else 0.0,
            "tile": TILE,
            "pain_tile": PAIN_TILE,
            "error": None if self.calib_err is None else round(self.calib_err, 3),
            "menu": self._menu_view(),
        }

    def _menu_view(self) -> dict | None:
        m = self.menu
        if m is None:
            return None
        now = time.monotonic()
        lp = 0.0
        if m["look"] is not None and m["look"] != m["sel"]:
            lp = min(1.0, (now - m["look_since"]) / MENU_DWELL_S)
        return {"title": m["title"], "target": m["target"],
                "options": [{"label": o["label_sv"], "word": o["word"], "cancel": bool(o.get("cancel"))} for o in m["opts"]],
                "tiles": MENU_TILES[:len(m["opts"])], "look": m["look"], "look_p": round(lp, 2), "sel": m["sel"],
                "blinks": len(m["blinks"])}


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
