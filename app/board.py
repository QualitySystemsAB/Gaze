"""One worker thread owns each board: an action queue (one action at a time, each waits for its ack)
and an event reader. If a board is missing, the link runs offline and the rest of Blick keeps going.
"""

from __future__ import annotations

import queue
import threading
import time
from typing import Callable

from . import voice


class BoardLink:
    def __init__(self, name: str, port: str | None, on_event: Callable[[str, str, object], None] | None = None):
        self.name = name
        self.mac: str | None = None        # set from the board's "mac" event
        self.port = port or None
        self.on_event = on_event or (lambda *_: None)
        self.board = None
        self.online = False
        self.error = ""
        self.latest: dict[str, object] = {}
        self._q: "queue.Queue[tuple]" = queue.Queue()
        self._pending_state: str | None = None      # coalesced: only the newest state matters
        self._state_lock = threading.Lock()
        self._stop = threading.Event()

    # ---- lifecycle ----
    def start(self) -> "BoardLink":
        try:
            from atech import Board

            self.board = Board.connect(port=self.port)
            self.online = True
        except Exception as e:                       # no board, port busy, ...
            self.error = f"{type(e).__name__}: {e}"
            print(f"[{self.name}] offline: {self.error}")
            return self
        threading.Thread(target=self._reader, name=f"{self.name}-events", daemon=True).start()
        threading.Thread(target=self._worker, name=f"{self.name}-actions", daemon=True).start()
        print(f"[{self.name}] connected on {self.port or 'auto'}")
        return self

    def close(self) -> None:
        self._stop.set()
        if self.board is not None:
            try:
                self.board.close()
            except Exception:
                pass

    # ---- sending ----
    def call(self, key: str, value: object = "", done: Callable[[bool], None] | None = None) -> None:
        self._q.put(("call", key, value, done))

    def state(self, st: str, word: str = "", progress: int | None = None) -> None:
        v = st if not word else f"{st}|{word}" + (f"|{progress}" if progress is not None else "")
        with self._state_lock:
            first = self._pending_state is None
            self._pending_state = v
        if first:
            self._q.put(("state",))

    def say(self, text: str, done: Callable[[bool], None] | None = None) -> None:
        self._q.put(("say", text, done))

    def flush_speech(self) -> None:
        """Drop queued speech (e.g. when Blick is paused)."""
        kept = []
        while True:
            try:
                item = self._q.get_nowait()
            except queue.Empty:
                break
            if item[0] != "say":
                kept.append(item)
        for item in kept:
            self._q.put(item)

    def _worker(self) -> None:
        while not self._stop.is_set():
            try:
                item = self._q.get(timeout=0.2)
            except queue.Empty:
                continue
            kind = item[0]
            try:
                if kind == "state":
                    with self._state_lock:
                        v, self._pending_state = self._pending_state, None
                    if v is not None:
                        self._call("state", v)
                elif kind == "call":
                    _, key, value, done = item
                    ok = self._call(key, value)
                    if done:
                        done(ok)
                elif kind == "say":
                    _, text, done = item
                    ok = True
                    try:
                        for b64 in voice.chunks(voice.pcm(text)):
                            # no state updates between chunks: each one redraws the screen and the
                            # voice stutters. The latest state is sent right after the sentence.
                            if not self._call("speaker_play_pcm", b64, timeout=3.0):
                                ok = False
                                break
                    finally:
                        with self._state_lock:
                            v, self._pending_state = self._pending_state, None
                        if v is not None:
                            self._call("state", v)
                        if done:
                            done(ok)
            except Exception as e:
                print(f"[{self.name}] worker error: {e!r}")

    def _call(self, key: str, value: object = "", timeout: float = 2.0) -> bool:
        if not self.online:
            return False
        try:
            self.board.call(key, value, timeout=timeout)
            return True
        except Exception as e:
            print(f"[{self.name}] {key} failed: {type(e).__name__}: {e}")
            return False

    # ---- events ----
    def _reader(self) -> None:
        try:
            for ev in self.board.events():
                if self._stop.is_set():
                    break
                self.latest[ev.key] = ev.value
                if ev.key == "mac":
                    self.mac = str(ev.value).upper()
                try:
                    self.on_event(self.name, ev.key, ev.value)
                except Exception as e:
                    print(f"[{self.name}] event handler error: {e!r}")
        except Exception as e:
            self.online = False
            self.error = f"{type(e).__name__}: {e}"
            print(f"[{self.name}] event reader stopped: {self.error}")


class OfflineSpeaker:
    """Voice on the laptop speaker, same interface as BoardLink.say (fallback path)."""

    def say(self, text: str, done: Callable[[bool], None] | None = None) -> None:
        def run():
            voice.play_on_laptop(text)
            if done:
                done(True)

        threading.Thread(target=run, daemon=True).start()


def now() -> float:
    return time.monotonic()
