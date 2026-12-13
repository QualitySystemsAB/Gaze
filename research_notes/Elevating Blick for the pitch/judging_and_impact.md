# Elevating Blick for the pitch: judging, demo craft and the Swedish impact story

Research done 12 Dec 2026 (about 20 web lookups). Convention in these notes: "PITCH ONLY" marks advice that needs no code; "NEEDS CODE" marks anything that touches the build before the 16:30 freeze.

## 1. What do Norrsken / Fixathon / "Prompt What Matters" judge on?

### Takeaway
Norrsken has not published a judging rubric for the Skåne Fixathon (no criteria, judges, prizes or pitch length on the event page), so assume a standard health/impact hackathon rubric: a clearly framed and measured problem, real impact for patients, a working prototype, innovative use of AI, and a believable path to users and payers. Fit the brief: the Physical AI track asks for AI that makes the future "safer, healthier", and Blick sits right inside that.

### Cited Findings
- Event facts: Skåne Fixathon 2026, 12 December, 10:00 to "around 20:00", at X-Lab (Makerspace at LTH), Ole Römers väg 1, Lund. Presented by Norrsken House Stockholm; co-organizers are Norrsken, Awra (AI-native venture studio, Lund), Velia and 21Moons (Malmö startup school). Source: [Luma event page](https://luma.com/ho22kjin)
- There are three challenges. "02 Physical AI" runs "in collaboration with NVIDIA, Nebius, Atech, and Flox Intelligence". The brief reads: "Can we harness Physical AI to rethink what's possible and build a safer, healthier and more sustainable future?" The other two are 01 Energy (Tech Forward, SeaPattern, ABB) and 03 AI Safety (Verifiable Compute Foundation, Andon Labs). Source: [Luma event page](https://luma.com/ho22kjin)
- Rules: teams must "submit a prototype" and cannot work on existing projects or startups. The format is about 10 hours from idea to "applicable solution or working prototype, using AI and open tools". The page lists no judging criteria, judges, prizes, pitch format or submission requirements. Source: [Luma event page](https://luma.com/ho22kjin)
- "Prompt What Matters" is a Norrsken Foundation initiative that calls on "problem engineers" to use AI on climate, health, food systems and the future ("It's time to prompt what matters"). The page links to past Fixathon solutions but publishes no criteria and no post-event support for winners. Press quoted on the page says Norrsken committed about EUR 300M to European startups that use AI for social and environmental impact. Source: [norrsken.org/promptwhatmatters](https://www.norrsken.org/promptwhatmatters)
- Background: the Fixathon series began when Norrsken VC launched it with partners including Spotify, Lovable, Google, NVIDIA, Advania and the Riksbank. Source: [Silicon Canals](https://siliconcanals.com/norrsken-and-tech-giants-to-launch-fixathon/) (aggregator, taken from the search snippet)
- Norrsken has a Fixathon "health" focus-area page, which I did not read in full. Source: [norrsken.org/fixathon-focus-areas/health](https://www.norrsken.org/fixathon-focus-areas/health)
- Comparable rubric (HSIL Hackathon 2027, Harvard): 8 minutes per team (a 3-minute pitch, then 5 minutes of Q&A). There are 10 criteria, each scored 0, 1 or 2 points, for 20 points in total:
  1. Problem definition and solution framing. The top score needs the problem "Defined, measured, and framed effectively".
  2. Value proposition and innovation
  3. Opportunity: a "Clearly defined target market with evidence of need or attempt to validate"
  4. Competitive landscape
  5. Business model
  6. Go-to-market: reaching "users, customers, regulators or beneficiaries"
  7. Ask
  8. Team
  9. Presentation
  10. Q&A

  Source: [HSIL Judging Rubric & Pitch Tips PDF](https://hsph.harvard.edu/wp-content/uploads/2026/11/HSIL-Hackathon-2027-Judging-Rubric-Pitch-Tips.pdf)
- HSIL pitch tips: "You have 30 seconds to hook your audience"; "Avoid technical details. Focus on problem → solution → impact"; be ready to explain "why your solution is better than current practice or existing options, and who will use it and who will pay for it"; and "Aim for 80% accurate and 100% clear" (attributed to Y Combinator). Source: [HSIL PDF](https://hsph.harvard.edu/wp-content/uploads/2026/11/HSIL-Hackathon-2027-Judging-Rubric-Pitch-Tips.pdf)
- A health hackathon evaluation framework asks how large the benefit is for the patient and other healthcare stakeholders, whether the solution creates impact for society, and how viable the idea is. Source: [PMC7872325, table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7872325/table/table2)
- A social-impact hackathon scorecard defines feasibility as whether the idea is realistic and achievable and whether it could continue beyond the hackathon or scale. It scores sustainability separately. Source: [Metro North social impact hackathon judging](https://metronorth.health.qld.gov.au/extranet/wp-content/uploads/sites/10/2026/02/social-impact-hackathon-judging.pdf)
- A nurse hackathon rubric scores innovativeness as being "novel with a meaningful benefit". Source: [DHH Nurse Hackathon Judging Criteria](https://dh.cloud-cme.com/assets/dh/PDF/2022/DHH-Nurse-Hackathon-Judging-Criteria.pdf)

### Inferences
- PITCH ONLY: Ask a host or organizer at X-Lab for the rubric and the pitch length before 16:30. Nothing is published, and a 3-minute versus 5-minute slot changes the script.
- PITCH ONLY: The sponsors of this track (NVIDIA, Nebius, Atech, Flox) will probably score on "physical AI": AI that perceives and acts in the real world. Blick's best feature against that is the closed loop (a real object is seen, AI interprets it, a request is spoken out loud by an Atech ESP32 board in the room, a caregiver taps the pager, the bed board answers "Hjälp kommer"). Say the word "Atech" and hold up the board on stage.
- PITCH ONLY: Norrsken's framing ("problem engineers", "prompt what matters") rewards a sharply defined human problem more than technical novelty. Open with the person, not the pipeline.
- PITCH ONLY: Expect a rubric close to HSIL's: problem (measured), innovation, opportunity, competition, business model, go-to-market, team, presentation and Q&A. Section 3 below gives a "measured" problem; section 4 covers payer and go-to-market.

### Gaps
- No official Skåne Fixathon judging criteria, judges, prizes or pitch length were findable online. The FAQ page (norrsken.org/fixathon-faqs) returned 404.
- No past Fixathon winners (names or projects) were listed in readable text on the Prompt What Matters page.
- MIT Hacking Medicine's own rubric did not surface in search.

## 2. What makes a live hardware + AI demo land in 3 to 5 minutes?

### Takeaway
Lead with a plain one-sentence anchor (what it is, for whom), then run one complete end-to-end path live. Keep a recorded 60-second backup, because wifi fails. Name one honest limitation, and give judges one memorable moment. For Blick, that moment is the room hearing the board speak a request that a silent person made with their eyes.

### Cited Findings
- A live demo "beats a more ambitious project shown as slides almost every time." "One complete path through the product beats four half-built paths." Slides "fill time" but don't persuade. Source: [dev.to, "What judges actually score"](https://dev.to/kurbaitaev/what-judges-actually-score-notes-from-a-year-of-hackathon-judging-3p4l)
- Judges are "ranking it against the six they just saw" and need an anchor to remember each project. Strong teams opened with a plain statement of what the tool does and for whom. Weak teams opened with context and lost a third of the slot. "Give the anchor first, then the story fits somewhere." "Rehearse the opening thirty seconds out loud... That is where the score is set." Source: [dev.to](https://dev.to/kurbaitaev/what-judges-actually-score-notes-from-a-year-of-hackathon-judging-3p4l)
- "Record a 60-second screen capture of the working flow as insurance," because "Wifi fails at most events I judged." Source: [dev.to](https://dev.to/kurbaitaev/what-judges-actually-score-notes-from-a-year-of-hackathon-judging-3p4l)
- Mistakes that cost points: scope that is too big; a vague audience ("Athletes" is weaker than a specific user); hiding what was built during the event; claiming nothing breaks; spending demo time on stack choices. The same author: "Admitting a limitation raised scores in my sheets." Framework, extra polish and credentials did not move scores. Source: [dev.to](https://dev.to/kurbaitaev/what-judges-actually-score-notes-from-a-year-of-hackathon-judging-3p4l)
- Guides found in the same search add several points: record the demo ahead (one suggests twice); judges are impressed by teams that handle a glitch gracefully; a fallback is "Let me show you a recorded demo while we fix this", then resume live if the system recovers; for hardware, let judges handle the prototype; land the single thing every judge should remember. Sources: search summary across [AngelHack 10 tips](https://angelhack.com/blog/10-tips-to-help-you-rock-your-next-hackathon-demo/), [Reskilll 3-minute pitch](https://blogs.reskilll.com/hackathon-demo-presentation-tips-pitch-3-minutes-win-2026/), [JetBrains, notes from the judging table](https://blog.jetbrains.com/ai/2026/06/how-to-win-a-hackathon-notes-from-the-judging-table/) (403 when fetched) and [MLH hardware pitfalls](https://guide.mlh.io/hardware-hackathon-guide/pitfalls). Which claim comes from which guide was not verified page by page.
- Dissent: one experienced judge argues live demos are not worth the risk and prefers a pre-recorded demo with a live walkthrough. The common recommendation is a hybrid: live demo with a recorded fallback. Source: same search summary as above (unverified mapping)
- HSIL: 30-second hook; problem → solution → impact; avoid technical details. Source: [HSIL PDF](https://hsph.harvard.edu/wp-content/uploads/2026/11/HSIL-Hackathon-2027-Judging-Rubric-Pitch-Tips.pdf)

### Inferences
PITCH ONLY: a suggested 3-minute run (stretch it to 5 if the slot allows)
- **0:00 to 0:20, the anchor.** "Blick lets a person who cannot speak or move ask for something with their eyes: look at it, blink twice, and help is called." Then name the person: "Anna, 58, ALS, can only move her eyes" or "an intubated patient in a Skåne ICU".
- **0:20 to 0:45, the measured problem.** Two numbers only. One Swedish number (for example, 8,000 to 12,000 new aphasia cases a year plus 750 to 850 people living with ALS). One ICU number (about half of ventilated patients report extreme difficulty communicating). See section 3.
- **0:45 to 2:00, the live demo, one path only.** A teammate sits in the "bed" seat, looks at the real can on screen, picks the "Drink" tile, and double-blinks. The bed board says the request out loud, or the pager buzzes. Hand the pager to a judge and have the judge press the button, so the room hears "Hjälp kommer". That physical, audible moment is what judges will remember ("the one where the judge got the 'help is coming' message").
- **2:00 to 2:30, why it is different.** Current eye-gaze systems are on-screen keyboards or symbol grids on dedicated IR hardware (for example, the Ontario price schedule lists a Tobii Dynavox I-16 Eyegaze at 20,083). Blick turns the real world into the menu: you look at the actual object, and AI writes the request. It runs on a webcam plus ESP32 boards, and face video never leaves the laptop.
- **2:30 to 2:50, an honest limitation and how you designed for it.** Webcam gaze is less precise than an IR tracker. That is why there are only 3 big tiles, a 1.2 s dwell and a double-blink confirm. Saying this out loud raises credibility (dev.to).
- **2:50 to 3:00, payer and ask.** "Regions pay for communication aids today through hjälpmedelscentraler. We want one pilot ICU or neuro ward in Region Skåne."
- **Before the pitch:** keep words like MediaPipe and YOLOE off the main slide; hold them for Q&A. Say "Claude" once, as the "AI that understands what the object is and what the person likely wants."
- **Backup:** record a 60 to 90 second phone video of the full loop before 16:30, including audio of the board speaking. Keep it queued on a second device. If the live demo stalls, say "here's the run from an hour ago" and continue.
- **Q&A prep** (from HSIL): why it beats E-Tran boards and Tobii; who uses it (patient, ICU nurse, undersköterska); who pays (region or kommun); and privacy (local video, only a crop goes to the AI; check whether any image crop leaves the laptop and say so accurately).

NEEDS CODE (keep it to one item or none, under 60 minutes)
- Show a visible timer on screen ("request delivered in X s", from first gaze to board speaking). It turns the demo into a number. Low effort if timestamps already exist.
- Add an offline or demo-safe fallback: if Claude or wifi is slow, use cached names and intents for the 4 demo objects, so the live path never waits on the network. This is the highest-value robustness change given "wifi fails at most events".
- Do not add features. The dev.to judge says narrow, complete paths beat breadth.

### Gaps
- No Norrsken-specific guidance on demo or pitch format was found.
- The JetBrains judging-table article returned 403, so its contents are known only from search snippets.

## 3. Impact numbers for Sweden and the Nordics

### Takeaway
Defensible Swedish numbers: about 220 to 250 new ALS diagnoses a year (Socialstyrelsen; newer sources say 400 or more) and 750 to 850 people living with ALS; about 25,500 strokes a year (Socialstyrelsen 2025), of which roughly 8,000 to 12,000 lead to aphasia; and ICU patients on ventilators, for whom communication difficulty is the most commonly reported distressing symptom. I found no Swedish national count of ventilated ICU patients and no public SEK price for Tobii eye-gaze devices, so present those carefully.

### Cited Findings
**ALS**
- Socialstyrelsen estimates 220 to 250 people are diagnosed with ALS each year in Sweden, and 750 to 850 live with the disease. Source: [Socialstyrelsen, ALS (sällsynta hälsotillstånd)](https://socialstyrelsen.se/kunskapsstod-och-regler/omraden/sallsynta-halsotillstand/om-kunskapsdatabasen/sok-bland-sallsynta-halsotillstand/als/)
- Higher figures exist. 1177 states "drygt 440" people a year ([1177 ALS](https://www.1177.se/Vastmanland/sjukdomar--besvar/hjarna-och-nerver/nerver/als/)); TV4 (March 2024) says more than 400 a year ([TV4](https://www.tv4.se/artikel/7i6yy523Y7xuMqv33mdDMc/als-fortsaetter-oeka-i-sverige-bland-de-hoegsta-nivaerna-i-vaerlden)). An Örebro University study in Journal of Neurology finds 3.5 to 3.7 cases per 100,000 per year in the early 2000s, rising to 4.0 to 4.6 from 2008 ([Läkartidningen](https://lakartidningen.se/nyheter/studie-pekar-pa-fler-als-fall-per-ar-an-man-tidigare-trott/)). The sources conflict: Socialstyrelsen's lower range is the official estimate, while the register-based studies point higher.

**Stroke and aphasia**
- Socialstyrelsen counts nearly 25,500 stroke cases among about 24,000 people in 2025 (about 400 fewer than in 2024). Incidence and mortality have both halved since 2000. Source: [Socialstyrelsen, statistik om stroke](https://www.socialstyrelsen.se/statistik-och-data/statistik/statistikamnen/stroke/)
- Riksstroke collects data from all 72 Swedish acute care hospitals. Source: [PMC9945185](https://pmc.ncbi.nlm.nih.gov/articles/PMC9945185), from the search snippet.
- Aphasia: "Varje år får cirka 12 000 personer i Sverige afasi" (Region Jönköping, citing Afasiförbundet). Sources: [Region Jönköping document](https://folkhalsaochsjukvard.rjl.se/api/evolution/pdf/11a11846-f0db-4bd5-a42e-298a862f2beb); [core.ac.uk thesis citing Afasiförbundet](https://core.ac.uk/download/43559789.pdf).
- Lower estimates also exist. TV4 says 7,000 to 9,000 Swedes get aphasia each year ([TV4](https://www.tv4.se/artikel/20GcW50ln1hxuiZDpmkegc/larm-om-bristande-stoed-till-afasipatienter-far-inte-traeffa-logoped)). A Karolinska Institutet presentation estimates "litet mer än 8 000" of about 25,000 stroke patients a year ([KI](https://ki.se/media/94164/download)). A Lund-affiliated study on the incidence of aphasia in ischemic stroke also exists ([PubMed 35320798](https://pubmed.ncbi.nlm.nih.gov/35320798/)); I did not read it.

**ICU and intubated patients**
- I found no Swedish national annual count of invasively ventilated ICU patients. SIR (Svenska intensivvårdsregistret) is the national quality register and covered about 92% of Swedish ICUs in 2013. Source: [Läkartidningen on SIR](https://lakartidningen.se/vetenskap/intensivvardsregistrets-roll-vid-riskbedomning-och-prioritering/), from the search snippet.
- Ventilator care lasting 7 days or more made up about 5% of ICU admissions but about 32% of all ICU days (Sahlgrenska thesis based on register data). Source: [University of Gothenburg](https://www.gu.se/nyheter/viktigt-minska-patienters-vardtider-i-respirator-pa-iva)
- Nordic comparator: mechanical ventilation (invasive and non-invasive) was used in 60% of Norwegian ICU stays in 2022. Source: [Norsk intensivregister årsrapport 2022](https://www.helse-bergen.no/49f36f/siteassets/seksjon/intensivregister/documents/arsrapporter/nir-kortversjon-arsrapport-2022.pdf), from the search snippet.
- Communication difficulty is the most commonly reported distressing symptom for ventilated ICU patients. As background, the same paper cites earlier work: about 28% of voiceless ventilated patients report some difficulty, 23% moderate and 49% extreme. Nurses also report frustration when patients cannot report symptoms, pain or needs. Source: [Brambilla et al. 2025, PMC11969292](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11969292/)
- In a table of 175 nurse and ventilated-patient communication exchanges, the topics were physical needs 50.3%, pain 23.5%, endotracheal tube questions 17.2% and emotions 1.1%. Source: [PMC7871491, table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC7871491/table/t2) (the study is not identified in the snippet; verify before quoting on a slide)
- Nurses describe feeling inadequate and frustrated when trying to communicate with conscious, ventilated patients. Source: [Cyprus qualitative study, PMC9714938](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9714938/)
- SPEACS trial (89 intubated patients, 30 nurses, two ICUs): when nurses had communication training and AAC tools, patients used more AAC methods and less often rated communication as highly difficult. Source: search summary pointing to [PMC4053558](https://pmc.ncbi.nlm.nih.gov/articles/PMC4053558) / [PMC3222584](https://pmc.ncbi.nlm.nih.gov/articles/PMC3222584) (the mapping was not verified)

**Current provision and cost of eye gaze**
- Region Skåne's assistive-device range (hjälpmedelssortiment) lists Tobii Dynavox products under "kommunikationshjälpmedel och separat ögonstyrning", including a separate eye tracker for Windows. A warranty of at least 3 years applies to speech devices with eye gaze. No prices are visible in the extracted text. Source: [Region Skåne PDF](https://vardgivare.skane.se/siteassets/1.-vardriktlinjer/hjalpmedel/sortiment/kommunikation---fillistning/kommunikationshjalpmedel-och-separat-ogonstyrning.pdf); a second Skåne PDF ([avancerade samtalsapparater, produktöversikt och avtalsinformation](https://vardgivare.skane.se:443/siteassets/1.-vardriktlinjer/hjalpmedel/sortiment/kommunikation---fillistning/avancerade-samtalsapparater---produktoversikt-och-avtalsinformation.pdf)) returned 403.
- Region Kronoberg lists the Tobii Dynavox I-13 and I-16 as speech devices with eye gaze (samtalsapparater med ögonstyrning). Source: [Region Kronoberg](https://www.regionkronoberg.se/contentassets/f368b9cecc764010b66b7f23e33a931b/kommunikationshjalpmedel.pdf), from the search snippet.
- Region Jönköping: when an assistive device costs more than 20,000 kr to buy, the prescriber must use a decision-support tool (beslutsstöd). Source: [RJL](https://folkhalsaochsjukvard.rjl.se/api/Evolution/pdf/15494eab-ff53-40f4-b784-21062ce8ce14), from the search snippet.
- Region Västerbotten invites patients to try out eye-gaze computers (utprovning av ögonstyrd dator). The device is then given via the patient's speech therapist (logoped) or occupational therapist (arbetsterapeut). Source: [Region Västerbotten](https://regionvasterbotten.se/VLL\Filer\220504_kallelse_bildstöd_ögonstyrd%20dator.pdf), from the search snippet.
- Region Sörmland: a patient fee (egenavgift) may apply to assistive devices. Source: [Region Sörmland](https://samverkan.regionsormland.se/for-vardgivare/hjalpmedel/forskrivarprocessen/regelverk-for-hjalpmedelsforskrivning/synhjalpmedel/dator)
- Price anchors (non-Swedish): Ontario's Ministry of Health approved-price list puts the Tobii Dynavox TD I-16 at 11,305.00 (base) and 20,083.00 (I-16 Eyegaze). The currency is not stated; it is presumably CAD ([Ontario MOH communication aids manual](https://www.ontario.ca/files/2025-03/moh-communication-aids-manual-clinics-en-2025-03-27.pdf)). A Montana loan library estimates the I-16 at USD 10,000 ([MATP](https://montech.ruralinstitute.umt.edu/mtdb/item_view.asp?ID=8894)). Tobii Dynavox does not publish device prices; pricing goes through quotes and funding ([Tobii Dynavox AAC funding](https://www.tobiidynavox.com/AAC-funding)).

### Inferences
- PITCH ONLY: Best "measured problem" line: "Every year in Sweden about 25,000 people have a stroke and thousands lose their speech, around 250 to 450 are diagnosed with ALS, and every ICU has patients who are awake but intubated. For about half of them, communicating is extremely hard." Each number has a source above. Keep the ICU "half" phrasing tied to the cited 49% extreme-difficulty figure.
- PITCH ONLY: Price contrast. Eye-gaze communication devices cost on the order of 10,000 to 20,000 USD or CAD. That is about 100,000 to 200,000 SEK at typical recent exchange rates; the conversion is my estimate, not sourced. They are prescribed one by one through a speech therapist after a trial (utprovning). Blick's pitch is a shared, low-cost bedside tool that works from day one, before (or instead of) a personal device. Be careful: do not claim Blick replaces a Tobii for long-term ALS users. Frame it as "the first days and weeks", "ICU and acute stroke wards" and "while waiting for a prescribed device".
- PITCH ONLY: Use the ICU table (half of exchanges are about physical needs, a quarter about pain) to justify why "Drink / Open / Move" style intents cover most real requests. Consider adding "Pain" as an intent in the story even if it is not in the demo.
- PITCH ONLY: Tobii Dynavox is, to my knowledge, a Swedish company (Stockholm area). I did not verify that in this session. If it is true, it is worth one line: "Sweden already leads in eye gaze; we make it reach the bedside on day one."
- NEEDS CODE (optional): none required for the numbers. Put them on a slide, not in the app.

### Gaps
- No Swedish national annual count of intubated or ventilated ICU patients (SIR's årsrapport and utdataportal were not surfaced).
- No Swedish prevalence figure for locked-in syndrome was searched or found; it is rare, and there are no reliable national numbers in these notes.
- No public SEK price for Tobii Dynavox devices in Swedish regional price lists (the Skåne avtalsinformation PDF returned 403).
- No source was found for caregiver time spent guessing needs, in Sweden or abroad. The ICU frustration and communication-content studies are the closest proxies.
- Riksstroke's own percentages for aphasia or dysarthria at discharge were not found.
- Neuroförbundet's own ALS figure was not found; Socialstyrelsen lists it as a patient organization.

## 4. Who pays and how does it reach patients in Sweden?

### Takeaway
Communication aids in Sweden are prescribed through each region's assistive-device service (hjälpmedelsverksamhet or hjälpmedelscentral, with a logoped or arbetsterapeut doing the trial and prescription, and region-procured product ranges). ICU and acute stroke equipment is bought by regional hospitals. A credible one-liner: "Regions buy Blick as shared bedside equipment for ICU and stroke wards, then prescribe it at home through the same hjälpmedel channel that buys Tobii today."

### Cited Findings
- Regions publish procured product ranges (sortiment) for communication aids and eye gaze, including Tobii Dynavox, with agreement terms (avtalsinformation). Sources: [Region Skåne range](https://vardgivare.skane.se/siteassets/1.-vardriktlinjer/hjalpmedel/sortiment/kommunikation---fillistning/kommunikationshjalpmedel-och-separat-ogonstyrning.pdf); [Region Örebro sortimentsöversikt](https://vardgivare.regionorebrolan.se/siteassets/media/hjalpmedel/hjalpmedelsoversikt/kommunikation/sortimentsoversikt/kommunikationshjalpmedel---sortimentsoversikt.pdf)
- Prescription runs through a trial (utprovning) with a logoped or arbetsterapeut ([Region Västerbotten](https://regionvasterbotten.se/VLL\Filer\220504_kallelse_bildstöd_ögonstyrd%20dator.pdf)). Devices above 20,000 kr trigger a formal decision-support step ([Region Jönköping](https://folkhalsaochsjukvard.rjl.se/api/Evolution/pdf/15494eab-ff53-40f4-b784-21062ce8ce14)). Prescriptions are typically handled in Visma WebSesam and governed by regional hjälpmedel handbooks (search summary, same RJL and Skåne sources).
- Patient fees (egenavgift) may apply, and consumer products are treated differently from medical devices for patient injury insurance (patientskadeförsäkring). Source: [Region Sörmland regelverk](https://samverkan.regionsormland.se/for-vardgivare/hjalpmedel/forskrivarprocessen/regelverk-for-hjalpmedelsforskrivning/synhjalpmedel/dator)
- Health-hackathon rubrics explicitly score business model, go-to-market (users, customers, regulators, beneficiaries) and a specific ask. Source: [HSIL PDF](https://hsph.harvard.edu/wp-content/uploads/2026/11/HSIL-Hackathon-2027-Judging-Rubric-Pitch-Tips.pdf)

### Inferences
- PITCH ONLY: Two customer paths. (1) The region as hospital operator: ICU, stroke units and neuro wards buy it as shared bedside equipment from the hospital budget. Fast to pilot, because it is one ward and one department head. (2) The region as hjälpmedel provider: a home version for ALS or post-stroke patients, prescribed via logoped or arbetsterapeut, sitting below the 20,000 kr decision-support threshold if hardware stays cheap. The kommuner (hemtjänst, särskilt boende, LSS housing) benefit through the caregiver pager, but who pays there is not sourced; present it as a later market.
- PITCH ONLY: The business line could be: "Software subscription per bed or per ward, on commodity hardware (webcam plus ESP32), sold to regions; first pilot in Region Skåne." Give the hardware bill of materials from your own parts list; I found no sourced ESP32 kit price.
- PITCH ONLY: The ask could be: "An introduction to one ICU or stroke unit in Region Skåne (for example via LU Innovation, which hosts X-Lab) for a 4-week pilot measuring time from need to response." Keep it to one specific next step.
- PITCH ONLY: Be ready for the regulatory question. A tool that conveys patient needs at the bedside would likely be a medical device under EU MDR once it makes clinical claims. This is unsourced; say "we'd start as a communication aid in a supervised pilot and go through MDR classification before clinical use" rather than claiming any class.
- PITCH ONLY: The privacy angle for Swedish audiences: "face video never leaves the laptop" speaks directly to patient data (patientdata) concerns. Be precise about what goes to Claude (an object crop from the scene camera, not the face).

### Gaps
- No sourced information on kommun or LSS funding of communication aids or caregiver alert systems.
- No sourced Swedish price for ESP32 or Atech kits.
- No sourced MDR classification guidance for AAC or eye-gaze software.
- No sourced example of a Swedish region procuring software-only AAC on commodity hardware.
