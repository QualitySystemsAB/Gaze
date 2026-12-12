"""After a yes: speak the request aloud if someone is at the bedside, otherwise page the pager.
Wait for "Kommer", escalate (say it aloud anyway) if nobody answers in time.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
REQUEST_LOG = ROOT / "data" / "requests.jsonl"

NEAR_MM = int(os.environ.get("NEAR_MM", "900"))     # someone at the bedside: enter below this
LEAVE_MM = int(os.environ.get("LEAVE_MM", "1000"))  # ... and leave above this (hysteresis)


class Router:
    def __init__(self, board_a, board_b=None, notify: Callable[[str, str], None] | None = None,
                 escalate_s: float | None = None):
        self.a = board_a
        self.b = board_b                       # only when the pager is also on USB (relay fallback / telemetry)
        self.notify = notify or (lambda kind, text: None)
        self.escalate_s = escalate_s if escalate_s is not None else float(os.environ.get("ESCALATE_S", "20"))
        self.present = False
        self.distance_mm: int | None = None
        self.active: dict | None = None        # the request in flight
        self.hold_until = 0.0                  # intent stays paused until then
        self.relay = os.environ.get("RELAY_PAGER", "0") == "1"

    # ---- presence from the distance sensor ----
    def on_distance(self, mm: int) -> None:
        self.distance_mm = mm
        near = int(os.environ.get("NEAR_MM", NEAR_MM))     # read late: .env is loaded after import
        leave = int(os.environ.get("LEAVE_MM", LEAVE_MM))
        if not self.present and mm < near:
            self.present = True
            self.notify("presence", "Någon vid sängen")
        elif self.present and mm > leave:
            self.present = False
            self.notify("presence", "Ingen vid sängen")

    @property
    def busy(self) -> bool:
        return self.active is not None or time.monotonic() < self.hold_until

    # ---- a confirmed request ----
    def request(self, target: dict) -> str:
        """Returns the route taken: "spoken" or "paged"."""
        word, text = target["word"], target["request_sv"]
        t = time.monotonic()
        if self.present:
            self.active = None
            self.a.call("text", word)
            self.a.say(text)
            self.hold_until = t + 4.0
            self._log(word, "spoken", None, False)
            self.notify("spoken", f"{word}: sagt högt vid sängen")
            return "spoken"
        else:
            self.active = {"word": word, "text": text, "since": t, "escalated": False, "target": target["id"]}
            self.a.call("page", word)
            if self.relay and self.b is not None:
                self.b.call("request", word)
            self.notify("paged", f"{word}: skickat till personal")
            return "paged"

    def on_staff_coming(self) -> None:
        if self.active is None:
            return
        t = time.monotonic()
        rt = t - self.active["since"]
        word = self.active["word"]
        self.a.state("COMING", word)
        self.a.say("Hjälp kommer.")
        self._log(word, "paged", rt, self.active["escalated"])
        self.notify("coming", f"{word}: personal kommer ({rt:.0f} s)")
        self.active = None
        self.hold_until = t + 6.0

    def on_care_done(self) -> None:
        if self.active is not None:
            self._log(self.active["word"], "paged", None, self.active["escalated"], done_at_bed=True)
            if self.relay and self.b is not None:
                self.b.call("clear")
        self.active = None
        self.hold_until = time.monotonic() + 1.0
        self.notify("done", "Klart vid sängen")

    def cancel(self) -> None:
        if self.active is not None and self.relay and self.b is not None:
            self.b.call("clear")
        self.active = None

    def tick(self) -> None:
        a = self.active
        if a and not a["escalated"] and time.monotonic() - a["since"] >= self.escalate_s:
            a["escalated"] = True
            self.a.say(a["text"])
            self.notify("escalated", f"{a['word']}: inget svar på {self.escalate_s:.0f} s, sagt högt")

    def _log(self, word: str, route: str, response_s: float | None, escalated: bool, **extra) -> None:
        REQUEST_LOG.parent.mkdir(parents=True, exist_ok=True)
        row = {"ts": time.time(), "word": word, "route": route,
               "response_s": None if response_s is None else round(response_s, 1), "escalated": escalated, **extra}
        with REQUEST_LOG.open("a") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
