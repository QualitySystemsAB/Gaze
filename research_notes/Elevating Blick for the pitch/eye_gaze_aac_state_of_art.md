# Eye-gaze AAC for people who cannot speak or move: state of the art, limits, and where Blick can claim novelty

Research date: 12 Dec 2026. Source years are given in brackets. Anything older than 2022 is flagged "(older)". Prices are vendor or funder figures, not negotiated prices.

## Q1. Commercial and consumer eye-gaze AAC: price, setup, calibration, speed, abandonment

### Takeaway
Dedicated eye-gaze speech devices still cost roughly 20,000 (CAD, funder price) with eye gaze, need a quote, a mount, installation and training, and deliver about 10 words per minute. Free camera-only options now exist (Google Look to Speak since 2020, Apple iOS 18 Eye Tracking since 2024), so "cheap webcam gaze" by itself is no longer a novelty claim. I found no reliable abandonment rate specific to eye-gaze AAC.

### Cited Findings

**Price and what you get**
- Tobii Dynavox does not publish a list price for the TD I-Series (I-13 / I-16). The US page directs buyers to "request a quote" ([Tobii Dynavox TD I-Series](https://us.tobiidynavox.com/products/i-series)).
- Ontario's Assistive Devices Program schedule (effective Feb 2025) lists approved prices of about 10,906 for a standard TD I-13 and about 20,083 for an I-13 with eye gaze. The currency is not stated; it is most likely CAD. These are funder prices, not retail ([Ontario MOH Communication Aids manual, 2025](https://www.ontario.ca/files/2025-03/moh-communication-aids-manual-clinics-en-2025-03-27.pdf)).
- TD Pilot (Tobii Dynavox's iPad-based eye-gaze device): no public price, quote only, with a note that funding may be available depending on country ([Tobii Dynavox TD Pilot](https://us.tobiidynavox.com/products/td-pilot)).
- Eyegaze Edge (Eyegaze Inc.): price on request. The package includes the tablet, an articulating table mount, on-site installation, caregiver training and a year of support/warranty ([Eyegaze Edge](https://eyegaze.com/products/eyegaze-edge/)).
- Irisbond Hiru (eye tracker only, connects to Windows and iOS): listed at 3,000 (currency not stated; Canadian reseller) ([Bridges Canada, Irisbond Hiru](https://bridges-canada.com/products/irisbond-hiru-eye-tracker)). An iPad eye-tracking bundle (VersaEye) is listed at 6,995 by an Australian retailer, probably AUD ([Liberator Australia](https://liberator.net.au/?p=4268)).
- Tobii Dynavox Communicator 5 is marketed as offering "quicker typing speeds for eye gaze users through dwell-free typing", but the vendor gives no measured words-per-minute figure ([Tobii Dynavox Communicator 5](https://www.tobiidynavox.com/pages/communicator-5)).

**Free and consumer options (camera only)**
- Google Look to Speak (Dec 2020, older but still current): free Android app (Android 9+). The user looks left or right to halve a list of phrases until one is chosen, then the phone speaks it. Default list is 16 customizable phrases in two columns; gaze sensitivity is adjustable; the phone must be mounted slightly below eye level; data never leaves the phone ([Google blog, Look to Speak](https://blog.google/outreach-initiatives/accessibility/look-to-speak/); [9to5Google](https://9to5google.com/2020/12/08/google-look-to-speak/)).
- Apple Eye Tracking (announced May 2024, shipped in iOS/iPadOS 18): uses only the front camera and on-device machine learning; setup by following a dot around the screen; Apple advises a stable surface about 1.5 feet from the face; Dwell Control turns on automatically and is configured via AssistiveTouch; setup and control data stays on the device ([MacRumors, May 2024](https://www.macrumors.com/2024/05/15/ios-18-accessibility-features); [9to5Mac, Sep 2024](https://9to5mac.com/2024/09/19/turn-on-iphone-eye-tracking-ios-18/); [AppleInsider](https://appleinsider.com/articles/24/06/13/eye-tracking-lets-you-navigate-ios-18-without-touching-your-iphone)). Note: this is a general device-control feature, not an AAC vocabulary system.
- Microsoft GazeSpeak (2017, older): smartphone eye-gesture AAC for people with ALS, designed as a low-cost alternative to commercial eye trackers ([Microsoft Research, GazeSpeak](https://microsoft.com/en-us/research/uploads/prod/2017/01/gazespeakUpdated.pdf)).

**Webcam and MediaPipe projects (2025 to 2026, mostly non-peer-reviewed)**
- Eye2Voice (UC Berkeley MIDS capstone, 2026): browser-based gaze-to-speech using MediaPipe in the browser so raw video stays on the device. It frames the gap as existing tools "require thousands of dollars and weeks of specialized setup". Evaluated with one speech-language pathologist and one caregiver ([UC Berkeley iSchool, Eye2Voice](https://www.ischool.berkeley.edu/projects/2026/eye2voice-gaze-speech-application-individuals-disabilities)).
- GazeKeys (hackathon project): laptop webcam AAC using MediaPipe FaceMesh iris tracking at about 30 fps, with phrase prediction and TTS. The author reports about 100 to 200 px of noise, "manageable for large targets but difficult for normal UI" ([Devpost, GazeKeys](https://devpost.com/software/gazekeys)).
- EyeCon (engrXiv preprint): MediaPipe gaze pointing plus offline Vosk voice commands for hands-free computer control; general navigation, not AAC ([engrXiv](https://engrxiv.org/preprint/download/5733/9554/7978)).

**Speed**
- Gaze typing is usually below 10 wpm, versus conversational speech far above that ([Cai et al., Nature Communications 2024, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11530652)).
- Eye-gaze keyboard input allows about 10 to 20 wpm versus about 180 wpm for spoken speech (older, 2016/2017) ([Microsoft Research, AAC self-expression paper](https://microsoft.com/en-us/research/wp-content/uploads/2016/10/aacselfexpression-1.pdf)). The AACrobat paper calls high-tech gaze devices "extremely slow (about 10 words per minute)" and gaze tracking "difficult and highly error prone"; able-bodied dwell typing can reach about 20 wpm and dwell-free typing has a theoretical ceiling of about 46 wpm (older) ([Microsoft Research, AACrobat](https://microsoft.com/en-us/research/wp-content/uploads/2016/10/AACrobat-1.pdf)).

**Acceptance, use and abandonment**
- 96% of people with ALS in Ball, Beukelman and Pattee (2004, older) accepted AAC technology immediately or after a brief delay (cited in [ATIA research article, Eye Gaze Access in ALS](https://www.atia.org/wp-content/uploads/legacy/files/public/Research_Article-Eye_Gaze_Access_ALS_4AF258B.doc)).
- In the same ATIA-hosted late-stage ALS study, one participant's eye tracking became increasingly unreliable as ALS progressed and he stopped using his speech device about 4 years before the study ([ATIA research article](https://www.atia.org/wp-content/uploads/legacy/files/public/Research_Article-Eye_Gaze_Access_ALS_4AF258B.doc)).
- Linse et al. (2018, older): 11 patients with advanced ALS (82% invasively ventilated, mean disease duration 6.5 years), 9 next-of-kin and 10 professional caregivers. Patients used eye-tracking systems roughly nine hours a day, rated them highly, and use was associated with higher psychological wellbeing. Relatives and professional caregivers raised "critical aspects" ([Frontiers in Neurology / ALS-FTD 2018 record via Alzforum](https://www.alzforum.org/papers/usability-eyetracking-computer-systems-and-impact-psychological-wellbeing-patients-advanced); [PMC6072854](https://pmc.ncbi.nlm.nih.gov/articles/PMC6072854)).
- Common reasons for AAC abandonment cited by practitioners: poor device matching, inadequate training and lack of ongoing support for the user, family and professionals ([MedBridge, 2022](https://www.medbridge.com/blog/beating-the-odds-in-aac-device-abandonment)).

### Inferences
- The price gap Blick can cite is real: a funded TD I-13 with eye gaze is about 20,000 (CAD) and arrives with installation and training, while Blick runs on a laptop webcam plus a second camera and two ESP32 boards. But Look to Speak and Apple Eye Tracking are already free and camera-only, so the pitch should not lead with "cheap gaze tracking"; it should lead with what Blick does with the gaze (real objects, intents, caregiver routing).
- Blick's measured error (about 7 to 10% of screen width) is in the same range as GazeKeys' reported 100 to 200 px noise on a laptop screen, which is why large targets (objects, three intent tiles) are the right design and a full keyboard is not.
- The commercial devices' value is reliability (infrared illumination, robust tracking, mounts, training, support). That is the bar judges will compare against.

### Gaps
- No public US/EU list price found for TD I-Series, TD Pilot or Eyegaze Edge; only the Ontario funder schedule and reseller listings. No Swedish (hjälpmedelscentral) pricing found.
- No peer-reviewed words-per-minute figure found for TD Snap or Communicator 5 with ALS users.
- No reliable, citable abandonment percentage for eye-gaze AAC specifically. The often-quoted general assistive-technology abandonment figure (Phillips and Zhao 1993, about 29%) was not verified in this session and is very old.
- No peer-reviewed 2025/2026 evaluation of a webcam/MediaPipe AAC system with disabled users was found; existing work is demos, capstones and preprints.
- Apple Eye Tracking accuracy figures and use with AAC apps (for example TD Snap on iPad) were not found.

## Q2. Gaze selection of real physical objects, and LLM-assisted AAC: what was measured and what users want

### Takeaway
Gaze on real objects has been studied mostly for robot arms using head-mounted trackers or robot cameras, not for communication with a caregiver. Camera-context AAC exists (Microsoft SceneTalk 2017, photo-based vocabulary 2021 to 2022, ImageTalk 2025, GenAI for just-in-time visual scene displays 2024), and LLM phrase expansion for ALS eye-gaze users is published (SpeakFaster, Nature Communications 2024). Users consistently ask for speed but also for control, accuracy and their own voice: LLM output that "deviated from the facts" or used words they would not use was a top complaint.

### Cited Findings

**Gaze on real objects (robotics and assistive control)**
- Eye-Tracking-Driven Control for assistive robotic arms (arXiv, 2026): moves object localization onto a robot-mounted (eye-in-hand) camera so the system depends less on precise gaze accuracy; uses eye-tracking glasses plus the robot camera; framed for wheelchair-mounted arms ([arXiv 2601.17404](https://arxiv.org/html/2601.17404)).
- Wizard-of-Oz studies on eye-tracking shared control for robotic arms (arXiv, 2025) examine design choices for gaze-based object selection ([arXiv 2505.23147](https://arxiv.org/html/2505.23147v2)).
- MIHRaGe (arXiv, 2025): mixed-reality gaze-oriented robot control with real-time visual feedback for users with severe motor impairments ([arXiv 2505.03929](https://arxiv.org/pdf/2505.03929)). Another 2025 paper uses an egocentric MR headset for gaze-guided manipulation and argues joystick control is demanding ([arXiv 2510.22113](https://arxiv.org/pdf/2510.22113v1)).
- Eye-tracking glasses plus RGB-D camera achieved about 4.7 cm 3D gaze accuracy across 8 subjects (2018, older) ([arXiv 1809.08095](https://ar5iv.arxiv.org/html/1809.08095)).
- Sakamaki et al. (2020, older): mapped gaze from a stationary (screen-type) eye tracker onto physical objects using a homogeneous transformation; auditory and vibrotactile feedback improved selection accuracy; suggested for power-wheelchair destination selection ([Disability and Rehabilitation: Assistive Technology](https://informahealthcare.com/doi/abs/10.1080/17483107.2020.1729874); [PDF](https://www.ece.ualberta.ca/~tbs/pmwiki/pdf/DRAT-Sakamaki-2020.pdf)).

**Camera and photo context for AAC**
- SceneTalk (Microsoft Research, 2017, older): gaze-based AAC prototype for ALS that uses the device camera to recognize objects and suggest relevant words and phrases ([Microsoft Research, SceneTalk PDF](https://microsoft.com/en-us/research/wp-content/uploads/2017/04/scenetalk.pdf)). ImageTalk cites the related Kane and Morris (2017) work as "image recognition with eye gaze for people with ALS" ([arXiv 2512.09610](https://arxiv.org/html/2512.09610v1)).
- Also cited by ImageTalk as prior camera/photo AAC: Black et al. (2016) ACE-LP using environmental and photo data for language prediction; Fontana de Vargas and Moffatt (2021) and Fontana de Vargas et al. (2022) on automated vocabulary from photographs ([arXiv 2512.09610](https://arxiv.org/html/2512.09610v1)).
- ImageTalk (arXiv, Dec 2025): user picks photos and keywords; image captioning (ViT + GPT-2) and object detection (DETR) feed GPT-3.5, which writes a first-person story. Tested with 10 proxy users and 5 people with motor neurone disease. Measured keystroke savings and semantic similarity, not speed. End users: 96.4% keystroke savings (automated) versus 75.6% for a keyword-only benchmark; 4 of 5 were more satisfied after "steering" (editing the extracted image information). Complaints: output "overly exaggerated", "deviated from the facts", and used "complicated words and sentence structures that I won't use". Users wanted to correct misidentified image details and set their own language style ([arXiv 2512.09610](https://arxiv.org/html/2512.09610v1)).
- Just-in-time (JIT) visual scene displays: a partner photographs the actual activity or object and adds selectable hotspots in real time (Holyfield, Light and colleagues; toddler study 2017, adolescent study 2019, both older). A preliminary study in children with autism suggested context-aware AAC increased linguistic participation ([NSF PAR](https://par.nsf.gov/servlets/purl/10575034); [Penn State AAC](https://aac.psu.edu/research-2/technology-design); [ASHA Perspectives 2022](https://pubs.asha.org/doi/10.1044/2022_PERSP-22-00162)).
- ASSETS 2024 (Zastudil, Holyfield, Kapp, MacNeil and others): generative AI-created communication options for JIT programming aligned well with those created by SLPs and AAC specialists. A 2025 follow-up evaluated GenAI as a design partner for pre-service SLPs on creation time, quality and confidence, and asks whether it "helps or homogenizes" ([arXiv 2507.21811](https://arxiv.org/html/2507.21811v1)).

**LLM-assisted AAC**
- SpeakFaster (Cai et al., Nature Communications, Nov 2024): users type word initials and a fine-tuned 64B LaMDA model expands them into full phrases. Two eye-gaze typing users with ALS reached text-entry rates 29 to 60% faster than baselines, with keystroke and motor-action savings; a 19-person non-AAC pilot showed motor savings in line with simulation; users learned it in about 20 to 50 phrases ([PMC11530652](https://pmc.ncbi.nlm.nih.gov/articles/PMC11530652); [Google Research blog](https://research.google/blog/speakfaster-revolutionizing-communication-for-people-with-severe-motor-impairments/)). The blog reports a 61.3% speed increase (p = 0.011) for one ALS user in the scripted phase ([Google Research blog](https://research.google/blog/speakfaster-revolutionizing-communication-for-people-with-severe-motor-impairments/)).
- Valencia et al. (CHI 2023): examined how AI language models can improve the quality and variety of AAC text suggestions, with no camera input ([UCL Discovery PDF](https://discovery.ucl.ac.uk/10185220/1/3544548.3581560.pdf)).
- Gaines and Vertanen (2025): a method for character predictions from a subword LLM beat a classification layer, a byte-level LLM and an n-gram model for character-based AAC ([arXiv 2501.10582](https://arxiv.org/html/2501.10582v1)).
- Other LLM AAC prior work cited by ImageTalk: KWickChat (Shen et al. 2022), context-aware abbreviation expansion (Cai et al. 2022), SpeakFaster Observer (Cai et al. 2023), Tinkerable-AAC (Yang and Kristensson 2023) ([arXiv 2512.09610](https://arxiv.org/html/2512.09610v1)).

### Inferences
- Blick should not claim "first camera-aware AAC" or "first LLM AAC": SceneTalk (2017) already used a camera with gaze AAC for ALS, and SpeakFaster, ImageTalk and the ASSETS 2024 JIT work already pair AI with AAC.
- What none of the found work combines: (1) a fixed bedside scene camera showing live real objects, (2) gaze from a commodity webcam landing on those objects as the selection target, (3) an LLM generating per-object action intents (Drink / Open / Move) rather than typed text or stories, and (4) delivering the request to a caregiver channel (speaker or pager). Robot-arm work selects objects to act on them physically; AAC work selects words. Blick selects an object to request a human action. That combination is the defensible novelty claim.
- Prior work measured keystroke savings, wpm, semantic similarity and satisfaction. Blick's natural metrics are different and could be framed as new: time from intent to caregiver notification, selections per minute, false-activation rate, and caregiver response time.
- The ImageTalk complaints map directly onto Blick risks: misnamed objects and over-elaborate Swedish phrasing. A user "steering" or correcting step (and short, plain intents) is the evidence-backed mitigation.

### Gaps
- I did not find a study that uses a fixed scene camera plus screen-based gaze to select real objects for communication requests to a caregiver. Absence in about 20 searches is suggestive, not proof; a targeted ACM DL search ("scene camera AAC", "gaze object request caregiver") would strengthen the claim.
- I did not fetch the SceneTalk PDF or Valencia et al. CHI 2023, so their participant counts and user-stated wants are not reported here.
- No evidence found on vision-LLM object naming accuracy in a bedside or hospital setting.

## Q3. Known problems (Midas touch, dwell fatigue, blink reliability, ptosis, glasses, lighting, ICU) and evidence-based mitigations

### Takeaway
The core failure modes are well documented: Midas touch versus slow dwell, calibration drift (users recalibrating many times a day), eyelid weakness and fatigue in ALS, and in the ICU only about two-thirds of intubated patients complete setup, calibration and selection. Evidence supports dwell around 500 to 1000 ms for typing-sized targets (longer dwell trades speed for accuracy), adaptive dwell, multimodal feedback, and keeping a low-tech fallback, since for yes/no needs a board matched an eye tracker in a small ICU pilot.

### Cited Findings

**Midas touch and dwell time**
- Longer dwell slows selection; shorter dwell causes unintended selections (the Midas touch problem) ([Mott et al., CHI 2017, cascading dwell](https://faculty.washington.edu/wobbrock/pubs/chi-17.02.pdf)).
- Best overall gaze-typing performance came at 500 ms dwell (Helmert, Pannasch and Velichkovsky 2008, older) ([Journal of Eye Movement Research](https://www.mdpi.com/1995-8692/2/4/22)).
- A Japanese KAKEN project found mistakes clustered at 200 and 400 ms dwell (Midas touch) and concluded 600 or 800 ms suited viewers of any age ([KAKEN report](https://kaken.nii.ac.jp/ja/report/KAKENHI-PROJECT-20K20866/20K208662022jisseki)).
- Cascading dwell (CHI 2017, older): dynamically lowers dwell time for keys likely to be selected next to speed eye typing ([Mott et al., CHI 2017](https://faculty.washington.edu/wobbrock/pubs/chi-17.02.pdf)).
- Auditory and vibrotactile feedback improved accuracy when selecting physical objects with gaze (2020, older) ([Sakamaki et al.](https://informahealthcare.com/doi/abs/10.1080/17483107.2020.1729874)).

**Calibration, fatigue, eyelids, oculomotor decline in ALS**
- Users with motor impairments can find it hard to keep a stable head position or take part in traditional calibration; the EyeO paper proposes autocalibrating gaze from gaze input ([EyeO, arXiv 2307.15039](https://arxiv.org/pdf/2307.15039)).
- Reported in search snippets from this batch of sources (not individually verified, see Gaps): ALS community members described recalibrating "as often as 50 times a day"; one ALS study listed nystagmus (8.8%), onset of eyelid ptosis (16.2%) and increased fatigue as the most frequent consequences of device use; a late-stage ALS review notes eyes may become dry due to poor eyelid function, ptosis can develop, and people may limit use due to eye-movement fatigue; the one participant who discontinued in one study had onset of impaired eyelid control during training (candidate sources: [ATIA ALS eye gaze article](https://www.atia.org/wp-content/uploads/legacy/files/public/Research_Article-Eye_Gaze_Access_ALS_4AF258B.doc); [Frontiers in Human Neuroscience 2020](https://frontiersin.org/articles/10.3389/fnhum.2020.595890/pdf); [CORE PDF](https://core.ac.uk/download/479052594.pdf); [arXiv 2509.23518](https://www.arxiv.org/pdf/2509.23518)).
- Eye movements were long assumed spared in ALS, but some patients progress to a complete locked-in state with total loss of voluntary eye movement ([Journal of Neurology 2023](https://link.springer.com/article/10.1007/s00415-023-11957-y)). Oculomotor abnormalities were seen in 35.0% of cognitively impaired ALS patients (versus 11.4% in Alzheimer's) ([PMC10336825](https://pmc.ncbi.nlm.nih.gov/articles/PMC10336825)). Eye-movement deficits follow a staging pattern, executive control first, then brainstem pathways ([PMC4641606](https://pmc.ncbi.nlm.nih.gov/articles/PMC4641606/)).
- Caregivers are heavily relied on to set up and run gaze tracking ([Frontiers in Human Neuroscience 2020](https://frontiersin.org/articles/10.3389/fnhum.2020.595890/pdf)).

**ICU constraints**
- Bodet-Contentin, Ehrmann et al., Minerva Anestesiologica 2022: 151 awake intubated patients across 4 ICUs with an ICU-specific eye tracker; 97 (64%) fully completed installation, calibration and selection of all three icons; 124 (82%) selected at least one; patients, relatives and caregivers reported high satisfaction ([DOI 10.23736/S0375-9393.22.16275-9](https://dx.doi.org/10.23736/S0375-9393.22.16275-9); [ORBi](https://orbi.uliege.be/handle/2268/288834)).
- Same French group, Critical Care 2022: an eye-tracking oral comprehension test in 53 ICU patients and 60 healthy volunteers ([PMC9508751](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9508751/)). A letter in reply argued that patients can fail an automated comprehension test while still being able to report needs ([PMC9773600](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9773600/)).
- Ull et al. (2020, older): first experiences communicating with mechanically ventilated ICU patients using eye tracking (cited in the [Minerva 2022 record](https://www.aminer.cn/pub/627f8ab15aee126c0f98b26a/eye-tracking-communication-with-intubated-critically-ill-patients-a-proof-of-concept)).
- Surgical ICU pilot (2018, older): in 12 patients, a communication board was as accurate as a speaking eye-tracking device for yes/no basic-needs questions (no significant difference, p = 0.14), but without a device some other needs would have been hard to identify ([PMC6144907](https://pmc.ncbi.nlm.nih.gov/articles/PMC6144907)).
- Registered trials: Emory Eye-Control trial (wearable tracker; patient answers with blinks or eye direction; outcomes include safety, tolerability, ease of use, communication and delirium) ([NCT04582149](https://clinicaltrials.gov/study/NCT04582149)); RCT of an eye-tracking interactive agent versus conventional techniques, about 54 non-verbal ICU patients ([NCT07429695](https://clinicaltrials.gov/study/NCT07429695)); French CESAR feasibility study, completion expected 2027 ([NCT07251530](https://clinicaltrials.gov/study/NCT07251530)); another eye-tracking tool for non-verbal ICU patients ([NCT07205419](https://clinicaltrials.gov/study/NCT07205419)).

**Glasses, lighting**
- Apple advises wiping the front camera, keeping the device stable at about 1.5 feet, and recalibrating if accuracy drops ([9to5Mac](https://9to5mac.com/2024/09/19/turn-on-iphone-eye-tracking-ios-18/)). Look to Speak requires a clear view of the eyes and a secure mount slightly below eye level ([Google blog](https://blog.google/outreach-initiatives/accessibility/look-to-speak/)).

### Inferences
- Blick's 2 s object dwell and 1.2 s tile dwell are 2 to 4 times longer than the 500 to 800 ms values from typing studies. That is defensible because webcam noise is much higher and targets are few and large, and literature says longer dwell raises accuracy at the cost of speed; but judges may ask about fatigue. Adaptive dwell (shorter for likely targets, as in cascading dwell) is a ready, cited next step that fits Blick's behaviour learner.
- The double-blink confirm is the riskiest design choice for ALS: eyelid weakness and ptosis are reported side effects/progression features, and blink-based input degrades exactly when the person depends on it. An alternative confirm (look-away gesture like Look to Speak, second dwell, or partner-assisted yes/no) should be available.
- ICU positioning (supine, head of bed raised, tubes, nurse traffic) and night lighting are unaddressed by a laptop RGB webcam. Commercial ICU trackers and Tobii devices use infrared illumination, which works in low light; Blick has no evidence yet for night use.
- The ICU data supports Blick's narrow scope: in the ICU most needs are basic (drink, pain, position, call nurse), a 3-intent menu per object matches that, and a low-tech fallback is as accurate for yes/no.

### Gaps
- The 50 recalibrations/day, 16.2% ptosis and 8.8% nystagmus figures came from search snippets whose exact source page I did not open; verify before quoting on stage.
- No study found that measures blink-detection reliability (double blink as a confirm) in ALS or ICU users specifically.
- No evidence found on webcam (RGB, non-infrared) tracking accuracy with glasses, in dim light, or in supine position.
- No source found on switch-scanning fallback outcomes specifically paired with eye gaze; this is standard clinical practice but was not sourced in this session.
- A 2021 study reportedly rated 250 to about 1000 ms dwell as usable for object selection, with longer dwell giving higher success and fewer corrections; I could not confirm its exact URL, so it is not cited above.

## Q4. Where Blick is genuinely different, and gaps judges might ask about

### Takeaway
Blick's credible novelty is the combination, not any single part: gaze from a laptop webcam selects real objects seen by a second bedside camera, a vision LLM names them with zero training, an LLM proposes three actionable intents per object, and the request is routed to a speaker or caregiver pager. Each part has prior art (free camera gaze, SceneTalk, ImageTalk, JIT VSD with GenAI, robot-arm gaze selection), so the pitch must name those and show the loop they do not close. The biggest exposure is the lack of any testing with target users, blink confirm in ALS, night/ICU conditions, and cloud LLM accuracy and privacy.

### Cited Findings
- Symbol grids and typing remain the default in commercial devices, and gaze typing is about 10 wpm ([AACrobat](https://microsoft.com/en-us/research/wp-content/uploads/2016/10/AACrobat-1.pdf); [Cai et al. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11530652)).
- Prior camera-context AAC used the camera to suggest words (SceneTalk 2017) or to write stories from photos (ImageTalk 2025), not to target live real objects with gaze and dispatch a request ([SceneTalk](https://microsoft.com/en-us/research/wp-content/uploads/2017/04/scenetalk.pdf); [ImageTalk](https://arxiv.org/html/2512.09610v1)).
- Visual scene displays with real photos are an established AAC concept, and GenAI-made options align well with SLP-made ones (ASSETS 2024), which supports Blick's "real objects instead of symbols" direction ([arXiv 2507.21811](https://arxiv.org/html/2507.21811v1); [Penn State AAC](https://aac.psu.edu/research-2/technology-design)).
- Robot-arm research shows offloading object localization to a scene camera reduces dependence on precise gaze accuracy, the same principle Blick uses with YOLOE ([arXiv 2601.17404](https://arxiv.org/html/2601.17404)).
- Free competitors keep data on device (Look to Speak, Apple Eye Tracking, Eye2Voice) ([Google](https://blog.google/outreach-initiatives/accessibility/look-to-speak/); [MacRumors](https://www.macrumors.com/2024/05/15/ios-18-accessibility-features); [Eye2Voice](https://www.ischool.berkeley.edu/projects/2026/eye2voice-gaze-speech-application-individuals-disabilities)).
- Users of LLM AAC complained about invented facts and unnatural vocabulary and wanted to correct the AI's reading of the image ([ImageTalk](https://arxiv.org/html/2512.09610v1)).
- ALS users rely on caregivers to set up and run gaze systems, and caregivers of long-term users raised concerns of their own ([Frontiers 2020](https://frontiersin.org/articles/10.3389/fnhum.2020.595890/pdf); [Linse et al. 2018 record](https://www.alzforum.org/papers/usability-eyetracking-computer-systems-and-impact-psychological-wellbeing-patients-advanced)).

### Inferences

**Novelty claims Blick can credibly make (with prior art named)**
1. Real objects as the vocabulary: the AAC "page" is the live bedside scene, not a symbol grid or a stored photo. Closest prior art: JIT visual scene displays (partner takes a photo manually) and SceneTalk (camera suggests words). Blick removes the partner step and makes the object itself the selectable target.
2. Zero-training, open vocabulary: YOLOE plus a vision LLM names whatever is there (including brands) and an LLM writes the Swedish question and three intents per object. Closest prior art: ImageTalk (photo to story) and ASSETS 2024 GenAI JIT options. Blick's output is an action request, not narrative text.
3. Closing the loop to a human: the selection becomes a spoken request at the bedside or a page to a caregiver over ESP-NOW, with presence detection. None of the AAC or robot papers found routes the request to a caregiver device; commercial devices speak aloud and stop there.
4. Commodity hardware and Swedish language out of the box, at a fraction of a 20,000 (CAD) funded device. This is a supporting point, not the headline, because Apple and Google gaze are free.
5. Personalization from behaviour (learner weighting eye pointing, dwell, returns) aligns with adaptive-dwell research and could be pitched as a path toward fewer false activations.

**Gaps judges are likely to probe**
- Evidence: no testing yet with people with ALS, locked-in syndrome or ICU patients; prior work tested with 2 to 12 target users at minimum (SpeakFaster 2, ImageTalk 5, ICU pilot 12, Linse 11).
- Confirm gesture: double blink may fail with ptosis or eyelid weakness; offer a no-blink path.
- Accuracy and drift: 7 to 10% screen-width error with ridge regression; how often does it need recalibration, and can the person recalibrate without a caregiver? (EyeO-style autocalibration is a cited direction.)
- Conditions: supine position, night lighting, glasses, oxygen masks or tubes, head turned; RGB webcams lack the infrared robustness of commercial trackers.
- LLM failure modes: wrong object name, wrong or unsafe intent (for example offering "Drink" to a nil-by-mouth patient), latency, and needing an internet connection; mitigation is caregiver-editable intents and a fixed fallback set.
- Privacy and regulation: face video stays local, but object crops go to a cloud LLM; hospital use in Sweden/EU would raise data-protection and medical-device questions (not researched here).
- Speed metric: Blick is not a text-entry system, so wpm comparisons do not apply; define and report time-to-request and false-activation rate instead.
- Progression: in late ALS or CLIS, voluntary eye movement can be lost entirely; Blick, like all gaze AAC, then needs a different channel.

### Gaps
- Confirmation that no published system combines scene-camera object targeting, LLM intents and caregiver dispatch rests on about 20 searches; a focused ACM DL / Google Scholar check is recommended before saying "first" on stage.
- No data found on caregiver-pager or nurse-call integration for AAC devices (for example whether Tobii or Eyegaze devices integrate with nurse call systems); worth a quick check, as it bears on claim 3.
- Swedish-language market and funding (regional hjälpmedel prescription of eye-gaze devices) not researched.
- EU MDR classification for a software AAC device with LLM components not researched.
