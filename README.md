# Blick

**Ask for things by looking at them.** Blick is for people who can only move their eyes: ALS, locked-in syndrome, high spinal cord injury, severe CP, Rett syndrome, intubated ICU patients. An ordinary webcam reads where they look. Blick tells looking apart from asking, confirms with a double blink, and then either says the request out loud at the bed or pages the caregiver on a small wireless pager.

Fixathon Skåne, 12 December 2026. Team 5, Physical AI track (Atech).

## Why

Today, eye pointing and E-Tran letter boards only work while a caregiver is watching and guessing. Screen-based eye-gaze systems (Tobii Dynavox is the world leader, and Swedish) put a screen in front of the face and ask the person to learn symbols. Research on choosing real objects by gaze has used static photos or head-mounted eye trackers, which are expensive and which some people cannot tolerate.

Blick uses a cheap webcam and real objects, and it closes the loop: the caregiver gets the request even when they are in the corridor, and the person hears "Hjälp kommer" when someone is on the way.

## How it works

1. **Eyes.** A camera faces the person. MediaPipe's face landmarker runs locally at about 30 fps and gives eye-look blendshapes, iris position, head pose and a blink signal.
2. **What they look at.** The demo runs in *screen mode*: a second camera behind the laptop films the objects, YOLOE (open vocabulary) finds them, Claude reads each one from a crop ("Red Bull can", "OLW chips"), and the person looks at them on the screen. A 13-dot calibration maps the eyes to a point on the screen (ridge regression; dots the eyes missed are dropped automatically), and the gaze point snaps to the nearest object. A "PERSONAL" tile in the corner stands for the caregiver. *Room mode* instead uses real objects placed around the bed, with a per-person gaze classifier.
3. **Looking is not asking.** This is the "Midas touch" problem of gaze interfaces. Blick asks only on a deliberate signal:
   - dwell: 2 s on one object;
   - returns: back to the same object 3 times within 6 s;
   - eye pointing: object, caregiver, object within 4 s. Families already read this pattern by hand; developmental psychology calls it a protoimperative ("give me that").
   
   A small per-person model (logistic regression on confirmed and rejected questions) learns this person's own "I want" pattern and vetoes unlikely questions.
4. **Confirm.** "Vill du ha vatten? Blinka två gånger för ja." A double blink means yes. No answer means no, and Blick will not ask about that object again for a while.
5. **Words.** Claude (`claude-haiku-5-5`, structured output) turns each detected object into a short Swedish word, a question and a first-person request: a cup becomes VATTEN, "Vill du ha vatten?". Answers are cached, and a built-in list covers the case when there is no network.
6. **Route.** A distance sensor on the bedside unit checks whether someone is at the bed.
   - Someone there: the bedside unit says the request out loud (Swedish voice streamed to its speaker).
   - Nobody there: the bedside unit pages the caregiver's pager over ESP-NOW (no Wi-Fi network needed; resent every 3 s until answered). The pager pulses orange, chimes and shows the word. The caregiver taps its button; the bedside unit plays a motif and says "Hjälp kommer".
   - No answer within 20 s: the request is also said out loud.

## Hardware

Two Atech ESP32-S3 boards (14-port).

| Board | Module | Port | Job |
|---|---|---|---|
| A, bedside unit (USB to the laptop) | speaker | 1, 2 | questions, requests, chimes |
| | st7735 screen | 3, 4 | "VATTEN?", "Skickat", "Hjalp kommer" |
| | neopixel grid | 5 | dwell progress and state colour |
| | button (care) | 6 | tap: done; long press: pause Blick |
| | distance sensor | 7 | is someone at the bed? |
| B, caregiver pager | speaker | 1, 2 | chime |
| | st7735 screen | 3, 4 | "VILL HA: VATTEN", seconds waiting |
| | neopixel grid | 5 | orange pulse on a request, green when coming |
| | button | 6 | tap: "Kommer" |

Cameras: the laptop camera on the face, and an iPhone (Continuity Camera) behind the laptop on the objects.

## Privacy and safety

