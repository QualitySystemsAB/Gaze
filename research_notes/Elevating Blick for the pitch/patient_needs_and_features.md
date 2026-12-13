# Patient communication needs and a ranked feature list for Blick (eye-gaze prototype)

Research notes, 12 Dec 2026. Scope: what non-speaking patients (intubated ICU, ALS/locked-in, severe dysarthria) most need to say, which messages need a path other than "look at an object", emergency signalling, how caregivers want requests, LLM context in AAC. The final section converts the evidence into a ranked build list for the remaining ~55 minutes.

Source quality note: most items below were confirmed from abstracts, official records or press releases. Items marked "(snippet level)" were seen only in search-result excerpts and were not opened; treat them as leads, not verified facts.

## 1. What do non-speaking patients most often need to say? Which needs are urgent vs comfort?

### Takeaway
Physical needs and pain dominate. In one observational ICU study, physical needs were 50.3% and pain 23.5% of 175 nurse and intubated-patient exchanges, while emotions were only about 1%. Pain is also where communication fails most often (37.7% of pain exchanges unsuccessful). Breathing difficulty is described as near constant by conscious ventilated patients in Swedish research.

### Cited Findings
- Content of 175 observed communications between nurses and intubated cardiac surgery ICU patients: physical needs 50.3%, pain 23.5%, questions about endotracheal tube therapy 17.2%, emotions 1.1%, other symptoms 1.1%. Patients initiated more than three quarters of the exchanges, mostly with purposeful stares, hand gestures and head nods. Complete satisfaction was 0% for nurses and 5.7% for patients. [Quality of Nurses' Communication with Mechanically Ventilated Patients in a Cardiac Surgery ICU (PMC7871491)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7871491/)
- Happ et al. 2011 (Am J Crit Care), 30 awake intubated adults and 10 nurses, video-recorded: nurses initiated 86.2% of exchanges; over 70% of exchanges were successful overall, but 37.7% of communications about pain were unsuccessful; patients rated 40% of sessions as somewhat to extremely difficult; assistive tools (writing, alphabet or word boards) were rarely used. [Happ et al. 2011, Nurse-patient communication interactions in the ICU](https://pmc.ncbi.nlm.nih.gov/articles/PMC3222584)
- SPEACS subset (9 physically and cognitively intact patients): most common topics were comfort care/needs, the patient's condition, and greetings/small talk; the same topics dominated high-tech AAC use. [Nock thesis, University of Pittsburgh](https://d-scholarship.pitt.edu/18469/)
- With family visitors (not nurses), nonvocal ventilated patients most often had "personalized conversation"; feelings/emotions was the least frequent topic (1.2%). [Ohio State, Topics of communication between nonvocal MV patients and family members](https://kb.osu.edu/items/066bffd4-87b7-43f1-997e-65ab5ac223fe)
- Swedish evidence (Karlsson, Lindahl, Bergbom; University of Gothenburg): conscious ventilated patients reported almost constant breathing difficulty and loss of voice; nodding or shaking the head was the most common communication technique. [Karlsson thesis "Att vårdas vaken med respirator", GUPEA 2012](https://gupea.ub.gu.se/handle/2077/27823)
- Same Gothenburg group: ventilator treatment was perceived as less unpleasant when carers were attentive in their communication and actively "there for" patients. [EurekAlert news release on Karlsson thesis](https://www.eurekalert.org/news-releases/461073)
- Emotional effects of voicelessness in ventilated patients include frustration, despair, fear and terror, anxiety, loss of control, loneliness, rage and helplessness; some patients in a Ugandan study attempted self-extubation to regain their voice. [Ugandan exploratory study (UGSpace)](https://ugspace.ug.edu.gh/bitstreams/55974393-6fcf-4c04-bf54-b8b16fb150d5/download) (snippet level)
- Guttormson et al. 2015, 31 post-extubation patients: inability to communicate needs correlated with helplessness (rs = .43); perceived lack of information correlated with not feeling in control and with helplessness; patients wanted a better communication system. [Guttormson et al. 2015, "Not being able to talk was horrid"](https://pmc.ncbi.nlm.nih.gov/articles/PMC4466051)
- Patak et al. 2006 (Applied Nursing Research 19(4)): patients said high frustration in communicating needs would have been 29.8% with a communication board vs 75.8% without (P < .001). Patak's board identified just over one hundred words and phrases patients wanted while intubated. Baseline frustration figures vary across excerpts (62% vs 69%), so check the full paper before quoting those. [Patak et al. 2006 excerpt (PDF)](https://cdn.nwe.io/files/x/3f/d7/0eebc4a2959c012ed41df07748e8.pdf) (snippet level)
- Gestures of nonspeaking ventilated patients represented basic needs such as pain medication, suctioning, thirst and sleep; pain, dyspnea and thirst are among the most prevalent and distressing symptoms in critically ill patients able to self-report; thirst is described as possibly the most prevalent and intense symptom and is under-treated. (snippet level, from the result set of an ICU symptom search; [example result PMC10112406](https://pmc.ncbi.nlm.nih.gov/articles/PMC10112406/))
- Eye-tracking yes/no pilot, 12 ventilated surgical ICU patients: the four questions chosen as core needs were pain, suctioning, room temperature, and position comfort. [Trauma Surgery & Acute Care Open, eye tracking pilot](https://tsaco.bmj.com/content/3/1/e000180.abstract)
- About half of ICU ventilated patients could use assistive communication: 1440 of 2671 (53.9%) met basic communication criteria in a SPEACS-2 eligibility study. (snippet level, [SPEACS result set, PMC5935242](https://pmc.ncbi.nlm.nih.gov/articles/PMC5935242))
- ALS: AAC frameworks list "calling for help" as a basic-needs purpose, alongside new information (health care discussion) and social closeness. [Critical review, Western University EBP (PDF)](https://www.uwo.ca/fhs/lwm/teaching/EBP/2010_11/Brown.pdf) (snippet level)

### Inferences
- Priority tiers for Blick: Urgent = cannot breathe / need suction, severe pain, fear/panic, "something is wrong". Comfort = thirst/dry mouth, position, temperature, toilet, blanket, light, glasses/TV. Social = family, "what happened to me / how am I doing", greetings.
- The object path ("look at the water glass") covers many comfort needs well, but the two biggest and most failure-prone categories (pain and breathing/suction) are bodily, not object-bound, and need fixed tiles.
- Because nurses initiate most exchanges (86.2% in Happ 2011), a yes/no answer mode is probably used more often than patient-initiated requests in real care.

### Gaps
- No Swedish frequency count (percentage by topic) was found; Swedish work (Karlsson, Gothenburg) is qualitative. A Norwegian PhD (Karlsen 2021, University of Oslo) on ICU communication exists but was not opened: [Karlsen PhD 2021](https://duo.uio.no/bitstream/10852/82881/1/PhD-MMWKarlsen-2021.pdf).
- No frequency study for stroke patients with severe dysarthria was found in this pass.
- The full Patak board vocabulary (about 100 phrases) was not retrieved.

## 2. Which messages cannot be expressed by "look at an object", and what is the fastest eye-only path for each?

### Takeaway
Pain (with intensity and location), yes/no answers to the caregiver's spoken questions, emergency, emotions, and "call my family" need fixed paths. Eye tracking has been shown to work for yes/no and for a 0 to 10 pain scale in awake ventilated patients, with small samples.

### Cited Findings
- Eye-tracking yes/no pilot (12 ventilated surgical ICU patients, RASS -1 to +1, no cognitive impairment): board median accuracy 100%; eye-tracking device median 100% but wider IQR (68.8% to 100%), p = 0.14. [TSACO eye tracking pilot](https://tsaco.bmj.com/content/3/1/e000180.abstract)
- Ull et al. (Ruhr University Bochum; J Trauma Acute Care Surg 2021, press Jan 2022): voiceless ICU patients with artificial airways rated pain on a numeric scale and mood on a smiley scale via eye tracking; median pain 4 and median sadness 4 despite "adequate" analgesia and psychological support. Scales were shown on a monitor in a standardized protocol. [RUB press release](https://news.rub.de/english/press-releases/2022-01-18-medicine-intensive-care-patients-speak-their-eyes)
- BMC Anesthesiology 2024: prospective cohort comparing eye-tracking numeric pain self-report against the Behavioral Pain Scale in awake non-verbal ventilated patients. [BMC Anesthesiology 2024](https://link.springer.com/article/10.1186/s12871-024-02472-2)
- Multicenter four-ICU pilot: a device built for intensive care was easy for awake intubated patients to use after very short training. [Minerva Anestesiologica 2022](https://dx.doi.org/10.23736/S0375-9393.22.16275-9)
- Caution: an automated eye-tracking comprehension test in 53 ICU patients (Critical Care 2022) showed very poor performance by critically ill patients, and a letter argued that failing such a test does not mean a patient cannot report needs. [Letter to the editor, PMC9773600](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9773600/)
- Locked-in syndrome: most patients can move their eyes up and down and blink; they may be wrongly assumed unaware if caregivers do not notice eye movements. [Merck Manual, Locked-in syndrome](https://www.merckmanuals.com/home/brain-spinal-cord-and-nerve-disorders/coma-and-impaired-consciousness/locked-in-syndrome)
- Swedish ventilated patients most often communicated by nodding or head-shaking, i.e. a yes/no channel. [Karlsson thesis, GUPEA](https://gupea.ub.gu.se/handle/2077/27823)
- In family visits, patients most wanted personalized conversation; feelings were rarely expressed (1.2%). [Ohio State](https://kb.osu.edu/items/066bffd4-87b7-43f1-997e-65ab5ac223fe)

### Inferences
Fastest eye-only path per message type (for a webcam plus MediaPipe system with limited precision, few big targets beat many small ones):
- Yes/No to caregiver questions: two huge tiles, left half JA, right half NEJ, plus a small "VET INTE" option if room. Activated by the caregiver (key press or pager button) or a fixed tile. Speak the answer at the bed.
- Pain: a "Smärta" tile, then 3 big tiles "Lite / Mycket / Värsta" (map to NRS about 3 / 6 / 9), then optionally body area (Huvud / Bröst / Mage / Armar-ben). A full 0 to 10 row of 11 tiles is likely too small for webcam gaze; a two-step (low 0 to 5 / high 6 to 10, then digit) is an alternative.
- Emergency: always-visible red tile in a fixed corner that bypasses Claude and pages with urgent priority (see section 3).
- Breathing/suction: its own fixed tile ("Kan inte andas / Slem"), routed as urgent, since breathing difficulty is near constant for ventilated patients.
- Emotions: a small set ("Jag är rädd", "Jag har ont", "Jag vill sova", "Tack") rather than open text.
- Family: "Ring min familj" / "Jag vill träffa ..." as a tile that pages the caregiver with that text (real calling is later).

### Gaps
- No study found that compares eye-gaze tile counts or layouts for ICU pain location (body maps) for accuracy.
- No evidence found on how often patients want to initiate family contact vs other requests.

## 3. Emergency signalling for locked-in patients and false alarms

### Takeaway
There is very little peer-reviewed evidence on eye-based emergency triggers or their false-alarm rates. The design must separate deliberate signals from natural blinks and sleep, and hospital alarm literature shows that both missed and excess alarms are dangerous.

### Cited Findings
- Student EOG alert prototype for aphonic ALS patients (Drexel), triggered by vertical eye movements, reported more than 97% sensitivity to urgent distress calls and under 3% false negatives. This is a student poster, not peer-reviewed, and it reports missed alarms rather than false alarms. [Drexel EOG alert system poster](https://drexel.edu/~/media/Files/medicine/drexel-pdfs/student-life/drexcel-eog-based-alert-system-for-aphonic-als-patients.ashx?la=en)
- Eye-movement monitoring patents describe threshold rules to prevent false alarms and alerting when a user fails to respond to a stimulus, without quantified rates. [US patent RE39539, System and method for monitoring eye movement](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/RE39539)
- Locked-in patients usually keep vertical eye movement and blinking, which are the channels such triggers rely on. [Merck Manual](https://www.merckmanuals.com/home/brain-spinal-cord-and-nerve-disorders/coma-and-impaired-consciousness/locked-in-syndrome)
- Distinguishing emergencies from other alarms and delaying secondary alarm onset by 20 seconds was associated with 15% to 59% faster nurse response times in an Ohio State study. [Ohio State Wexner news release, voice-distinct alert tones](https://wexnermedical.osu.edu/mediaroom/pressreleaselisting/voice-distinct-alert-tones-cut-nurse-alarm-response-time-to-code-blue-events)

### Inferences
- A held eye closure (for example over 3 seconds) as an emergency trigger will collide with sleep, fatigue and sedation; in a demo it is a false-alarm generator. Safer and equally quick: a fixed red "AKUT / Hjälp nu" tile that fires on dwell plus the existing double blink, with no Claude call in the path (lowest latency, works offline).
- To limit false alarms without blocking real ones: urgent pages repeat until acknowledged, but the patient can cancel within a few seconds with a "Ångra" tile.
- Blink detection should use a deliberate pattern (the existing double blink, or a triple blink for emergency) rather than single blinks.

### Gaps
- No peer-reviewed false-alarm rates for blink or gaze emergency triggers were found.
- No clinical guideline was found specifying a standard emergency eye signal for locked-in patients.

## 4. How caregivers want to receive requests, and does closing the loop reduce distress?

### Takeaway
Alarm research supports distinct priority levels, acknowledgement that stops escalation, and avoiding a flood of medium-priority alerts. Direct evidence that a "help is coming" message reduces distress is indirect: lack of information drives helplessness and loss of control, and attentive presence makes ventilation less unpleasant.

### Cited Findings
- Alarm escalation rules in middleware can stop escalation once a clinician acknowledges an alert on a receiving device, and filtering alarm tones was associated with faster response to critical alarms. (snippet level, [PMC10512988](https://pmc.ncbi.nlm.nih.gov/articles/PMC10512988/); [PMC10603400](https://pmc.ncbi.nlm.nih.gov/articles/PMC10603400/))
- Example priority scheme: high = lethal rhythms, medium = heart rate / SpO2 / lead failure, low = other notifications. (snippet level, [PMC10603400](https://pmc.ncbi.nlm.nih.gov/articles/PMC10603400/))
- In four hospitals, responses to high and low priority alarms were appropriate but medium-priority alarms drew slower responses, and they were the bulk of alarms in some hospitals. [UTHealth dissertation](https://digitalcommons.library.tmc.edu/uthsbmi_dhi_dissertations/6/) (snippet level)
- Nurse call alerts interrupt ongoing tasks, a barrier for nurses who also handle monitor alarms. [Wisconsin MINDS](https://minds.wisc.edu/items/206d78ff-ecd7-47ef-b626-99ae7ae03c42/full) (snippet level)
- Emergency vs non-emergency differentiation plus delayed secondary alarms gave 15% to 59% faster responses. [Ohio State news release](https://wexnermedical.osu.edu/mediaroom/pressreleaselisting/voice-distinct-alert-tones-cut-nurse-alarm-response-time-to-code-blue-events)
- Perceived lack of information was associated with helplessness and not feeling in control; receiving information helped patients cope. [Guttormson et al. 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4466051)
- Ventilation was less unpleasant when carers were attentive and "there for" patients (Swedish). [EurekAlert, Karlsson thesis](https://www.eurekalert.org/news-releases/461073)
- Nurses report feeling inadequate and frustrated when trying to communicate with conscious ventilated patients. [Cyprus study, PLOS ONE](https://ktisis.cut.ac.cy/bitstream/20.500.14279/27457/1/journal.pone.0278195.pdf) (snippet level)
- Inability to communicate needs has been associated with post-ICU anxiety, depression and distress related to ICU events. [Guttormson et al. 2015 (introduction)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4466051) (snippet level)

### Inferences
- Pager design: two levels only (Akut vs Önskemål) to avoid the "medium priority" trap; Akut repeats and escalates until acknowledged; Önskemål beeps once.
- Show the patient the state of their request on screen: "Skickat" then "Hjälp kommer" (on pager ack) then cleared. This is the cheapest available intervention against helplessness and is already half-built (bed says "Hjälp kommer").
- A timestamped request log (what, priority, when sent, when acknowledged) supports handover and gives response-time data, which is also a strong pitch point.

### Gaps
- No study was found that directly measures patient anxiety with vs without an acknowledgement message on a patient-facing AAC device.
- No Swedish data on nurse preferences for patient-initiated paging in ICU were found.

## 5. LLM-in-AAC: using context (scene, time, history) to rank intents

### Takeaway
Context-aware LLM suggestion is the current direction in AAC research and has measured speed gains, and scene-based suggestion (camera objects to phrases) was already validated with ALS users in 2017. Time-of-day ranking specifically was not found in the literature; it is a reasonable but unproven extension.

### Cited Findings
- SpeakFaster (Cai et al., Nature Communications, Nov 2024): LLM phrase and word prediction using conversation context raised text-entry rates by 29% to 60% above baseline for two eye-gaze users with ALS in lab and field tests. [SpeakFaster, PMC11530652](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11530652/)
- SceneTalk (Kane and Morris, DIS 2017): gaze AAC prototype that recognized objects in the user's view and suggested related words and phrases; six people with ALS agreed contextual awareness could help across many situations. Eye-gaze keyboards give about 10 to 20 words per minute, which motivates prediction. [Microsoft Research, SceneTalk](https://www.microsoft.com/en-us/research/?p=376802)
- ImageTalk (Yang, Jiang, Kristensson, arXiv Dec 2025): image recognition plus natural language generation for people with motor neuron disease, reporting 95.6% keystroke savings and high satisfaction. [arXiv 2512.09610](https://arxiv.org/abs/2512.09610v1)
- HALO (medRxiv preprint 2025, not peer-reviewed): LLM-generated personalized, context-aware full-sentence replies selected with an eyebrow EMG signal; 96% accuracy and 85% F1 on ALS data. [medRxiv 10.1101/2025.09.24.25336481](https://api.crossref.org/works/10.1101/2025.09.24.25336481)
- An interventional trial named "Eye-Tracking Interactive Agent in Non-verbal ICU Patients" is registered. [ClinicalTrials.gov NCT07429695](https://clinicaltrials.gov/study/NCT07429695) (not opened)

### Inferences
- Blick's object-to-intent pipeline is a direct, more modern relative of SceneTalk and ImageTalk; this lineage is worth one sentence in the pitch.
- Cheap context to add to the Claude prompt today: local time (night: "Släck ljuset", "Jag kan inte sova"), the last 3 to 5 requests with timestamps (do not repeat "Dricka" two minutes after it was served; do surface "Mer vatten" if thirst recurs), and open unacknowledged requests.

### Gaps
- No study found that uses time of day or request history to rank AAC intents in ICU; effect size unknown.
- No evaluation of LLM-generated intents for safety (for example, an LLM suggesting an inappropriate action for an object) was found.

## 6. Ranked feature list for Blick (build before 16:30 code freeze)

### Takeaway
Highest impact per minute: a Ja/Nej answer mode, a red Akut tile with urgent paging, and a Smärta tile with a 3-level scale. Together they cover the categories the evidence says matter most and that the object path cannot reach. Then close the loop on screen and add context to the Claude prompt.

### Cited Findings
- Physical needs 50.3% and pain 23.5% of exchanges; emotions about 1%. [PMC7871491](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7871491/)
- Nurses initiate 86.2% of exchanges; 37.7% of pain exchanges fail. [Happ et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3222584)
- Yes/no by eye tracking: median 100% accuracy (IQR 68.8% to 100%). [TSACO pilot](https://tsaco.bmj.com/content/3/1/e000180.abstract)
- Eye-tracking pain NRS revealed median pain 4 under "adequate" analgesia. [RUB press release](https://news.rub.de/english/press-releases/2022-01-18-medicine-intensive-care-patients-speak-their-eyes)
- Lack of information drives helplessness and loss of control. [Guttormson 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4466051)
- Emergency vs routine alert differentiation speeds response 15% to 59%. [Ohio State](https://wexnermedical.osu.edu/mediaroom/pressreleaselisting/voice-distinct-alert-tones-cut-nurse-alarm-response-time-to-code-blue-events)
- Context-aware LLM prediction: 29% to 60% faster for eye-gaze ALS users. [SpeakFaster](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11530652/)

### Inferences (the ranked list)

1. **Ja / Nej answer mode.** Size: under 15 min.
   - What: the caregiver presses a key (or the pager button long-press) and the screen becomes two giant halves, JA (left) and NEJ (right), optional small "Vet inte". Dwell plus double blink speaks "Ja" or "Nej" at the bed.
   - Why: most exchanges are caregiver-initiated questions (86.2%); head nod/shake is the most common method for Swedish ventilated patients; a locked-in patient may not have even that. It also makes the demo interactive with a judge asking questions.
   - Evidence: Happ 2011; Karlsson (GUPEA); TSACO yes/no pilot.

2. **Red "AKUT / Hjälp nu" tile, always visible, bypasses Claude.** Size: under 15 min (if pager board accepts a priority field), otherwise under 45.
   - What: a fixed corner tile; dwell plus double blink (same gesture, no new learning) sends priority=urgent; the pager plays a distinct repeating pattern until acknowledged; the bed says "Jag behöver hjälp nu". Add "Kan inte andas / Slem" as the same urgent class.
   - Why: breathing difficulty is near constant for ventilated patients, fear and panic are common, and "calling for help" is a core AAC purpose. Distinct emergency alerts speed response.
   - Evidence: Karlsson; Ugandan study; Ohio State alarm study; ALS AAC review.
   - Caution: do not use long eye closure as the trigger (sleep and sedation cause false alarms; no evidence base for rates).

3. **"Smärta" tile with a 3-level scale (and optional body area).** Size: under 15 min for 3 levels; under 45 with body area.
   - What: Smärta then "Lite / Mycket / Värsta" (log as NRS about 3 / 6 / 9), then optionally "Huvud / Bröst / Mage / Armar-ben". Spoken: "Jag har mycket ont i magen." Värsta escalates to urgent.
   - Why: pain is the second largest category (23.5%) and the one most often misunderstood (37.7% unsuccessful); eye-tracking pain self-report has been done in ICU and revealed under-treated pain.
   - Evidence: PMC7871491; Happ 2011; Ull et al. (RUB); BMC Anesthesiology 2024.

4. **Close the loop on the patient's screen, with escalation.** Size: under 15 min for screen states; under 45 to add re-paging if not acknowledged within N seconds.
   - What: after sending, the screen shows "Skickat till personal" with elapsed time; when the pager button is pressed it shows "Hjälp kommer" (already spoken at the bed); if no ack in, say, 60 s for routine or 15 s for urgent, re-page.
   - Why: lack of information correlates with helplessness and loss of control; attentive presence makes ventilation less unpleasant; acknowledgement that stops escalation is standard alarm practice.
   - Evidence: Guttormson 2015; Karlsson/EurekAlert; alarm middleware studies.

5. **Context in the Claude prompt: time of day plus recent request history.** Size: under 15 min (prompt and a small in-memory list).
   - What: send local time and the last 3 to 5 requests (with timestamps and whether served) alongside the scene crop; ask Claude to order the 3 intents by likelihood and avoid repeating a just-served request.
   - Why: context-aware LLM prediction measurably speeds gaze AAC; Blick already does the scene part (as SceneTalk and ImageTalk do).
   - Evidence: SpeakFaster; SceneTalk; ImageTalk. Time-of-day itself is unproven (inference).

6. **Comfort quick-set for the "personal" tile, rotating on dwell.** Size: under 15 min.
   - What: Törstig / torr i munnen, Byta läge, Kallt / varmt, Toalett, Filt, Släck ljuset, Glasögon. Use these when no object is in view.
   - Why: physical needs are half of all exchanges; thirst, position and temperature are named core needs in ICU studies.
   - Evidence: PMC7871491; TSACO pilot question set; ICU symptom literature (snippet level).

7. **Request log for handover ("Rapport").** Size: under 15 min (append JSON lines; a simple table page is under 45).
   - What: time, request text, priority, time acknowledged, response time.
   - Why: supports shift handover and turns the demo into measurable data (response times). Pitch value is high; direct clinical evidence was not found (gap).

8. **"Ångra" (cancel) for 5 seconds after any send.** Size: under 15 min.
   - Why: limits false pages from mis-selection, which protects caregiver trust (alarm fatigue literature). Evidence is indirect.

9. **Feelings and family tiles.** Size: under 15 min as static tiles that page the caregiver; actually calling family is later.
   - What: "Jag är rädd", "Jag vill träffa min familj", "Ring min familj", "Vad har hänt med mig?", "Tack".
   - Why: emotions are rare in nurse exchanges (about 1%) but fear and isolation are pervasive; patients want information about their condition (17.2% tube/therapy questions); personal conversation dominates family visits.
   - Evidence: PMC7871491; Guttormson; Ohio State family-topics study.

10. **Later (after the hackathon):** gaze calibration per patient and adjustable dwell time for fatigue; partner-assisted alphabet or E-tran style spelling for open messages; pain body map; real family calling/SMS; up/down gaze as yes/no for classic locked-in (vertical movement preserved) once vertical gaze accuracy is verified; clinical validation of false-alarm rates.

Suggested pitch line from the evidence: "Half of what ventilated patients try to say is a physical need, a quarter is pain, and over a third of pain messages are misunderstood. Blick gives them a voice for the object they look at, a pain scale, a yes/no answer, and an alarm that is confirmed back to them."

### Gaps
- Build-size estimates are inferences from the described stack (FastAPI, browser tiles, existing double blink and pager), not measured.
- No direct evidence for the request log or cancel features; both are justified by practice and alarm-fatigue reasoning.
- Optimal dwell times and tile counts for webcam (MediaPipe) gaze in bedridden users were not researched here.
