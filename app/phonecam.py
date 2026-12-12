"""The phone as the object camera, streamed from Safari: this is how Blick gets the 0.5x (ultra-wide) lens,
which Continuity Camera does not offer to the Mac.

The phone opens https://<mac-ip>:8443/ (self-signed certificate in data/certs, accept the warning once),
picks the ultra-wide camera and sends JPEG frames over a WebSocket. Frames stay in memory only.
This server only has these two routes; the dashboard stays on 127.0.0.1.
"""

from __future__ import annotations

import threading
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CERT = ROOT / "data" / "certs" / "cert.pem"
KEY = ROOT / "data" / "certs" / "key.pem"


class PhoneFeed:
    """Same interface as gaze.Camera: latest() -> (seq, frame)."""

    def __init__(self):
        self._seq = 0
        self._frame: np.ndarray | None = None
        self._t = 0.0
        self._lock = threading.Lock()
        self.connected = False

    def push(self, jpeg: bytes) -> None:
        frame = cv2.imdecode(np.frombuffer(jpeg, np.uint8), cv2.IMREAD_COLOR)
        if frame is None:
            return
        with self._lock:
            self._frame, self._seq, self._t = frame, self._seq + 1, time.monotonic()

    def latest(self) -> tuple[int, np.ndarray | None]:
        with self._lock:
            if self._frame is None or time.monotonic() - self._t > 2.0:
                return self._seq, None
            return self._seq, self._frame

    def close(self) -> None:
        pass


PAGE = """<!DOCTYPE html>
<html lang="sv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blick: kamera</title>
<style>
 body{margin:0;background:#000;color:#fff;font:17px -apple-system,sans-serif;text-align:center}
 video{width:100%;max-height:70vh;background:#111}
 button{font:inherit;margin:6px;padding:12px 16px;border-radius:12px;border:2px solid #fff;background:#222;color:#fff}
 button.on{background:#4ea1ff;border-color:#4ea1ff}
 #st{padding:10px}
</style></head><body>
<div id="st">Tryck Starta</div>
<video id="v" playsinline muted autoplay></video>
<div id="cams"></div>
<button id="go">Starta</button>
<script>
{
const v = document.getElementById('v'), st = document.getElementById('st'), cams = document.getElementById('cams');
const cv = document.createElement('canvas');
let ws = null, stream = null, timer = null, sent = 0;

function connect() {
  ws = new WebSocket(`wss://${location.host}/ws`);
  ws.binaryType = 'arraybuffer';
  ws.onopen = () => { st.textContent = 'Skickar till Blick'; };
  ws.onclose = () => { st.textContent = 'Tappade Blick, försöker igen'; setTimeout(connect, 1000); };
}

async function open(deviceId) {
  if (stream) stream.getTracks().forEach(t => t.stop());
  const video = deviceId ? { deviceId: { exact: deviceId }, width: { ideal: 1920 }, height: { ideal: 1440 } }
                         : { facingMode: 'environment' };
  stream = await navigator.mediaDevices.getUserMedia({ video, audio: false });
  v.srcObject = stream;
}

async function list(chosen) {
  const devs = (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind === 'videoinput');
  cams.innerHTML = '';
  for (const d of devs) {
    const b = document.createElement('button');
    b.textContent = d.label || 'Kamera';
    if (d.deviceId === chosen) b.className = 'on';
    b.onclick = async () => { await open(d.deviceId); list(d.deviceId); };
    cams.appendChild(b);
  }
  return devs;
}

function tick() {
  if (!ws || ws.readyState !== 1 || !v.videoWidth || ws.bufferedAmount > 500000) return;
  const w = 1280, h = Math.round(w * v.videoHeight / v.videoWidth);
  cv.width = w; cv.height = h;
  cv.getContext('2d').drawImage(v, 0, 0, w, h);
  cv.toBlob(b => { if (b) { ws.send(b); sent++; } }, 'image/jpeg', 0.7);
}

document.getElementById('go').onclick = async () => {
  try {
    await open(null);                                   // asks for permission, so labels become readable
    const devs = await list(null);
    const uw = devs.find(d => /ultra/i.test(d.label));  // "Back Ultra Wide Camera" / "Bakre ultravidvinkelkamera"
    if (uw) { await open(uw.deviceId); await list(uw.deviceId); }
    connect();
    if (!timer) timer = setInterval(tick, 100);
    try { await navigator.wakeLock.request('screen'); } catch (e) {}
    document.getElementById('go').style.display = 'none';
  } catch (e) { st.textContent = 'Kameran gick inte att öppna: ' + e.message; }
};
}
</script></body></html>"""


def create_phone_app(feed: PhoneFeed):
    from fastapi import FastAPI, WebSocket, WebSocketDisconnect
    from fastapi.responses import HTMLResponse

    app = FastAPI()

    @app.get("/")
    def page():
        return HTMLResponse(PAGE)

    @app.websocket("/ws")
    async def ws(sock: WebSocket):
        await sock.accept()
        feed.connected = True
        print("[phone] camera connected")
        try:
            while True:
                feed.push(await sock.receive_bytes())
        except WebSocketDisconnect:
            pass
        finally:
            feed.connected = False
            print("[phone] camera disconnected")

    return app


def start_phone_server(feed: PhoneFeed, port: int = 8443) -> None:
    import uvicorn

    cfg = uvicorn.Config(create_phone_app(feed), host="0.0.0.0", port=port, log_level="warning",
                         ssl_certfile=str(CERT), ssl_keyfile=str(KEY))
    threading.Thread(target=uvicorn.Server(cfg).run, name="phone-server", daemon=True).start()
