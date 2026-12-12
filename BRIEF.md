# Själv: build brief (Fixathon Skåne, Saturday 12 Dec 2026)

You are the coding agent for Team 5 at Fixathon Skåne (Norrsken's "Prompt What Matters"), Physical AI track 1 (Atech). Building starts 11:00. Code freeze 16:30. Submission closes 17:45. Read this whole file first, then do "First 30 minutes" (section 10) in order.

Team: Furat (LOIs, pitch), Ahmad (ML, vision loop), David (Atech firmware, ESP-NOW), Charlie (design: tablet view, staff view, deck, video). Several of them may run their own session with this brief and work on their own part.

## 1. What we build

**Själv** ("Jag kan själv"): a device above the kitchen counter that guides an adult with an intellectual disability (LSS) through an everyday routine. Demo routine: making a sandwich.

- It says the next step (voice), shows it (LED per step, small display, picture on an iPad next to it).
- A camera plus a vision model checks that each step is actually done, catches skipped or wrong-order steps, and celebrates at the end.
- It gives less help as the person learns (fading support levels per step).
- A Hjälp button alerts a separate staff unit in another room over ESP-NOW. Staff never see images, only "step 4, needs help".

Context for README and deck (not for code): about 81,000 people in Sweden have LSS support. Parents' biggest fear is "what happens when I'm gone?". Existing aids (MEMOplanner, picture schedules) remind on a schedule but cannot see whether a step was done. Atech gives bonus points for education (our angle: "a teacher that makes itself unnecessary", first pilot in the training flat of an anpassad gymnasieskola) and for letters of intent.

## 2. Hardware

Atech kit: ESP32-S3 boards (we have 2), Speaker, LED Grid (3x3 NeoPixel), small Color Display (st7735_tft, 160x80), Button (V2 has an RGB light), Distance Sensor (VL53L5CX, 8x8 time-of-flight), Knob and more. **Not available: Big Screen and Camera module.**

Ours: a USB webcam on the laptop (fallback: iPhone via Continuity Camera), an iPad or phone for step pictures, a USB power bank for board B.

Ask the user which board model they have (`atech list-boards`, probably `14port`) and which module sits in which port. Never assume ports. After every change to `modules:` run `atech view <dir>` and ask them to compare with the real board.

### Board A: kitchen unit (USB-C to the laptop)

| Module | Instance | Suggested ports | Job |
|---|---|---|---|
| speaker | speaker | [1, 2] | voice (if PCM streaming is good enough) and chimes |
| st7735_tft | screen | [3, 4] | "Steg 3 av 6" plus one big word |
| neopixel | grid | 5 | one LED per step |
| button | help | 6 | tap = Hjälp, long press = pause (camera off) |
| distance_sensor | hands | 7 | points down at the counter: hands present means camera active |

### Board B: staff unit (power bank, no laptop)

neopixel, button, speaker, and st7735_tft if there is a second display. Mount it across the table for the demo ("the staff room").

## 3. Atech facts (verified from the SDK; still run `atech guide` and `atech guide protocol` yourself)

- `pip install atech` (Python 3.10+). Commands: `list-boards`, `list-modules`, `info <module>`, `new <name> --board 14port`, `describe`, `view`, `validate`, `build`, `upload`, `check`, `monitor`, `send`, `ports`, `free-port`.
- A project is one `project.yaml`: `modules:` plus a `code:` block with `globals`, `setup`, `loop` (C++, Arduino core 2.0 on ESP32-S3).
- **The first `atech build` downloads the ESP32 compiler, about 2.4 GB.** Start it in the first minutes on good Wi-Fi (eduroam is fine for the laptop).
- Protocol: one JSON object per line over the board's native USB serial port. Event from the board: `{"type":"event","payload":{"event_type":"sensor|button|state|log","key":"...","value":...}}`. Action to the board: `{"action":"<key>","value":"<string>"}`. Every action gets exactly one ack. **Lines are capped at 4096 characters. Wait for each ack before sending the next action.**
- Python: `from atech import Board`; `with Board.connect(port=...) as board:`; `board.call(key, value)` waits for the ack (raises `ActionRejected` / `NoAcknowledgement`); `board.events(keys=[...])`; `board.latest(key)`.
- **Only one program can hold a board's port.** The Python app must be the only thing talking to board A: close atech.dev tabs, stop `atech monitor`. `atech free-port` releases a stuck port.
- Custom event from C++: print one JSON line with `Serial.printf(...)`. Custom action: `if (atech_action == "x") { ...; atechDone(); }`. Helpers: `atechNum(json, "field", fallback)`, `atechFail("why")`. `atech_value` is a `String`.
- Rules: never read `Serial` yourself; never block `loop` (use `millis()` or `EveryTimer t; if (t.ready(500)) {...}`); call each edge function (`wasPressed`, `getGesture`) in one place only; event keys come from instance names.
- Module APIs (confirm with `atech info <id>` and `atech describe <dir>`):
  - **speaker**: action `speaker_play_pcm` = base64 16-bit mono PCM at 16 kHz, **at most about 3000 base64 characters per action, and it blocks until that chunk has played**. Also `speaker_play_rtttl`, `speaker_set_volume` (0.3 to 0.5 is comfortable), `speaker_stop`. C++: `speaker.playNote(NOTE_C5, 90)` (2 to 4 note motifs), `playTone`, `playRTTTL`. Never Arduino `tone()`.
  - **neopixel**: actions `<inst>_fill {r,g,b}`, `<inst>_pixel {index,r,g,b}`, `<inst>_clear`. C++: `setPixel(i,r,g,b)`, `setAll`, `clear`, then **`show()`**. Brightness capped at 20%.
  - **button**: event key = instance name, 1 on press, 0 on release. C++: `getGesture()` returns `GESTURE_TAP` (400 ms after release) / `GESTURE_LONG_PRESS`; `setColor(r,g,b)`, `off()`. Do not mix `wasPressed()` and `getGesture()` on one button.
  - **distance_sensor**: event `<inst>_min_distance` every 500 ms in mm (32767 = nothing in range). C++: `getMinDistance()`, edge-trigger with hysteresis (enter below X, leave above X + 100).
  - **st7735_tft**: canvas mode `clear()`, `setCursor`, `setTextSize`, `setTextColor`, `print(oneArg)`, `displayText(text, x, y, size, color)`, then `display()`. Colours `ST7735_TFT::COLOR_*`. **Test å, ä, ö early**; if the built-in font mangles them, send ASCII to the board ("SMOR").

## 4. Laptop software (Python 3.11, one process)

```
sjalv/
  BRIEF.md                 this file
  README.md                what it is, privacy, how to run
  .env                     ANTHROPIC_API_KEY, WEBCAM_INDEX, BOARD_A_PORT (gitignored)
  firmware/kitchen/project.yaml
  firmware/staff/project.yaml
  app/
    main.py                starts everything
    board_a.py             one worker thread owns board A: action queue (PCM chunks, show_step, staff_alert), each sent after the previous ack; event reader
    camera.py              OpenCV capture, latest frame only, resize to about 768 px wide, JPEG quality about 75, memory only
    vision.py              Claude call, structured JSON result
    coach.py               routine state machine, mistakes, stuck timer, fading
    voice.py               Swedish TTS, phrase cache, PCM chunking
    server.py              FastAPI + WebSocket: /tablet, /staff, /teach (stretch)
    routines/smorgas.yaml
    static/                tablet.html, staff.html, step pictures
  data/people/maria.json   support levels and history (no images)
```

### Voice

- macOS has a Swedish voice. Tested: `say -v Alva --file-format=WAVE --data-format=LEI16@16000 -o out.wav "Ta fram smöret."` gives 16 kHz mono int16, about 1.5 s for that sentence.
- Pre-generate every fixed phrase at startup. Generate the vision model's free-text "say" on the fly.
- Stream to board A in chunks of 2250 raw bytes (= 3000 base64 characters, about 70 ms of audio each), one `speaker_play_pcm` per chunk, next one after the ack.
- **Audio test at 11:45 (go/no-go):** play a 3-second sentence and listen. If the gaps between chunks make it hard to understand, play the voice from the laptop or iPad speaker and keep the Atech speaker for chimes (`playNote` motifs). Tell the user which path we took.

### Vision check

- Model: `claude-haiku-5-5` for the per-frame check. If it misjudges steps in testing, compare `claude-sonnet-5-5` on accuracy and latency. Use the claude-api skill for exact SDK usage and structured output.
- When: while hands are present (`min_distance` below a threshold calibrated against the empty counter), check every 2 s, plus one check right after the hands leave (the scene is unoccluded then). At most one request in flight. Drop stale frames.
- Input: the current frame, the full routine, the current step index, what "done" looks like for the current and the previous step.
- Output (enforce the schema): `{"done": bool, "confidence": 0..1, "skipped_step": int|null, "wrong_order": bool, "problem": string|null, "say": "Swedish, max 12 words"}`.
- Advance a step on done with confidence ≥ 0.9 once, or ≥ 0.75 twice in a row.
- Rules for "say" (cognitive accessibility): one instruction at a time, short concrete words, positive tone, never scold, say the person's name now and then. Example: "Bra, Maria! Nu smöret."

### Demo routine (routines/smorgas.yaml)

Six steps, one LED each, all visible from above:

1. Ta fram en tallrik.
2. Lägg en brödskiva på tallriken.
3. Bred smör på brödet.
4. Lägg på en ostskiva.
5. Lägg tillbaka smöret och osten i kylen. (A box on the table is the fridge.)
6. Klart! Ställ tallriken på bordet.

Each step has: `say`, `cue` (short version), `done_when` (what the camera should see), `picture`, `word` (for the display), `common_mistakes`.

Mistakes the demo must catch: cheese before butter ("Vänta lite. Smöret först.") and butter left out ("Smöret ska tillbaka i kylen.").

### Fading support

- Level 0: full voice + picture + LED. Level 1: short cue ("Vad kommer nu?") + LED. Level 2: LED only. Level 3: silent, help only when stuck (20 s in the demo, 2 min for real).
- Up one level after 3 independent completions of that step; down one after a miss or a help press.
- Seed 14 days of history for "Maria" so the staff view shows support fading over time. Label it "demodata" in the UI.

### Board A custom actions and states

- `show_step`, value `"i|n|state|WORD"`: done steps green, current step slow blue pulse (millis), state `warn` = current LED orange, state `done` = green chase + motif C5 E5 G5. Display: "Steg i av n" and WORD.
- `staff_alert`, value `"step|total|WORD"`: send a STUCK message over ESP-NOW (section 5).
- Board A keeps the current step, total and word in globals so the Hjälp button can send them without the laptop.

### Web views

- `/tablet` (iPad next to the device): one big picture of the current step and one sentence. Large type, high contrast.
- `/staff`: live event list (step done, help, staff coming, routine done) and the support-level chart per step. **Never images.**
- `/teach` (stretch, only if everything else works by 15:00): staff film the routine once on a phone; sample about 1 frame/s, max 20 frames, `claude-sonnet-5-5` turns it into the routine YAML.
- The submission needs a prototype link: GitHub repo plus a hosted page (e.g. Lovable) of the staff view with demo data and the video.

## 5. ESP-NOW: kitchen unit and staff unit

Why: help when the person asks for it, without Wi-Fi (many LSS homes lack it), without images, and without the laptop (if the laptop dies, Hjälp still works). Atech told us most teams get 2 boards and to look at ESP-NOW, so the Atech people will look for it. ESP-NOW compiles in `code:` (the SDK guide says so) but the SDK generates nothing for it and nobody has checked it on this board: test it on the hardware early.

Messages, a packed struct: magic `"SJLV"` (4 bytes), `type`, `step`, `total`, `word[16]`, `seq`.

| Type | From | Meaning |
|---|---|---|
| 1 HELP | kitchen | Hjälp tapped |
| 2 STUCK | kitchen | laptop sent `staff_alert` (no progress for the stuck time) |
| 3 COMING | staff | staff tapped their button |
| 4 DONE | kitchen | routine finished (positive notice) |

Flow: Hjälp tapped on board A, then board A sends HELP itself (the laptop also sees the `help` button event and logs it). Board B pulses its grid orange, plays a chime, shows "HJALP: steg 4 SMOR", lights its button red. Staff tap: board B sends COMING, its grid goes green for 3 s. Board A plays a chime and prints event `staff_coming`; the laptop says "Personalen kommer snart." and logs it on /staff. Board A resends HELP every 3 s until COMING arrives (max 5 times).

Rules:
- Arduino core 2.x callback signature: `void onRecv(const uint8_t *mac, const uint8_t *data, int len)`.
- The callback runs in the Wi-Fi task: only copy the message into a static buffer and set a volatile flag. Handle it in `loop`. Never touch speaker, grid or screen inside the callback.
- `WiFi.mode(WIFI_STA)`, no `WiFi.begin()`. Unconnected boards sit on channel 1; set the channel explicitly on both boards only if messages do not arrive. Peer channel 0 = current channel.
- Other teams will use ESP-NOW in the same room: drop every message without our magic and length.
- Start with broadcast (`FF:FF:FF:FF:FF:FF`) to get it working. Then switch to unicast with the other board's MAC (printed at boot as event `mac`, read it with `atech monitor`), because unicast gets link-layer retries and broadcast does not.

Scaffold for board A (merge with the rest of its code; board B mirrors it):

```yaml
code:
  globals: |
    #include <WiFi.h>
    #include <esp_now.h>
    static uint8_t PEER[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};  // later: board B's MAC
    struct __attribute__((packed)) Msg { char magic[4]; uint8_t type, step, total; char word[16]; uint32_t seq; };
    enum { HELP = 1, STUCK = 2, COMING = 3, DONE = 4 };
    static volatile bool rxReady = false;
    static Msg rxMsg;
    static uint8_t curStep = 1, curTotal = 6;
    static char curWord[16] = "";
    void onRecv(const uint8_t *mac, const uint8_t *data, int len) {
      if (len != (int)sizeof(Msg) || memcmp(data, "SJLV", 4) != 0) return;
      memcpy((void *)&rxMsg, data, sizeof(Msg));
      rxReady = true;
    }
    void sendMsg(uint8_t type) {
      static uint32_t seq = 0;
      Msg m = {};
      memcpy(m.magic, "SJLV", 4);
      m.type = type; m.step = curStep; m.total = curTotal; m.seq = ++seq;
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
    AtechGesture g = help.getGesture();
    if (g == GESTURE_TAP) { sendMsg(HELP); }
    if (g == GESTURE_LONG_PRESS) { /* toggle pause: tell the laptop with an event, button light off */ }
    // + show_step and staff_alert handlers, LED pulse with millis(), HELP resend timer
```

Fallback if ESP-NOW does not work by 14:30: plug board B into the laptop as well and relay through Python (one `Board.connect(port=...)` per board). The demo looks the same; say so honestly if asked.

## 6. Privacy and safety (README, deck, and enforced in code)

- The camera is only active while hands are at the counter; board A's button light shows when it is.
- Frames are processed in memory and discarded. Nothing is stored. The staff view shows step events only.
- Long press on Hjälp pauses everything (camera off). The person is in control.
- Background for the pitch: IMY fined Gnosjö kommun SEK 200,000 for a live camera aimed at an LSS resident's bedroom, even without recording. Själv is switched on by the person, aimed at the worktop, stores nothing, and staff never see images.
- v1 has no stove and no sharp knives (butter knife only).

## 7. Demo script (6 minutes at the table, and the 45 to 60 s video)

1. Open: a parent's words, "Vad händer när jag är borta?"
2. A judge steps up; the distance sensor wakes it: "Hej! Ska vi göra en macka?" LED 1 pulses, the iPad shows the plate.
3. The judge does the steps; it praises and moves on. They put cheese before butter: "Vänta lite. Smöret först."
4. They leave the butter out: "Smöret ska tillbaka i kylen." Then the green chase and the success motif.
5. Press Hjälp: the staff unit across the table lights up and chimes; tap it: "Personalen kommer snart."
6. The staff view: support fading over two weeks (demodata), and "staff never see images".
7. Close: "Själv. Jag kan själv."

The video must show the Atech hardware in action, with a voiceover.

## 8. Timeline

| Time | Goal | Owner |
|---|---|---|
| 11:00 to 11:30 | SDK installed, compiler download running, both boards flashed, `atech check` OK, webcam frame in Python, API key works | David, Ahmad |
| 11:45 | Audio go/no-go (section 4) | David |
| 12:30 | Vertical slice: frame, Claude check, Swedish sentence, LED advances | Ahmad, David |
| 12:30 | Lunch in shifts | all |
| 14:00 | Full routine with both mistakes; ESP-NOW help loop working; 30 s clip filmed for LOI outreach | all; Furat films |
| 15:30 | Fading + staff view + tablet view; demo data seeded | Charlie, Ahmad |
| 16:30 | **Code freeze.** Rehearse the demo three times | all |
| 16:30 to 17:30 | Video (45 to 60 s, voiceover), deck, README, GitHub, hosted staff page | Charlie, Furat |
| 17:45 | Submitted: deck, video, prototype link | Furat |

## 9. Fallbacks

| Problem | Fallback |
|---|---|
| Voice over USB is choppy | Voice from laptop or iPad; Atech speaker plays chimes only |
| ESP-NOW fails | Board B on the laptop too, relay in Python |
| Vision too slow | Smaller frames, check only when hands leave the counter, fewer steps |
| Vision misjudges a step | Better `done_when` text, sonnet for that step, or a confirmation tap |
| Webcam not found | iPhone via Continuity Camera; try other indices |
| Distance sensor unreliable | Check on a fixed 2 s timer |
| å/ä/ö broken on the small display | ASCII on the board; full text on the iPad |

## 10. First 30 minutes (do now, in order)

1. `git init`, add `.gitignore` (`.env`, `__pycache__`, `build/`, `.venv`). Commit often.
2. The Atech SDK is already installed in `.venv` (`source .venv/bin/activate`). Read `atech guide` and `atech guide protocol`, then start a throwaway `atech build` so the 2.4 GB compiler download begins (skip if it is already downloaded).
3. Ask the user: board model; which module is in which port on board A and on board B; the webcam index; the ANTHROPIC_API_KEY (into `.env`, never into chat logs or commits).
4. Scaffold `firmware/kitchen` and `firmware/staff`, `atech validate`, `atech view`, upload the kitchen board, `atech check`, `atech monitor` to see the `mac` event and the distance readings.
5. Run the audio test (section 4) and report the result.
6. Build the vertical slice: one frame to Claude, one Swedish sentence out, one LED step forward.

Report progress in one or two lines at each milestone, and say plainly when something did not work.
