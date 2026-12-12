# Blick: build brief (Fixathon Skåne, Saturday 12 Dec 2026)

You are the coding agent for Team 5 at Fixathon Skåne (Norrsken's "Prompt What Matters"), Physical AI track 1 (Atech). **The team switched idea at about 12:00.** Code freeze 16:30. Submission closes 17:45. Read this whole file, then do "First steps" (section 9) in order.

`BRIEF-sjalv.md` is the old idea. Ignore it, except that its section 3 (Atech facts) and section 5 (ESP-NOW rules) are still correct and are repeated below.

Team: Furat (LOIs, pitch), Ahmad (ML: gaze and intent), David (Atech firmware, ESP-NOW), Charlie (design: dashboard, pager look, deck, video). Several of them may run their own session with this brief and work on their own part.

## 1. What we build

**Blick**: a person who can only move their eyes (ALS, locked-in syndrome, high spinal cord injury, severe CP, Rett syndrome, intubated ICU patients) asks for real things in the room by looking at them. No screen in front of the face, no headset, no symbols to learn: the room is the keyboard.

- A webcam faces the person. MediaPipe tracks gaze and blinks locally on the laptop.
- 4 to 6 targets around the "bed": real objects (water glass, blanket, phone, TV remote) and printed cards (TOALETT, ONT, VÄND MIG). One extra target is the caregiver's chair.
- **The AI separates looking from asking** (the "Midas touch" problem in gaze interfaces). Signals: dwell, repeated returns, and the eye-pointing pattern object, then caregiver, then object again, which families already read by hand.
- Blick confirms before acting: "Vill du ha vatten? Blinka två gånger." A double blink means yes.
- If someone is at the bedside (distance sensor), Blick says the request aloud. If nobody is there, it pages the caregiver's pager (board B) over ESP-NOW. The caregiver taps "Kommer" and the person hears and sees "Hjälp kommer".
- Claude sets up the room from one photo: which objects are there, where, and a natural Swedish request for each.
- Blick learns this person's own "I want" pattern from confirmed and rejected requests.
- **Blickspråk** (section 4b): a small gaze grammar. Sequences of looks, blinks and a switch press become sentences ("glass, you, glass" = "Kan du ge mig vattnet?"). Five targets give about 14 messages, which is why webcam-grade gaze is enough.

Context for README and deck (not for code): today, eye pointing and E-Tran boards need a caregiver who is watching and guessing. Tobii Dynavox (Swedish, the world leader) makes screen-based eye-gaze AAC: the person looks at symbols on a screen mounted in front of the face. Research has tried gaze selection of real objects (a 2016 locked-in study used a static image; robot-arm studies use head-mounted eye trackers, which are expensive and which some people cannot tolerate). Blick uses an ordinary webcam, real objects, and closes the loop to a caregiver.

## 2. Hardware

- **Webcam** (USB, or the laptop's own) facing the person at 50 to 80 cm, slightly below eye level. Light from the front (a lamp), no window behind the person. Never move it after calibration.
- **Targets**: spread wide, at least 30 degrees apart as seen from the person's eyes (at 1 m that is about 55 cm apart). Use two heights, because vertical separation helps a lot. Demo layout: the centre plus four corners, the most separable layout for webcam gaze:

| | | |
|---|---|---|
| left high: photo of "Erik" (family) | | right high: ONT card |
| | centre: the caregiver's seat, behind the laptop (the distance sensor points here) | |
| left low: glass of water | | right low: phone |

- **Patient switch**: a second button module under Anna's hand. Many people with ALS or a high spinal cord injury keep one reliable movement (a finger, the cheek, a foot), and switch access is standard in AAC. If the kit has no second button, skip the switch rules in 4b.
- **Setup photo**: a phone photo of the bedside from the person's viewpoint, uploaded on the /setup page. Fallback: type the targets in `targets.yaml`.

Ask the user which board model they have (`atech list-boards`, probably `14port`) and which module sits in which port. Never assume ports. After every change to `modules:` run `atech view <dir>` and ask them to compare with the real board.

### Board A: bedside unit (USB-C to the laptop)

| Module | Instance | Suggested ports | Job |
|---|---|---|---|
| speaker | speaker | [1, 2] | question and request voice (if PCM streaming is good enough) and chimes |
| st7735_tft | screen | [3, 4] | "VATTEN?", "Skickat", "Hjalp kommer" |
| neopixel | grid | 5 | dwell progress (fills pixel by pixel), state colour |
| button | care | 6 | caregiver at the bed: tap = done/reset, long press = pause Blick |
| button | switch | 9 (ask) | Anna's switch: tap, double tap, hold (section 4b) |
| distance_sensor | bedside | 7 | points at where a caregiver stands: someone there means speak aloud, empty means page |

### Board B: caregiver pager (power bank, no laptop)

st7735_tft (if there is a second one), neopixel, button, speaker. Put it across the table for the demo ("the corridor").

## 3. Atech facts (verified from the SDK; still run `atech guide` and `atech guide protocol` yourself)

- The SDK is installed in `.venv` (Python 3.14). Commands: `list-boards`, `list-modules`, `info <module>`, `new <name> --board 14port`, `describe`, `view`, `validate`, `build`, `upload`, `check`, `monitor`, `send`, `ports`, `free-port`.
- A project is one `project.yaml`: `modules:` plus a `code:` block with `globals`, `setup`, `loop` (C++, Arduino core 2.0 on ESP32-S3).
- The first `atech build` downloads the ESP32 compiler, about 2.4 GB. If it has not run yet, start it now.
- Protocol: one JSON object per line over the board's native USB serial port. Event from the board: `{"type":"event","payload":{"event_type":"sensor|button|state|log","key":"...","value":...}}`. Action to the board: `{"action":"<key>","value":"<string>"}`. Every action gets exactly one ack. **Lines are capped at 4096 characters. Wait for each ack before sending the next action.**
- Python: `from atech import Board`; `with Board.connect(port=...) as board:`; `board.call(key, value)` waits for the ack (raises `ActionRejected` / `NoAcknowledgement`); `board.events(keys=[...])`; `board.latest(key)`.
- **Only one program can hold a board's port.** The Python app must be the only thing talking to board A: close atech.dev tabs, stop `atech monitor`. `atech free-port` releases a stuck port.
- Custom event from C++: print one JSON line with `Serial.printf(...)`. Custom action: `if (atech_action == "x") { ...; atechDone(); }`. Helpers: `atechNum(json, "field", fallback)`, `atechFail("why")`. `atech_value` is a `String`.
- Rules: never read `Serial` yourself; never block `loop` (use `millis()` or `EveryTimer t; if (t.ready(500)) {...}`); call each edge function (`wasPressed`, `getGesture`) in one place only; event keys come from instance names.
- Module APIs (confirm with `atech info <id>` and `atech describe <dir>`):
  - **speaker**: action `speaker_play_pcm` = base64 16-bit mono PCM at 16 kHz, **at most about 3000 base64 characters per action, and it blocks until that chunk has played**. Also `speaker_play_rtttl`, `speaker_set_volume` (0.3 to 0.5), `speaker_stop`. C++: `speaker.playNote(NOTE_C5, 90)` (2 to 4 note motifs), `playTone`, `playRTTTL`. Never Arduino `tone()`.
  - **neopixel**: actions `<inst>_fill {r,g,b}`, `<inst>_pixel {index,r,g,b}`, `<inst>_clear`. C++: `setPixel(i,r,g,b)`, `setAll`, `clear`, then **`show()`**. Brightness capped at 20%.
  - **button**: event key = instance name, 1 on press, 0 on release. C++: `getGesture()` returns `GESTURE_TAP` (400 ms after release) / `GESTURE_LONG_PRESS`; `setColor(r,g,b)`, `off()`. Do not mix `wasPressed()` and `getGesture()` on one button.
  - **distance_sensor**: event `<inst>_min_distance` every 500 ms in mm (32767 = nothing in range). C++: `getMinDistance()`, edge-trigger with hysteresis (enter below X, leave above X + 100).
  - **st7735_tft**: canvas mode `clear()`, `setCursor`, `setTextSize`, `setTextColor`, `print(oneArg)`, `displayText(text, x, y, size, color)`, then `display()`. Colours `ST7735_TFT::COLOR_*`. Test å, ä, ö early; if the font mangles them, send ASCII ("HJALP").

## 4. Laptop software (Python, one process)

Install into the existing `.venv`: `pip install mediapipe opencv-python numpy fastapi uvicorn anthropic python-dotenv`.

Checked this morning: mediapipe 1.4.0 installs on Python 3.14 and loads the FaceLandmarker. **Only the Tasks API exists; there is no `mp.solutions`.** Model file (3.7 MB, download into `models/`): `https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task`

```
BRIEF.md                 this file
README.md                what it is, privacy, how to run
.env                     ANTHROPIC_API_KEY, WEBCAM_INDEX, BOARD_A_PORT, BOARD_B_PORT (gitignored)
targets.yaml             fallback target list
models/face_landmarker.task
firmware/bedside/project.yaml
firmware/pager/project.yaml
app/
  main.py                starts everything
  gaze.py                camera thread + MediaPipe, feature vector and blink signal per frame
  calib.py               per-person calibration and the gaze-to-target classifier
  intent.py              looking vs asking, double-blink confirm, per-person learning
  grammar.py             Blickspråk: token stream to commands (section 4b)
  grammar.yaml           the rules, written over target types, not specific objects
  scene.py               Claude: photo to targets and Swedish phrases
  voice.py               Swedish TTS, phrase cache, PCM chunking
  board.py               one worker thread owns board A: action queue, event reader
  router.py              speak aloud or page, wait for "Kommer", escalate
  server.py              FastAPI + WebSocket: / (dashboard), /setup
  static/
data/people/anna.jsonl   request log with gaze features and outcome (no images)
```

### gaze.py

- `cv2.VideoCapture(index, cv2.CAP_AVFOUNDATION)`, keep only the latest frame. The terminal app (Cursor, Terminal) needs Camera access in System Settings > Privacy & Security.
- FaceLandmarker in VIDEO mode: `vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=...), running_mode=vision.RunningMode.VIDEO, num_faces=1, output_face_blendshapes=True, output_facial_transformation_matrixes=True)`; `detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), ts_ms)` with strictly increasing timestamps.
- Feature vector per frame:
  - the 8 eye-look blendshapes: `eyeLookInLeft`, `eyeLookOutLeft`, `eyeLookUpLeft`, `eyeLookDownLeft` and the same four for Right;
  - iris position inside each eye: iris centres are landmarks 468 and 473 (478 landmarks with iris); eye corners 33/133 and 362/263; lids 159/145 and 386/374. Normalise by eye width and height;
  - head yaw, pitch, roll from the rotation part of the facial transformation matrix.
- Blink signal: `eyeBlinkLeft`, `eyeBlinkRight`.
- Light smoothing (EMA). Target at least 15 fps; report the real fps.

### calib.py

- For each target in order: the board screen and voice say "Titta på vattenglaset", record 2.5 s, drop the first 0.5 s (eye travel). About 60 samples per target, plus samples for "somewhere else" (look around freely for 5 s).
- Classifier in numpy: standardise features, k-NN (k = 7) or nearest centroid. Output per frame: target id plus confidence, or `none` when the distance to the nearest target is above a threshold learned from the calibration spread.
- Save to `data/calib.json`. A full recalibration must take under 30 s. Add a one-target "drift fix" (look at the glass for 2 s, shift the offsets).
- Test: look at each target 5 times in random order; report the hit rate. Aim for 90% or better with 4 targets before moving on.

### intent.py (the AI story: looking is not asking)

- Fixation = same target for at least 300 ms. Keep a 10 s window per target.
- Sequences (glass, you, glass) are handled by the grammar in 4b. intent.py supplies the fixation and blink tokens and the single-target rules below.
- Ask when any of these holds (start values, tune on the team):
  - one fixation of 2.0 s or longer;
  - 3 or more returns to the same target within 8 s with 1.5 s total;
  - the eye-pointing pattern: target, then the caregiver target, then the same target, within 4 s.
- Then state ASK: voice "Vill du ha vatten? Blinka två gånger för ja." Grid pulses yellow, screen "VATTEN?".
- Double blink = two blinks (blink score above 0.5 for 80 to 500 ms) within 1.2 s, inside a 5 s window. Ignore the first 300 ms after the question ends. No double blink in 5 s: "Okej." and a 5 s cooldown on that target.
- **Acceptance test: a person looks around the room naturally for 60 s and nothing triggers.** Run it and report the number of false triggers.
- Learning: log every ASK with its features (dwell, returns, pattern, time of day) and the outcome (yes, no, timeout) to `data/people/anna.jsonl`. With 10 or more outcomes, fit a small logistic regression per person and use it instead of the fixed rules. Seed about two weeks of plausible history, label it "demodata" in the UI, and show "Blick har lärt sig Annas mönster" with the 2 or 3 strongest signals.

### 4b. grammar.py: Blickspråk (gaze grammar)

Why it matters for the pitch: rule 1 is what developmental psychology calls a protoimperative (Bates, Camaioni and Volterra, 1975): look at the thing, at the adult, back at the thing, meaning "give me". Every person reads it without training; Blick reads it too. Rule 3 is the protodeclarative ("look at that").

Tokens (from intent.py and board A):
- `FIX(t)`: a fixation of at least 300 ms on target t (merge repeats, ignore `none`).
- `BLINK2`: double blink. `CLOSE`: eyes closed 1.5 s or longer.
- `TAP`, `DTAP`, `HOLD`: the patient switch (`switch` button: tap, double tap, held 2 s).

Target types (Claude assigns them at setup, section scene.py): `OBJECT`, `DEVICE` (window, lamp, TV), `PERSON` (the caregiver zone), `CONTACT` (family photo), `PHONE`, `PAIN` (the ONT card).

Rules (X, X2 = OBJECT or DEVICE; P = PERSON; F = CONTACT):

| # | Sequence | Meaning (said aloud or paged) | Confirm |
|---|---|---|---|
| 1 | X, P, X within 4 s | X's `ask_sv`: "Kan du ge mig vattnet?" (a DEVICE: "Kan du öppna fönstret?") | double blink |
| 2 | X, X2, P within 6 s | two things: "Kan du ge mig vattnet och telefonen?" | double blink |
| 3 | P, X, P within 4 s | X's `share_sv`: "Titta, telefonen." | double blink |
| 4 | F, PHONE within 4 s | "Kan du ringa Erik?" | double blink |
| 5 | PAIN | auditory scan: Blick says "Huvudet? Bröstet? Magen? Benen?" one at a time, lighting one grid pixel per option; a double blink picks one: "Jag har ont i magen." Paged with priority (red on the pager) | the scan |
| 6 | X dwell 2 s (intent.py rule) | X's `ask_sv`; paged as "VILL HA: VATTEN" when nobody is at the bed | double blink |
| 7 | P, then BLINK2 | "Tack." | none |
| 8 | the caregiver asks a question (dashboard button "Fråga") | BLINK2 = "Ja.", CLOSE = "Nej.", said aloud | none |
| 9 | FIX(X), then TAP | rule 1 at once, no question (fast mode for experienced users) | the switch |
| 10 | FIX(P), then TAP | "Kan du komma hit?" | the switch |
| 11 | HOLD, anywhere | URGENT: "Anna behöver hjälp nu." Pager red, all lights, resend until COMING | none |
| 12 | DTAP, or CLOSE during a question | cancel / undo the last request | none |
| 13 | rule 1 or 6 for the same X within 2 min after DONE | "Mer vatten, tack." | double blink |
| 14 | stretch: 3+ fixations that match no rule but look deliberate | `claude-haiku-5-5` proposes one sentence from the sequence, the targets and the time of day; always confirmed | double blink |

Engine:
- Keep the tokens of the last 6 s. On each new token, match the rules against the end of the buffer.
- If the current match is also the start of a longer rule, wait up to 1.2 s for the next token before firing.
- Priority: HOLD, then PAIN, then switch rules, then 3-token rules, then 2-token rules, then dwell.
- After a rule fires: clear the buffer and ignore new tokens for 3 s.
- Rules live in `grammar.yaml` and are written over target types, so a new room needs no new rules, only a new setup photo.
- Feedback while composing (like seeing letters while typing): board A's screen shows the tokens so far ("VATTEN > DU"), and the grid lights one pixel per token. The dashboard shows the sentence building up and which rule fired.
- Routing is unchanged (router.py): someone at the bed means say it aloud; nobody means page. Rules 5 and 11 always page as well.
- Acceptance tests: each rule 1, 3, 4, 5 and 11 works 4 times out of 5 for the team's "Anna"; the 60 s look-around test still gives zero triggers.
- Build order: rules 6, 1, 11, 5, 4, then the rest. Rules 1, 4, 5 and 11 are in the demo.

### scene.py (Claude)

- `/setup`: upload one photo of the bedside. `claude-sonnet-5-5`, structured output, schema: `{"targets": [{"id": str, "type": "OBJECT|DEVICE|PERSON|CONTACT|PHONE|PAIN", "name_sv": str, "word": "ASCII, max 8 chars, e.g. VATTEN", "request_sv": "first person, e.g. Jag är törstig. Kan jag få vatten?", "ask_sv": "e.g. Kan du ge mig vattnet?", "share_sv": "e.g. Titta, telefonen.", "more_sv": "e.g. Mer vatten, tack.", "position_hint": "e.g. vänster, bordshöjd"}]}`. Printed cards (ONT, TOALETT) count as targets; Claude reads them. The family photo is a CONTACT; ask the user for the name ("Erik").
- Calibration then walks through those targets in order. Fallback: `targets.yaml`.
- Stretch (only after everything else works): when two requests come within 30 s (VATTEN, then FÖNSTER), `claude-haiku-5-5` turns them into one sentence. Never on the critical path; all fixed phrases are pre-generated.
- Use the claude-api skill for exact SDK usage and structured output.

### voice.py

- `say -v Alva --file-format=WAVE --data-format=LEI16@16000 -o out.wav "Vill du ha vatten?"` gives 16 kHz mono int16 (tested).
- Pre-generate every phrase right after setup.
- Stream to board A in chunks of 2250 raw bytes (3000 base64 characters, about 70 ms each), one `speaker_play_pcm` per chunk, next after the ack.
- **Audio go/no-go now:** play a 3 s sentence through board A. If the gaps make it hard to understand, play voice on the laptop and keep the Atech speaker for chimes. Tell the user which path we took.

### router.py

- After yes: if `bedside_min_distance` is below 900 mm (hysteresis), say `request_sv` aloud on board A. Otherwise send action `page` with the word: board A sends REQUEST over ESP-NOW and the dashboard shows "Skickat till personal".
- When board A reports `staff_coming`: voice "Hjälp kommer.", grid green chase. Log the response time.
- No COMING within 60 s (demo: 20 s): say the request aloud as well and log it as escalated.

### server.py (dashboard: this is how judges see the AI)

- `/`: live camera with eye landmarks, a simple map of the targets with a gaze "spotlight", a probability bar per target, the intent meter filling, and an event log (time, request, spoken or paged, response time). Large and readable from 2 m.
- `/setup`: photo upload, Claude's targets, "Starta kalibrering".
- The submission needs a prototype link: GitHub repo plus a hosted page of the dashboard with demo data and the video.

## 5. ESP-NOW: bedside unit and pager

Why: the request reaches the caregiver without Wi-Fi and without the laptop being in the corridor; Atech told us most teams get 2 boards and to look at ESP-NOW. It compiles in `code:` but nobody has checked it on this board: test it on the hardware first.

Message (packed struct): magic `"BLIK"` (4 bytes), `type`, `word[16]`, `seq`.

| Type | From | Meaning |
|---|---|---|
| 1 REQUEST | bedside | confirmed request, word = VATTEN |
| 2 COMING | pager | caregiver tapped their button |
| 3 DONE | bedside | caregiver tapped done at the bed |
| 4 CANCEL | bedside | person cancelled or Blick paused |

- Pager on REQUEST: grid pulses orange, chime (again every 10 s), screen "VILL HA:" plus the word plus seconds waiting, button lit red. Tap: send COMING, grid green for 3 s, screen "Du kommer".
- Bedside resends REQUEST every 3 s until COMING arrives (max 10 times).
- Board A custom actions: `state`, value `"STATE|WORD|progress"` with STATE in IDLE, FOCUS (grid fills `progress` of 9 pixels in blue), ASK (yellow pulse, screen "WORD?"), SENT (green, "Skickat"), COMING (green chase + motif, "Hjalp kommer"), PAUSE (all off). `page`, value `"WORD"`: send REQUEST and start the resend timer. Board A emits `staff_coming` when COMING arrives.

Rules:
- Arduino core 2.x callback: `void onRecv(const uint8_t *mac, const uint8_t *data, int len)`.
- The callback runs in the Wi-Fi task: only copy the message into a static buffer and set a volatile flag. Handle it in `loop`. Never touch speaker, grid or screen inside the callback.
- `WiFi.mode(WIFI_STA)`, no `WiFi.begin()`. Peer channel 0 = current channel. Set the channel explicitly on both boards only if messages do not arrive.
- Other teams use ESP-NOW in the same room: drop every message without our magic and length.
- Start with broadcast (`FF:FF:FF:FF:FF:FF`), then switch to unicast with the other board's MAC (printed at boot as event `mac`), because unicast gets link-layer retries.

Scaffold for board A (merge with the rest of its code; the pager mirrors it):

```yaml
code:
  globals: |
    #include <WiFi.h>
    #include <esp_now.h>
    static uint8_t PEER[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};  // later: the pager's MAC
    struct __attribute__((packed)) Msg { char magic[4]; uint8_t type; char word[16]; uint32_t seq; };
    enum { REQUEST = 1, COMING = 2, DONE = 3, CANCEL = 4 };
    static volatile bool rxReady = false;
    static Msg rxMsg;
    static char curWord[16] = "";
    void onRecv(const uint8_t *mac, const uint8_t *data, int len) {
      if (len != (int)sizeof(Msg) || memcmp(data, "BLIK", 4) != 0) return;
      memcpy((void *)&rxMsg, data, sizeof(Msg));
      rxReady = true;
    }
    void sendMsg(uint8_t type) {
      static uint32_t seq = 0;
      Msg m = {};
      memcpy(m.magic, "BLIK", 4);
      m.type = type; m.seq = ++seq;
      strncpy(m.word, curWord, sizeof(m.word) - 1);
      esp_now_send(PEER, (const uint8_t *)&m, sizeof(m));
    }
  setup: |
    WiFi.mode(WIFI_STA);
    if (esp_now_init() == ESP_OK) {
      esp_now_register_recv_cb(onRecv);
      esp_now_peer_info_t peer = {};
      memcpy(peer.peer_addr, PEER, 6);
      peer.channel = 0;
      peer.encrypt = false;
      esp_now_add_peer(&peer);
    }
    Serial.printf("{\"type\":\"event\",\"payload\":{\"event_type\":\"log\",\"key\":\"mac\",\"value\":\"%s\"}}\n", WiFi.macAddress().c_str());
  loop: |
    if (rxReady) {
      rxReady = false;
      if (rxMsg.type == COMING) {
        speaker.playNote(NOTE_E5, 90);
        speaker.playNote(NOTE_G5, 120);
        Serial.println("{\"type\":\"event\",\"payload\":{\"event_type\":\"state\",\"key\":\"staff_coming\",\"value\":1}}");
      }
    }
    // + state and page action handlers, grid animation with millis(), REQUEST resend timer, care button gestures
```

Fallback if ESP-NOW does not work by 14:30: plug the pager into the laptop as well and relay through Python (one `Board.connect(port=...)` per board). The demo looks the same; say so honestly if asked.

## 6. Privacy and safety (README, deck, and enforced in code)

- The face video never leaves the laptop and is never stored: MediaPipe runs locally. Only the setup photo of the objects goes to Claude, once.
- The pager and the log show words only, never images.
- Long press on the care button pauses Blick (camera off, grid off). Blick never acts without a double-blink yes.
- It is a communication aid, not a medical alarm: it does not replace the call bell.

## 7. Demo script (6 minutes at the table, and the 45 to 60 s video)

Roles: one teammate is "Anna" in a chair (the bed), head still, no glasses if possible. One teammate is the nurse with the pager across the table.

1. Open: "Anna har ALS. Hon kan inte prata eller röra händerna. Hon kan röra ögonen."
2. Setup (done beforehand, show the result): one photo, Claude found the glass, the blanket, the phone and the TOALETT card.
3. Anna looks around the room. Nothing happens: looking is not asking.
4. The nurse sits at the bed (centre seat, the distance sensor sees them). Anna looks at the glass, at the nurse, back at the glass. The screen shows "VATTEN > DU > VATTEN"; Blick asks, she blinks twice, Blick says "Kan du ge mig vattnet?"
5. Anna looks at Erik's photo, then the phone: "Kan du ringa Erik?"
6. The nurse leaves for "the corridor" with the pager. Anna looks at the ONT card; Blick scans "Huvudet? Bröstet? Magen?" and she blinks twice at "Magen". The pager turns red: "ONT: MAGE". The nurse taps; the bedside plays the motif and says "Hjälp kommer." The dashboard shows the response time.
7. If there is time: Anna holds the switch, an urgent page.
8. Dashboard: the rule that fired for each request, "Blick har lärt sig Annas mönster" (demodata), and "the face video never leaves the room".
9. Close: "Eye gaze used to need a screen in front of your face. Blick puts it in the room."

The video must show the Atech hardware in action, with a voiceover.

## 8. Timeline

| Time | Goal | Owner |
|---|---|---|
| 12:00 to 12:30 | deps and model installed; gaze features printing at 15+ fps; both boards flashed; ESP-NOW broadcast ping; audio go/no-go | Ahmad, David |
| 12:30 | Lunch in shifts | all |
| 13:30 | Calibration + classifier, 90% on 4 targets; dashboard v0 | Ahmad, Charlie |
| 14:30 | Intent + double blink + board A states + pager round trip; grammar rules 6, 1, 11; 60 s look-around test passes; 30 s clip filmed for LOI outreach | all; Furat films |
| 15:00 | Grammar rules 5 and 4, composing feedback on the screen | Ahmad, David |
| 15:30 | Claude setup, distance routing, learning log + demodata, dashboard polish | Ahmad, Charlie |
| 16:30 | **Code freeze.** Rehearse the demo three times | all |
| 16:30 to 17:30 | Video, deck, README, GitHub, hosted dashboard page | Charlie, Furat |
| 17:45 | Submitted: deck, video, prototype link | Furat |

## 9. Fallbacks

| Problem | Fallback |
|---|---|
| Gaze too noisy | 4 targets at the corners (left high, left low, right high, right low) or 3 in a row, spread wider; allow a small head turn (head pose is a strong feature) |
| Bad lighting or reflections | a lamp in front of the face; Anna without glasses |
| Double blink flaky | long blink (eyes closed 1 s) = yes, or look at a green JA card for 1.5 s |
| False triggers in the look-around test | raise dwell to 2.5 s; require the eye-pointing pattern |
| Voice over USB choppy | voice on the laptop; Atech speaker plays chimes only |
| ESP-NOW fails | pager on the laptop too, relay in Python |
| Claude setup slow or wrong | `targets.yaml` |
| Webcam not found | try other indices; iPhone via Continuity Camera |
| å/ä/ö broken on the small display | ASCII on the board |

## 10. First steps (do now, in order)

1. Ask the user: board model; which module is in which port on board A and on board B; the webcam index; whether the 2.4 GB compiler download has already run. `.env` already exists; never print or commit its values.
2. Install the Python deps, download the face model, write `gaze.py` as a smoke test that prints fps, the 8 eye-look blendshapes and head yaw/pitch while someone looks left, right, up, down. Report the fps.
3. Firmware: bedside and pager with the ESP-NOW scaffold, broadcast ping first; `atech validate`, `atech view`, upload, `atech check`, read the `mac` events.
4. Audio go/no-go (section 4) and report the result.
5. Calibration and classifier (section 4), then intent.

Commit often. Report progress in one or two lines at each milestone, and say plainly when something did not work.
