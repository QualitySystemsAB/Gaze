"""Swedish TTS with macOS `say -v Alva`, a phrase cache, and PCM chunks for the Atech speaker.

Two output paths:
  - "board":  16 kHz mono int16 PCM, sent to board A as base64 chunks (speaker_play_pcm)
  - "laptop": `afplay` on the laptop speaker (fallback when the board audio is too choppy)

Audio test:
    .venv/bin/python -m app.voice --test board     # a 3 s sentence through board A
    .venv/bin/python -m app.voice --test laptop
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import os
import subprocess
import threading
import time
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "voice"
VOICE = "Alva"
RATE = 16000
CHUNK_BYTES = 2250          # 3000 base64 characters, about 70 ms of audio

TEST_SENTENCE = "Hej Anna. Vill du ha vatten? Blinka två gånger för ja."


def wav_path(text: str) -> Path:
    key = hashlib.sha1(f"{VOICE}|{text}".encode()).hexdigest()[:16]
    return CACHE / f"{key}.wav"


_SYNTH_LOCK = threading.Lock()


def synth(text: str) -> Path:
    """Render `text` to a cached 16 kHz mono int16 WAV and return its path."""
    path = wav_path(text)
    with _SYNTH_LOCK:          # the prefetch thread and the board worker may ask for the same phrase at once
        if not path.exists():
            CACHE.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp.wav")
            subprocess.run(
                ["say", "-v", VOICE, "--file-format=WAVE", f"--data-format=LEI16@{RATE}", "-o", str(tmp), text],
                check=True,
            )
            tmp.rename(path)
    return path


def pcm(text: str) -> bytes:
    with wave.open(str(synth(text)), "rb") as w:
        assert w.getframerate() == RATE and w.getnchannels() == 1 and w.getsampwidth() == 2, "unexpected WAV format"
        return w.readframes(w.getnframes())


def chunks(data: bytes, size: int = CHUNK_BYTES):
    """Base64 chunks for speaker_play_pcm. Sizes stay even so no sample is split."""
    size -= size % 2
    for i in range(0, len(data), size):
        yield base64.b64encode(data[i:i + size]).decode("ascii")


def pregenerate(phrases) -> None:
    for p in phrases:
        synth(p)


def play_on_board(board, text: str) -> float:
    """Stream `text` to the board's speaker; each chunk waits for its ack. Returns seconds taken."""
    t0 = time.monotonic()
    for b64 in chunks(pcm(text)):
        board.call("speaker_play_pcm", b64, timeout=3.0)
    return time.monotonic() - t0


def play_on_laptop(text: str, wait: bool = True) -> None:
    p = subprocess.Popen(["afplay", str(synth(text))])
    if wait:
        p.wait()


def main() -> None:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", choices=["board", "laptop"], default="board")
    ap.add_argument("--text", default=TEST_SENTENCE)
    ap.add_argument("--port", default=os.environ.get("BOARD_A_PORT") or None)
    ap.add_argument("--volume", type=float, default=0.4)
    args = ap.parse_args()

    data = pcm(args.text)
    print(f"{len(data) / 2 / RATE:.2f} s of audio, {len(data)} bytes, "
          f"{(len(data) + CHUNK_BYTES - 1) // CHUNK_BYTES} chunks")
    if args.test == "laptop":
        play_on_laptop(args.text)
        return
    from atech import Board

    with Board.connect(port=args.port) as board:
        board.call("speaker_set_volume", args.volume)
        took = play_on_board(board, args.text)
        print(f"played in {took:.2f} s (audio is {len(data) / 2 / RATE:.2f} s)")


if __name__ == "__main__":
    main()
