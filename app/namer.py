"""Object crop -> product name, via Claude vision ("Red Bull can", "Pepsi can", "OLW chips").

The detector finds where things are, but it cannot read brands. Each new object on the table is cropped
from the scene camera (the camera that films the objects, never the face camera) and sent to Claude once.
Set NAME_OBJECTS=0 in .env to turn this off; the detector's own class names are used then.
"""

from __future__ import annotations

import base64
import json
import os
import queue
import threading
from typing import Callable

import cv2
import numpy as np

MODEL = "claude-opus-5-5"     # reads brands Haiku missed (Kexchoklad); about 0.25 cents a call

SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string", "description": "brand plus the kind of object, at most 3 words, no flavour or size, "
                 "e.g. 'Red Bull can', 'Ramlösa can', 'Pepsi can', 'OLW chips', 'Kexchoklad', 'butter', 'iPhone'"},
        "is_object": {"type": "boolean", "description": "false if the picture shows only a hand, a person, a wall or the table"},
    },
    "required": ["name", "is_object"],
    "additionalProperties": False,
}

PROMPT = ("This is a cropped photo of one object on a table next to a patient's bed in Sweden. What is it? "
          "Answer with a short name only, no description and no flavour: the brand and the kind of object if you can read or recognise it "
          "(Swedish brands are common: Kexchoklad, Marabou, OLW, Bregott, Ramlösa), otherwise just the kind of object.")
# What the family or staff say is usually by this bed. A partly hidden object gets the right name from this list
# (a half visible blue chips bag is "OLW chips", not a guess). Set KNOWN_OBJECTS in .env, comma separated.
KNOWN = os.environ.get("KNOWN_OBJECTS", "Red Bull can, Ramlösa can, OLW chips, Kexchoklad, iPhone, Pepsi can, Bregott butter")


class Namer:
    def __init__(self):
        self._q: queue.LifoQueue = queue.LifoQueue()     # newest first: the objects on screen now
        self._client = None
        try:
            import anthropic

            self._anthropic = anthropic
            self._client = anthropic.Anthropic()
        except Exception as e:
            print(f"[namer] no Claude client ({e})")
        for i in range(3):                                   # Opus takes 1 to 3 s a call: name several at once
            threading.Thread(target=self._work, name=f"namer{i}", daemon=True).start()

    @property
    def online(self) -> bool:
        return self._client is not None

    def submit(self, crop: np.ndarray, done: Callable[[str | None], None],
               alive: Callable[[], bool] | None = None) -> None:
        self._q.put((crop, done, alive))

    def _work(self) -> None:
        while True:
            crop, done, alive = self._q.get()
            if alive is not None and not alive():
                continue                      # the object left the picture (or the camera moved): skip it
            name = None
            try:
                name = self._ask(crop)
            except Exception as e:
                print(f"[namer] {type(e).__name__}: {e}")
            try:
                done(name)
            except Exception as e:
                print(f"[namer] callback {e!r}")

    def _ask(self, crop: np.ndarray) -> str | None:
        if self._client is None:
            return None
        h, w = crop.shape[:2]
        s = 512 / max(h, w)
        if s < 1:
            crop = cv2.resize(crop, (int(w * s), int(h * s)))
        ok, jpg = cv2.imencode(".jpg", crop, [cv2.IMWRITE_JPEG_QUALITY, 85])
        if not ok:
            return None
        r = self._client.beta.messages.create(
            model=MODEL,
            max_tokens=1024,
            output_config={"format": {"type": "json_schema", "schema": SCHEMA}, "effort": "low"},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",        # if a safety check declines, the server retries on another model
            messages=[{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                             "data": base64.standard_b64encode(jpg.tobytes()).decode()}},
                {"type": "text", "text": PROMPT + (f" Things that are usually by this bed: {KNOWN}. If the object is one of them, "
                                                   "even partly hidden, use exactly that name." if KNOWN else "")},
            ]}],
        )
        if r.stop_reason != "end_turn":
            return None
        data = json.loads(next(b.text for b in r.content if b.type == "text"))
        if not data.get("is_object", True):
            return ""
        return data["name"].strip()[:40] or None
