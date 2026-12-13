# Blick grand final pitch strategy

13 December 2026. Condensed from seven research tracks. Full notes with links: `research_notes/Blick grand final pitch strategy/`. Earlier background: `reports/Elevating Blick for the pitch.md`.

## In brief

- **Build on the bedside camera and the offline radio pager, not smart glasses.** It reaches more patients per krona, touches nobody, keeps face video at the bed and keeps calls working when hospital IT fails. Glasses stay a possible later input for people who move around at home.
- **Impact decides this final.** One winner per challenge is picked by an expert jury from three things only: the deck (Google Slides), a 45 to 60 second demo video with voiceover, and a prototype link.
- **Two gaps can cost points:** no letter of intent yet (the Atech brief gives bonus points for one), and a radio link that is not yet secured (say so plainly and show the plan).

## How the final is judged

- Criteria: **A. Problem, B. Solution and AI, C. Impact and path forward, D. Team and submission.**
- The Atech brief names assistive technology, says the video must explain who the product is for, and highlights Physical AI safety: privacy, human oversight and emergency controls.
- Prizes: Norrsken Lite membership, pitching opportunities, NVIDIA Brev credits and a slot with NVIDIA Nordic, an ABB visit, Nebius and Tavily credits. No cash.
- 2025 precedent: the impact part weighed the heaviest. The 2025 Health winner was an assistive visual companion that “solves a real human need, not just technical wow”.
- Norrsken’s own impact tests: a severe problem for vulnerable people, impact that grows one to one with revenue, measurable outcomes, additionality, net positive (“could it be used wrongfully?”) and depth of change.

## What “YC level” means here

- Legible, simple, obvious, one idea per slide (Kevin Hale). Few words per slide when presented (Aaron Harris and Geoff Ralston).
- Pass the two-sentence test, and show progress relative to time instead of a thin traction slide (Michael Seibel).
- Order: title, problem, solution, traction, insight, business model, market, team, ask, plus competition.
- The jury reads without a presenter, so every slide title states its claim and a short line supports it. The deck shows progress relative to time: 21 commits between 11:35 and 16:34 on 12 Dec, 66 test requests, 32 of 32 pages answered, median 5 s to “Kommer”.

## Glasses or a camera at the bed

| | Head-worn eye tracking | Camera at the bed plus radio pager |
|---|---|---|
| Eye tracking | Light glasses have none (Meta Ray-Ban Display, USD 799, 69 g). Headsets do. | Webcam and MediaPipe on the bedside laptop |
| Weight and battery | Vision Pro 750 to 800 g plus a 353 g battery, about 2.5 h. Galaxy XR 545 g plus 302 g, about 2 h | Nothing on the patient |
| Price | USD 1,799 to 3,499 (Neon EUR 6,250; Cognixion from USD 25,000) | USD 30 to 70 in parts per bed, plus a small computer |
| Clinical fit | ICU wearable pilot: 36% of 30 patients passed proficiency (J Crit Care 2026). Pressure injuries mostly on ears and nose. Apple advises against disinfectant wipes. 27% of ALS patients in one study had weak neck flexion | Mounted, cleanable, works lying down (infrared camera planned for night) |
| Privacy | EDPB Statement 01/2026 flags smart glasses in care settings | Face video stays on the laptop |
| Precision | High | Lower, so targets are big real objects |

Head-worn options cost about 6 to 84 times a USD 299 infrared bar tracker per bed. Keep the software camera-agnostic so glasses can plug in later.

## Making the radio link safe

**Today (prototype):** encryption is off, the sender address is not checked, the sequence number is not checked and resets on boot, and there is no link check. Anyone nearby could read requests or fake “Kommer”. Object naming calls a cloud model, so only the call path is offline; without internet Blick falls back to built-in phrases.

**ESP-NOW facts:** AES-128 CCMP covers unicast only, at most 17 encrypted peers of 20, broadcast cannot be encrypted and there is no documented replay protection. The esp-now library had a replay flaw (CVE-2024-42483, fixed in 2.5.2). CVE-2025-27840 affects only the original ESP32 and is not remotely triggerable. Espressif’s June 2026 advisory: the S3 AES key can leak under voltage glitching with physical access, so use a unique key per device.

