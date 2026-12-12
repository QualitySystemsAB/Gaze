"""Looking is not asking: fixations, ask rules, double-blink confirm, per-person learning.

The engine is a pure state machine fed one frame at a time, so it can be tested offline:
    engine.update(t, target_id_or_none, blink_score) -> list of events

Events (dicts with "type"):
    focus     {"target", "progress" 0..1}        grid fills while someone dwells
    ask       {"target", "signals"}               say "Vill du ha X? Blinka två gånger."
    blink     {"n"}                               a blink was seen during the confirm window
    yes       {"target", "signals"}
    no        {"target", "signals"}               timeout: "Okej."
    idle      {}

Acceptance test with the camera (needs data/calib.json):
    .venv/bin/python -m app.intent --lookaround 60
"""

from __future__ import annotations

import argparse
import json
import math
import random
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PEOPLE = ROOT / "data" / "people"
NONE = "none"


@dataclass
class Rules:
    fixation_s: float = 0.30          # same target this long = a fixation
    gap_s: float = 0.20               # a short dropout (blink, noise) does not break a fixation
    window_s: float = 10.0
    dwell_s: float = 2.0              # rule 1
    returns_n: int = 3                # rule 2
    returns_window_s: float = 6.0
    returns_total_s: float = 1.5
    strong_fix_s: float = 0.5         # returns and pattern only count looks at least this long
    pattern_window_s: float = 4.0     # rule 3: X, caregiver, X
    confirm_window_s: float = 5.0
    confirm_ignore_s: float = 0.30
    blink_on: float = 0.50
    blink_off: float = 0.35
    blink_min_s: float = 0.08
    blink_max_s: float = 0.50
    double_blink_s: float = 1.2
    cooldown_s: float = 5.0
    caregiver_id: str = "caregiver"

    @classmethod
    def strict(cls) -> "Rules":
        """Fallback when the look-around test has false triggers: longer dwell, no returns rule."""
        return cls(dwell_s=2.5, returns_n=99)


@dataclass
class Fixation:
    target: str
    start: float
    end: float

    @property
    def dur(self) -> float:
        return self.end - self.start


class BlinkDetector:
    def __init__(self, r: Rules):
        self.r = r
        self.closed_at: float | None = None

    def update(self, t: float, score: float) -> bool:
        """True on the frame a valid blink ends."""
        if self.closed_at is None:
            if score >= self.r.blink_on:
                self.closed_at = t
            return False
        if score <= self.r.blink_off:
            d = t - self.closed_at
            self.closed_at = None
            return self.r.blink_min_s <= d <= self.r.blink_max_s
        return False


class Learner:
    """Logistic regression per person on the signals of past asks (yes = 1, no/timeout = 0)."""

    FEATURES = ["dwell_s", "returns", "total_s", "pattern", "hour_sin", "hour_cos"]
    LABELS_SV = {"dwell_s": "lång blick", "returns": "återkommande blickar", "total_s": "total blicktid",
                 "pattern": "blick på dig och tillbaka", "hour_sin": "tid på dygnet", "hour_cos": "tid på dygnet"}

    def __init__(self):
        self.w: np.ndarray | None = None
        self.mu = self.sd = None
        self.n = 0

    @staticmethod
    def vec(signals: dict) -> np.ndarray:
        h = signals.get("hour", 12.0)
        return np.array([signals.get("dwell_s", 0.0), signals.get("returns", 0), signals.get("total_s", 0.0),
                         1.0 if signals.get("pattern") else 0.0,
                         math.sin(2 * math.pi * h / 24), math.cos(2 * math.pi * h / 24)], dtype=np.float64)

    def fit(self, rows: list[dict]) -> bool:
        rows = [r for r in rows if r.get("outcome") in ("yes", "no", "timeout")]
        self.n = len(rows)
        if self.n < 10:
            self.w = None
            return False
        X = np.array([self.vec(r["signals"]) for r in rows])
        y = np.array([1.0 if r["outcome"] == "yes" else 0.0 for r in rows])
        self.mu, self.sd = X.mean(0), X.std(0) + 1e-6
        Z = np.hstack([(X - self.mu) / self.sd, np.ones((len(X), 1))])
        w = np.zeros(Z.shape[1])
        for _ in range(800):                       # plain gradient descent with a little L2
            p = 1 / (1 + np.exp(-Z @ w))
            w -= 0.3 * (Z.T @ (p - y) / len(y) + 0.01 * np.r_[w[:-1], 0])
        self.w = w
        return True

    def p_yes(self, signals: dict) -> float | None:
        if self.w is None:
            return None
        z = np.r_[(self.vec(signals) - self.mu) / self.sd, 1.0]
        return float(1 / (1 + np.exp(-z @ self.w)))

    def strongest(self, k: int = 3) -> list[dict]:
        if self.w is None:
            return []
        out = {}
        for name, w in zip(self.FEATURES, self.w[:-1]):
            label = self.LABELS_SV[name]
            out[label] = out.get(label, 0.0) + abs(float(w))
        top = sorted(out.items(), key=lambda kv: -kv[1])[:k]
        return [{"signal": s, "weight": round(v, 2)} for s, v in top]


