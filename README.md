# Gaze

**Ask for things by looking at them.**

Gaze lets a person who cannot speak or point ask for real things at the bedside: water, the blanket, the phone, the toilet, help with pain. An ordinary webcam reads where they look. Gaze tells looking apart from asking, confirms with a double blink, and then says the request out loud at the bed or sends it to the nurse's pager.

It is for people who can only move their eyes, or little else: ALS, locked-in syndrome, stroke with aphasia, high spinal cord injury, severe CP, Rett syndrome, and intubated ICU patients.

Built in one day at Fixathon Skåne (Norrsken), 12 December 2026, by Team 5 in the Physical AI track (Atech).

## Try it

- **[Try it with your eyes](https://trygaze.qualitysystemsab.workers.dev)** runs in your browser with your own webcam (Chrome works best). Face tracking runs on your device and no video leaves it. A photo of a hospital room stands in for the object camera, and a mouse mode lets you try it without the camera. Source: [web/index.html](web/index.html).
- **[Demo replay](https://gaze-demo.qualitysystemsab.workers.dev)** is an animated walkthrough of one request, from a glance at a glass of water to the pager lighting up, with the bedside unit and the pager side by side. Source: [docs/index.html](docs/index.html).

## Why

Today a person who can only move their eyes depends on someone watching them. Eye pointing and E-Tran letter boards work only while a caregiver is at the bed, looking and guessing. Screen-based eye-gaze systems (Tobii Dynavox, the world leader, is Swedish) put a screen in front of the face, ask the person to learn symbols, and cost about 100,000 kronor per person. Research on choosing real objects by gaze has used static photos or head-mounted eye trackers, which are expensive and which some people cannot tolerate.

Gaze uses a cheap webcam and the real objects around the bed, and it closes the loop: the caregiver gets the request even when they are in the corridor, and the person hears "Hjälp kommer" when someone is on the way.

## How it works

```mermaid
flowchart LR
  F[Face camera] --> E[Eye tracking on the laptop]
  S[Object camera] --> O[Objects found and named]
  E --> I{Looking or asking?}
  O --> I
  I -->|deliberate signal| M[Three choices on screen]
  M -->|double blink = yes| R{Someone at the bed?}
  R -->|yes| A[Bedside unit says it out loud]
  R -->|no| P[Pager over ESP-NOW]
  P -->|caregiver taps Kommer| H[Hjälp kommer]
  P -->|no answer in 20 s| A
```

1. **Eyes.** A camera faces the person. MediaPipe's face landmarker runs locally at about 30 fps and gives eye-look blendshapes, iris position, head pose and a blink signal.
2. **What they look at.** In *screen mode* (the demo), a second camera behind the laptop films the objects by the bed. YOLOE (open vocabulary) finds them, Claude reads each one from a small crop ("Red Bull can", "OLW chips"), and the person looks at them on the screen. A 13-dot calibration maps the eyes to a point on the screen (ridge regression; dots the eyes missed are dropped), and the gaze point snaps to the nearest object. A PERSONAL tile stands for the caregiver, and a fixed ONT tile is always there for pain. *Room mode* instead uses real objects placed around the bed and a per-person gaze classifier.
3. **Looking is not asking.** Gaze interfaces have a "Midas touch" problem: everything you look at gets selected. Gaze asks only on a deliberate signal:
   - **dwell:** 2 s on one object;
   - **returns:** back to the same object 3 times within 6 s;
   - **eye pointing:** object, caregiver, object within 4 s. Families already read this pattern by hand; developmental psychology calls it a protoimperative ("give me that").

   A small per-person model (logistic regression on confirmed and rejected questions) learns this person's own way of asking and vetoes unlikely questions.
4. **Choose.** The object opens a menu of three likely requests, written by Claude for the time of day (a phone in the morning means reading messages; in the evening, calling family to say good night). The ONT tile offers Lite ont, Mycket ont and Värsta, with no AI involved. The person looks at a choice.
5. **Confirm.** "Blinka två gånger för ja." A double blink means yes. No answer means no, and Gaze will not ask about that object again for a while.
6. **Route.** A distance sensor on the bedside unit checks whether someone is at the bed.
   - Someone there: the bedside unit says the request out loud in Swedish.
   - Nobody there: the bedside unit pages the caregiver's pager over ESP-NOW, a direct radio link that needs no Wi-Fi and is resent every 3 s until answered. The pager pulses orange, chimes and shows the word. The caregiver taps its button; the bedside unit plays a chime and says "Hjälp kommer".
   - No answer within 20 s: the request is also said out loud.

## Hardware

Two Atech ESP32-S3 boards (14-port) and two cameras.

| Board | Module | Port | Job |
|---|---|---|---|
| A, bedside unit (USB to the laptop) | speaker | 1, 2 | questions, requests, chimes |
| | st7735 screen | 3, 4 | "VATTEN?", "Skickat", "Hjalp kommer" |
| | neopixel grid | 5 | dwell progress and state colour |
| | button (care) | 6 | tap: done; long press: pause Gaze |
| | distance sensor | 7 | is someone at the bed? |
| B, caregiver pager | speaker | 1, 2 | chime |
| | st7735 screen | 3, 4 | "VILL HA: VATTEN", seconds waiting |
| | neopixel grid | 5 | orange pulse on a request, green when coming |
| | button | 6 | tap: "Kommer" |

Cameras: the laptop camera on the face, and an iPhone behind the laptop on the objects (Continuity Camera, or streamed from Safari to get the 0.5x ultra-wide lens).

## Privacy and safety

- The face video and the object video stay on the laptop and are never stored. MediaPipe and YOLOE run locally.
- The face camera's picture is never sent anywhere. To read brands, a small crop of each object from the object camera is sent to Claude once; `NAME_OBJECTS=0` turns that off.
- The pager, the screen and the log show words only.
- Gaze never acts without a double-blink yes. A long press on the care button pauses it.
- Calibration data and the request log (`data/`) hold numbers only, stay on the laptop and are not in git.
- Gaze is a communication aid, not a medical alarm. It does not replace the call bell.

## Status and limits

Gaze is a one-day hackathon prototype. Before it goes near a patient, these need work:

- **Precision.** A webcam is less precise than an infrared eye tracker: on held-out calibration dots the error was 7 to 10% of the screen width. That is why Gaze uses few, big targets, a dwell and a double blink.
- **Radio security.** The ESP-NOW link between the bedside unit and the pager is not encrypted or authenticated yet.
- **Clinical use.** It has not been tested with patients, and it is not a CE-marked medical device.
- **Platform.** Swedish only. The app needs macOS, because the voice uses `say -v Alva`.

## Run it

Needs macOS, Python 3.14 and the Atech SDK (`atech`, from the hackathon kit, not on PyPI).

```sh
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # plus the Atech SDK
mkdir -p models
curl -L -o models/face_landmarker.task \
  https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
python -c "from ultralytics import YOLO; YOLO('yolo11n.pt')" && mv yolo11n.pt models/   # fallback detector
# YOLOE: models/yoloe-11s-seg.pt plus models/yoloe_pe.pt (text embeddings of the class words, made once
# with YOLOE.get_text_pe; see app/scenecam.py). Without them Gaze falls back to YOLO11n.
```

Create `.env` in the repo root (it is gitignored). Every key is optional: without the boards, Gaze runs with the board link offline.

| Key | Meaning |
|---|---|
| `ANTHROPIC_API_KEY` | for object names and the Swedish phrases; without it Gaze uses a built-in list |
| `FACE_CAM`, `SCENE_CAM` | OpenCV camera indices for the face (default 1) and the objects (default 0) in screen mode. `SCENE_CAM=phone` streams the object camera from Safari instead (see below) |
| `WEBCAM_INDEX` | the face camera in room mode |
| `BOARD_A_PORT`, `BOARD_B_PORT` | serial ports of the bedside unit and the pager. If they come up swapped, Gaze notices by MAC address and swaps them back |
| `BEDSIDE_MAC`, `PAGER_MAC` | the two boards' MAC addresses, used for that check |
| `RELAY_PAGER` | `1` also sends pages to the pager over its USB link, when it is plugged into the laptop |
| `NEAR_MM`, `LEAVE_MM` | distance that counts as someone at the bed (default 900 and 1000 mm) |
| `ESCALATE_S` | seconds before an unanswered page is also said out loud (default 20) |
| `NAME_OBJECTS` | `0` stops sending object crops to Claude |
| `KNOWN_OBJECTS` | comma-separated list of what is usually by this bed, so a half-hidden bag is still named right |
| `PERSON` | whose learning log to use (default `anna`) |
| `PHONE_PORT` | HTTPS port for the phone camera (default 8443) |

Flash the boards once. Each board's `PEER` MAC in `firmware/*/project.yaml` must be the other board's MAC (the `whoami` action prints it).

```sh
cd firmware
atech build bedside && atech upload bedside --port /dev/cu.usbmodemXXXX
atech build pager   && atech upload pager   --port /dev/cu.usbmodemYYYY
```

Start Gaze:

```sh
python -m app.screen_main     # screen mode: open http://127.0.0.1:8000/look
python -m app.main            # room mode: dashboard at http://127.0.0.1:8000/
```

On `/look`: **F** full screen, **C** calibrate (follow the yellow dot with your eyes, head still), **D** drift fix (look at the centre dot), **G** show or hide the gaze point, **P** pause, **1** to **4** pick a time of day for the phrases, **0** back to the clock.

To use the phone as the object camera, set `SCENE_CAM=phone`, make a self-signed certificate once, then open `https://<the Mac's IP>:8443/` on the phone and accept the warning:

```sh
mkdir -p data/certs && openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj "/CN=gaze" \
  -keyout data/certs/key.pem -out data/certs/cert.pem
```

Checks:

```sh
python -m app.gaze --seconds 10          # camera and fps
python -m app.intent --selftest          # intent rules
python -m app.intent --lookaround 60     # 60 s of natural looking around should trigger nothing
python -m app.voice --test laptop        # the Swedish voice
```

## Code

| File | Job |
|---|---|
| `app/gaze.py` | camera thread, MediaPipe features and blink signal |
| `app/screengaze.py` | screen calibration: eyes to a point on the screen |
| `app/scenecam.py` | object camera: YOLOE finds and tracks objects |
| `app/phonecam.py` | the phone as object camera, streamed from Safari |
| `app/namer.py` | Claude: object crop to product name |
| `app/phrases.py` | Claude: object to Swedish word, question and three choices, by time of day |
| `app/calib.py` | room mode: per-person gaze classifier |
| `app/intent.py` | looking vs asking, double blink, per-person learning |
| `app/voice.py` | Swedish voice, cache, audio streaming to the board |
| `app/board.py` | one worker thread per board: actions and events |
| `app/router.py` | say it out loud or page, wait for "Kommer", escalate |
| `app/main.py`, `app/screen_main.py` | room mode and screen mode |
| `app/server.py`, `app/static/` | dashboard (`/`) and the screen view (`/look`) |
| `firmware/bedside`, `firmware/pager` | Atech firmware and the ESP-NOW link |

## Repository

| Path | What it is |
|---|---|
| `app/`, `firmware/` | the prototype (above) |
| `web/` | the in-browser version behind "Try it with your eyes" |
| `docs/` | the demo replay page |
| `targets.yaml` | room mode targets: word, question and request for each object |
| `BRIEF.md` | the build brief from the morning of the hackathon, including Gazespråk |
| `BRIEF-sjalv.md` | brief for Själv, the other idea the team considered (a routine guide for adults with intellectual disabilities); not built |
| `reports/` | pitch strategy for the final |
| `research_notes/` | the research behind it, with sources: eye-gaze AAC today, competition, market and pilot path, regulation and security, impact |

## Next

- **Gazespråk**, a longer gaze grammar: sequences such as "photo of Erik, then phone" meaning "Kan du ringa Erik?". Only the eye-pointing pattern is in.
- Set up a room from one photo with Claude, instead of per-object naming or `targets.yaml`.
- A separate switch for the patient.
- An encrypted, authenticated radio link, and a pilot on a Swedish stroke unit.