**Next build:** per-device keys; authenticated, encrypted messages with replay counters kept across reboots; a link check that shows “link lost” within a minute (benchmarks: fire alarm radio 300 s, intruder alarms 100 s or 10 s; VDE 0834 asks for a check at least every 30 s, a fault report within 30 s and at least 1 h of backup power); Secure Boot v2, flash encryption and signed firmware. For wards, plug into the existing nurse-call jack and keep the radio as backup.

**Wording until then:** “prototype link; the production design adds per-device keys, authenticated encrypted messages with replay counters, link checks that alert within a minute, and signed firmware.” Avoid “unhackable”, “replaces the call bell” and “alarm”.

**Why offline matters:** Tietoevry ransomware hit five Swedish regions in January 2024; Miljödata hit about 200 kommuner in August 2025; at Tiohundra (Norrtälje) patient monitoring, records and phones failed together for about 4 h 20 min (Lex Maria, December 2025). Synnovis 2024: 10,152 appointments disrupted, 1,710 procedures postponed, 170 harm cases. ENISA: ransomware was 54% of EU health incidents in 2021 to 2023. MDCG 2019-16 asks devices to be “as autonomous as possible in terms of IT security”.

## Impact numbers

- **Problem:** 49% of voiceless ventilated patients report extreme communication difficulty (Brambilla 2025); 37.7% of pain communications fail (Happ 2011); 3.00 times the odds of a preventable adverse event (Bartlett, CMAJ 2008, 95% CI 1.43 to 6.27; say “odds”); a third of ICU patients cannot use a call button (University of Iowa 2017, secondary); gaze typing runs under 10 words a minute (Cai 2024). Evidence that communication aids shorten stays is very low certainty (Cochrane), so do not claim savings.
- **Reach per year:** awake, ventilated and voiceless: Sweden 2,500 to 3,400, EU 110,000 to 320,000, world 2.5 to 4.9 million. New aphasia after stroke: Sweden 8,000 to 12,000, EU 184,000 to 381,000, world 3.6 to 4.0 million. People who need a communication aid (0.5%): Sweden about 57,000, EU about 2.4 million, world about 44 million.
- **Depth and access:** one ICU bed has about 83 stays a year, so 5 to 14 voiceless patients per bed. Assistive products reach 3% of those in need in poor countries and 90% in rich ones (WHO 2022). A USD 10,000 eye-gaze device equals 8.8 years of income at the World Bank low-income line.

## Business model and market

- Per-bed subscription for ICU, stroke and neuro wards and care homes. Anchor: kommuner already pay SEK 695 to 1,600 per camera per month for night camera checks. Suggested price SEK 600 per bed per month, hardware included (your call).
- Dynavox Group: 2025 revenue SEK 2,467m, EBIT 10.3%, about 90% paid by third-party funders. German contract price for an eye-gaze Grid Pad: EUR 12,820 to 13,000 net (AOK Baden-Württemberg, 2024).
- Comparable raises: EyeControl USD 7.5M, Irisbond EUR 4.5M, Voiceitt USD 4.7M, Cognixion USD 12M. Grants: Vinnova Innovativa startups, EIC Accelerator (grant up to EUR 2.5M).
- There is no public market size for ICU communication, and AAC market reports range from USD 0.6 to 2.3bn with low confidence, so lead with patients reached, not a TAM.

## Regulation

- EU MDR: comparable eye-gaze devices are self-declared class I (Rule 13). Alarm or pain-scoring claims could raise the class.
- AI Act: high-risk only when a notified body must assess the device, which class I does not need; device-linked rules apply from 2 Aug 2028 (omnibus 2026/1744).
- The Cyber Resilience Act and the radio cyber rules exclude MDR devices; MDR Annex I 17.2 and MDCG 2019-16 apply. Cybersäkerhetslagen (SFS 2025:1506) has covered regions since 15 Jan 2026 and reaches suppliers through contracts.

## Before you submit

1. Get at least one letter of intent: an ICU or stroke ward, a clinician or a patient organisation.
2. Fill the placeholders: team backgrounds, contact, repository and video links.
3. Decide the price and confirm the win wording (the event page may say “Gaze”; track win or overall).
4. Export the deck to PowerPoint, import it into Google Slides and check the fonts.
5. Harden the radio, or keep the honest wording above.