class IntentEngine:
    def __init__(self, rules: Rules | None = None, person: str = "anna", learner: Learner | None = None):
        self.r = rules or Rules()
        self.person = person
        self.learner = learner or Learner()
        self.blinks = BlinkDetector(self.r)
        self.reset()

    def reset(self) -> None:
        self.state = "watch"               # watch | ask | confirm
        self.fixations: list[Fixation] = []
        self.cur: str = NONE               # target of the current run of frames
        self.cur_start = 0.0
        self.cur_last = 0.0                # last frame that saw `cur`
        self.ask_target: str | None = None
        self.ask_signals: dict = {}
        self.confirm_from = 0.0
        self.blink_times: list[float] = []
        self.cooldown: dict[str, float] = {}
        self.last_progress: tuple[str, int] | None = None

    # ---- signals for one target, from the fixation history ----
    def signals(self, t: float, target: str) -> dict:
        r = self.r
        fx = [f for f in self.fixations if f.end >= t - r.window_s]
        live = self.cur == target and (t - self.cur_start) >= r.fixation_s
        dwell = (t - self.cur_start) if self.cur == target else 0.0
        recent = [f for f in fx if f.target == target and f.end >= t - r.returns_window_s
                  and f.dur >= r.strong_fix_s]
        returns = len(recent) + (1 if live and dwell >= r.strong_fix_s else 0)
        total = sum(f.dur for f in recent) + (dwell if live else 0.0)
        pattern = False
        seq = [f for f in fx if f.end >= t - r.pattern_window_s]
        if live:
            seq = seq + [Fixation(target, self.cur_start, t)]
        for i in range(len(seq) - 2):
            a, b, c = seq[i], seq[i + 1], seq[i + 2]
            if a.target == target and b.target == r.caregiver_id and c.target == target \
                    and a.dur >= r.strong_fix_s and c.dur >= r.strong_fix_s \
                    and c.end - a.start <= r.pattern_window_s + c.dur:
                pattern = True
        lt = time.localtime()
        return {"dwell_s": round(dwell, 2), "returns": returns, "total_s": round(total, 2),
                "pattern": pattern, "hour": lt.tm_hour + lt.tm_min / 60}

    def _rule_progress(self, s: dict) -> float:
        r = self.r
        dwell = s["dwell_s"] / r.dwell_s
        rets = min(s["returns"] / r.returns_n, s["total_s"] / r.returns_total_s)
        return max(dwell, rets, 1.0 if s["pattern"] else 0.0)

    def _should_ask(self, s: dict) -> bool:
        if self._rule_progress(s) >= 1.0:
            p = self.learner.p_yes(s)
            return p is None or p >= 0.2           # learned: veto asks this person almost always says no to
        p = self.learner.p_yes(s)
        # learned: allow an earlier ask when this person's pattern is strong
        return p is not None and p >= 0.85 and self._rule_progress(s) >= 0.6

    # ---- per frame ----
    def update(self, t: float, target: str, blink: float = 0.0) -> list[dict]:
        ev: list[dict] = []
        if self.state == "watch":
            self._track(t, target)
            cand = self.cur if self.cur not in (NONE, self.r.caregiver_id) else None
            if cand and t >= self.cooldown.get(cand, 0.0) and (t - self.cur_start) >= self.r.fixation_s:
                s = self.signals(t, cand)
                if self._should_ask(s):
                    self.state = "ask"
                    self.ask_target, self.ask_signals = cand, s
                    self.last_progress = None
                    ev.append({"type": "ask", "target": cand, "signals": s})
                    return ev
                prog = min(0.99, self._rule_progress(s))
                key = (cand, int(prog * 9))
                if key != self.last_progress:
                    self.last_progress = key
                    ev.append({"type": "focus", "target": cand, "progress": round(prog, 2)})
            elif self.last_progress is not None:
                self.last_progress = None
                ev.append({"type": "idle"})
        elif self.state == "confirm":
            if t >= self.confirm_from and self.blinks.update(t, blink):
                self.blink_times = [b for b in self.blink_times if t - b <= self.r.double_blink_s] + [t]
                ev.append({"type": "blink", "n": len(self.blink_times)})
                if len(self.blink_times) >= 2:
                    ev.append(self._finish(t, "yes"))
            elif t >= self.confirm_from + self.r.confirm_window_s:
                ev.append(self._finish(t, "timeout"))
        return ev

    def question_done(self, t: float) -> None:
        """Call when the question has been spoken: the confirm window starts."""
        if self.state == "ask":
            self.state = "confirm"
            self.confirm_from = t + self.r.confirm_ignore_s
            self.blink_times = []
            self.blinks.closed_at = None

    def cancel(self) -> None:
        self.reset()

    def _finish(self, t: float, outcome: str) -> dict:
        target, sig = self.ask_target, self.ask_signals
        if outcome != "yes":
            self.cooldown[target] = t + self.r.cooldown_s
        self.log(target, sig, outcome)
        cooldown = self.cooldown
        self.reset()
        self.cooldown = cooldown
        self.cur_start = t
        return {"type": "yes" if outcome == "yes" else "no", "target": target, "signals": sig, "outcome": outcome}

    def _track(self, t: float, target: str) -> None:
        r = self.r
        if target == self.cur:
            self.cur_last = t
            return
        if target == NONE and t - self.cur_last <= r.gap_s:
            return                                   # short dropout: keep the run alive
        # the current run ended
        if self.cur != NONE and self.cur_last - self.cur_start >= r.fixation_s:
            self.fixations.append(Fixation(self.cur, self.cur_start, self.cur_last))
            self.fixations = [f for f in self.fixations if f.end >= t - r.window_s]
        self.cur, self.cur_start, self.cur_last = target, t, t

    # ---- learning log ----
    def log(self, target: str, signals: dict, outcome: str, demo: bool = False) -> None:
        PEOPLE.mkdir(parents=True, exist_ok=True)
        row = {"ts": time.time(), "person": self.person, "target": target, "signals": signals,
               "outcome": outcome, "demo": demo}
        with (PEOPLE / f"{self.person}.jsonl").open("a") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        self.learner.fit(load_log(self.person))