- The face video and the object video never leave the laptop and are never stored. MediaPipe and YOLO run locally.
- The face camera's picture is never sent anywhere. To read brands ("Red Bull can"), a small crop of each object from the object camera is sent to Claude once; `NAME_OBJECTS=0` turns that off.
- The pager, the screen and the log show words only.
- Blick never acts without a double-blink yes. A long press on the care button pauses it.
- Calibration data and the request log (`data/`) hold numbers only, stay on the laptop and are not in git.
- Blick is a communication aid, not a medical alarm. It does not replace the call bell.

## Run it

Needs macOS (the voice uses `say -v Alva`), Python 3.14 and the Atech SDK from the hackathon kit.

```sh
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # plus the Atech SDK
mkdir -p models
curl -L -o models/face_landmarker.task \
  https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
python -c "from ultralytics import YOLO; YOLO('yolo11n.pt')" && mv yolo11n.pt models/   # fallback detector
# YOLOE: models/yoloe-11s-seg.pt plus models/yoloe_pe.pt (text embeddings of the class words, made once
# with YOLOE.get_text_pe; see app/scenecam.py). Without them Blick falls back to YOLO11n.
```

Create `.env` (it is gitignored):

| Key | Meaning |
|---|---|
| `ANTHROPIC_API_KEY` | for the Swedish phrases (optional: there is a built-in fallback) |
| `FACE_CAM`, `SCENE_CAM` | OpenCV camera indices for the face and the objects (screen mode) |
| `WEBCAM_INDEX` | the face camera in room mode |
| `BOARD_A_PORT`, `BOARD_B_PORT` | serial ports of the bedside unit and the pager. If they come up swapped, Blick notices by MAC address and swaps them back |
| `NEAR_MM`, `LEAVE_MM` | distance that counts as someone at the bed (default 900 and 1000 mm) |
| `ESCALATE_S` | seconds before an unanswered page is also said out loud (default 20) |

Flash the boards once. Each board's `PEER` MAC in `firmware/*/project.yaml` must be the other board's MAC (the `whoami` action prints it).

```sh
export PATH="$PWD/.venv/bin:$PATH"
cd firmware
atech build bedside && atech upload bedside --port /dev/cu.usbmodemXXXX
atech build pager   && atech upload pager   --port /dev/cu.usbmodemYYYY
```

Start Blick:

```sh
python -m app.screen_main     # screen mode, open http://127.0.0.1:8000/look
python -m app.main            # room mode, dashboard at http://127.0.0.1:8000/
```

On `/look`: **F** full screen, **C** calibrate (follow the yellow dot with your eyes, head still), **D** drift fix (look at the centre dot), **G** show or hide the gaze point, **P** pause.

Checks: `python -m app.gaze --seconds 10` (camera and fps), `python -m app.intent --selftest` (intent rules), `python -m app.intent --lookaround 60` (60 s of natural looking around should trigger nothing).

## Code

| File | Job |
|---|---|
| `app/gaze.py` | camera thread, MediaPipe features and blink signal |
| `app/screengaze.py` | screen calibration: eyes to a point on the screen |
| `app/scenecam.py` | object camera: YOLOE finds and tracks objects |
| `app/namer.py` | Claude: object crop to product name |
| `app/phrases.py` | Claude: object to Swedish word, question and request |
| `app/calib.py` | room mode: per-person gaze classifier |
| `app/intent.py` | looking vs asking, double blink, per-person learning |
| `app/voice.py` | Swedish voice, cache, PCM streaming to the board |
| `app/board.py` | one worker thread per board: actions and events |
| `app/router.py` | speak out loud or page, wait for "Kommer", escalate |
| `app/main.py`, `app/screen_main.py` | room mode and screen mode |
| `app/server.py`, `app/static/` | dashboard (`/`) and the screen view (`/look`) |
| `firmware/bedside`, `firmware/pager` | Atech firmware, ESP-NOW link |

## Not built yet

- Blickspråk, the longer gaze grammar (sequences such as "photo of Erik, then phone" meaning "Kan du ringa Erik?"). Only the eye-pointing pattern is in.
- Setting up a room from one photo with Claude. Screen mode uses YOLO plus Claude per object instead; room mode reads `targets.yaml`.
- A separate switch for the patient.