def load_log(person: str) -> list[dict]:
    p = PEOPLE / f"{person}.jsonl"
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]


def seed_demodata(person: str = "anna", days: int = 14, seed: int = 7) -> int:
    """About two weeks of plausible history, every row marked demo: true. Returns rows written."""
    rng = random.Random(seed)
    targets = {"vatten": (10, 20), "filt": (6, 23), "toalett": (7, 21), "telefon": (16, 20)}
    now = time.time()
    rows = []
    for d in range(days, 0, -1):
        for _ in range(rng.randint(5, 9)):
            tgt = rng.choice(list(targets))
            lo, hi = targets[tgt]
            hour = rng.uniform(lo, hi) if rng.random() < 0.7 else rng.uniform(7, 22)
            pattern = rng.random() < 0.45
            dwell = rng.uniform(1.0, 3.5)
            returns = rng.randint(1, 5)
            total = min(dwell + rng.uniform(0, 2.5), 6.0)
            # Anna: the look-at-you-and-back pattern almost always means yes; long single dwells less so
            logit = -1.2 + 2.6 * pattern + 0.5 * (returns - 2) + 0.4 * (dwell - 2.0)
            yes = rng.random() < 1 / (1 + math.exp(-logit))
            outcome = "yes" if yes else rng.choice(["no", "timeout"])
            ts = now - d * 86400 + (hour - 12) * 3600
            rows.append({"ts": ts, "person": person, "target": tgt, "outcome": outcome, "demo": True,
                         "signals": {"dwell_s": round(dwell, 2), "returns": returns, "total_s": round(total, 2),
                                     "pattern": pattern, "hour": round(hour, 2)}})
    PEOPLE.mkdir(parents=True, exist_ok=True)
    real = [r for r in load_log(person) if not r.get("demo")]
    with (PEOPLE / f"{person}.jsonl").open("w") as f:
        for r in sorted(rows + real, key=lambda r: r["ts"]):
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return len(rows)


# ---------------------------------------------------------------- tests

def simulate(seq: list[tuple[float, str]], blinks: list[float] = (), fps: float = 30.0,
             rules: Rules | None = None, question_s: float = 1.5) -> list[dict]:
    """seq: [(seconds, target)] segments. blinks: times (s) of 150 ms blinks. Returns events with t."""
    eng = IntentEngine(rules, learner=Learner())
    eng.log = lambda *a, **k: None                    # do not write the real log in tests
    out, t, pending_q = [], 0.0, None
    timeline = []
    for dur, tgt in seq:
        timeline.append((t, t + dur, tgt))
        t += dur
    end, t, dt = t, 0.0, 1.0 / fps
    while t < end:
        tgt = next(g for a, b, g in timeline if a <= t < b)
        bl = 0.9 if any(b <= t < b + 0.15 for b in blinks) else 0.05
        if pending_q is not None and t >= pending_q:
            eng.question_done(t)
            pending_q = None
        for e in eng.update(t, tgt, bl):
            e["t"] = round(t, 2)
            out.append(e)
            if e["type"] == "ask":
                pending_q = t + question_s
        t += dt
    return out


def self_test() -> None:
    def kinds(evs):
        return [(e["t"], e["type"], e.get("target")) for e in evs if e["type"] not in ("focus", "idle", "blink")]

    # 1. glancing around: short looks everywhere, nothing should trigger
    rng = random.Random(1)
    seq, opts = [], ["vatten", "filt", "toalett", "telefon", NONE, NONE, "caregiver"]
    for _ in range(80):
        seq.append((rng.uniform(0.2, 1.1), rng.choice(opts)))
    print("glance around   :", kinds(simulate(seq)) or "no triggers")
    # 2. dwell 2.3 s on the glass, then double blink after the question
    print("dwell + 2 blinks:", kinds(simulate([(1, NONE), (2.3, "vatten"), (5, NONE)], blinks=[5.3, 5.8])))
    # 3. eye-pointing: glass, caregiver, glass (each under the dwell rule)
    print("eye-pointing    :", kinds(simulate([(1, NONE), (0.8, "vatten"), (0.6, "caregiver"), (0.8, "vatten"), (6, NONE)])))
    # 4. dwell but no blink: timeout, then cooldown stops an immediate re-ask
    print("dwell, no blink :", kinds(simulate([(1, NONE), (2.3, "vatten"), (6, NONE), (2.3, "vatten"), (1, NONE)])))
    # 5. single blink is not a yes
    print("single blink    :", kinds(simulate([(1, NONE), (2.3, "vatten"), (6, NONE)], blinks=[5.3])))


def lookaround(seconds: float, strict: bool = False) -> None:
    from dotenv import load_dotenv

    from .calib import GazeClassifier
    from .gaze import GazeTracker

    load_dotenv(ROOT / ".env")
    clf = GazeClassifier.load()
    tracker = GazeTracker().start()
    eng = IntentEngine(Rules.strict() if strict else Rules(), learner=Learner())
    eng.log = lambda *a, **k: None
    triggers = []
    import subprocess
    subprocess.run(["say", "-v", "Alva", f"Titta runt naturligt i {int(seconds)} sekunder"])
    t_end = time.monotonic() + seconds
    last = None
    try:
        while time.monotonic() < t_end:
            s = tracker.latest
            if s is None or s.t == last:
                time.sleep(0.005)
                continue
            last = s.t
            pred = clf.predict(s.features).target if s.face else NONE
            for e in eng.update(s.t, pred, s.blink):
                if e["type"] == "ask":
                    triggers.append(e)
                    print(f"  TRIGGER {e['target']} {e['signals']}")
                    eng.reset()
    finally:
        tracker.stop()
    print(f"look-around {seconds:.0f} s: {len(triggers)} false triggers")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--lookaround", type=float, default=0)
    ap.add_argument("--seed", action="store_true", help="write demodata to data/people/anna.jsonl")
    ap.add_argument("--strict", action="store_true", help="use Rules.strict() in the look-around test")
    args = ap.parse_args()
    if args.seed:
        n = seed_demodata()
        lr = Learner()
        lr.fit(load_log("anna"))
        print(f"seeded {n} demo rows; strongest signals: {lr.strongest()}")
    if args.selftest:
        self_test()
    if args.lookaround:
        lookaround(args.lookaround, strict=args.strict)


if __name__ == "__main__":
    main()
