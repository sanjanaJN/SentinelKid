# SentinelKid — VTU / Canara Engineering College Mini Project Report Content

> **How to use this file:** Every chapter, table, diagram, pseudocode block, and IEEE reference below follows your exact college template (`A MINI PROJECT REPORT`, Canara Engineering College, 2026–27). Replace only the `[Bracketed Placeholders]` (Student Names, USNs, and your actual Guide/HOD names if different from the template) and insert your captured app screenshots in Chapter 4.5 and Chapter 5.2.

---

## FRONT PAGE (COVER PAGE)

Visvesvaraya Technological University, Belagavi – 590018.

**A MINI PROJECT REPORT**  
**ON**  
**SentinelKid: AI-Powered Child Online Safety & Intelligent Parental Monitoring System**

*Submitted in partial fulfillment for the award of degree of*  
**BACHELOR OF ENGINEERING**  
**IN**  
**COMPUTER SCIENCE AND ENGINEERING**

*Submitted by*

| Name | USN |
|---|---|
| `[Team Member 1 Name]` | `[USN 1]` |
| `[Team Member 2 Name]` | `[USN 2]` |
| `[Team Member 3 Name]` | `[USN 3]` |
| `[Team Member 4 Name]` | `[USN 4]` |

*Under the Guidance of*  
**`[Guide Name, e.g., Dr. Rajgopal K T]`**  
`[Designation, e.g., Associate Professor]`, Department of CS&E

**DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING**  
**CANARA ENGINEERING COLLEGE**  
*(An Autonomous Institution, Under VTU, Belagavi and Recognized by AICTE, Accredited by NBA (CSE) and NAAC ‘A’ GRADE)*  
Sudhindra Nagar, Benjanapadavu, Mangaluru - 574219.  
**2026-27**

---

## CERTIFICATE

**CANARA ENGINEERING COLLEGE**  
*(An Autonomous Institution, Under VTU, Belagavi and Recognized by AICTE, Accredited by NBA (CSE) and NAAC ‘A’ GRADE)*  
Sudhindra Nagar, Benjanapadavu, Mangaluru - 574219, Karnataka.

**DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING**

**CERTIFICATE**

This is to certify that the mini project work entitled **SentinelKid: AI-Powered Child Online Safety & Intelligent Parental Monitoring System** carried out by `[Member 1 Name]` (`[USN 1]`), `[Member 2 Name]` (`[USN 2]`), `[Member 3 Name]` (`[USN 3]`), and `[Member 4 Name]` (`[USN 4]`), bonafide students of **CANARA ENGINEERING COLLEGE, BENJANAPADAVU** in partial fulfillment for the award of **BACHELOR OF ENGINEERING** in **COMPUTER SCIENCE AND ENGINEERING** of the **VISVESVARAYA TECHNOLOGICAL UNIVERSITY, BELAGAVI** during the year **2026-27**. It is certified that all corrections/suggestions indicated for Internal Assessment have been incorporated in the report. The project report has been approved as it satisfies the academic requirements in respect of Mini Project work prescribed for the said degree.

\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_  
**Signature** &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; **Signature**  
Project Guide &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Head of Department

---

## ACKNOWLEDGEMENT

It is our great pleasure to acknowledge the assistance and contributions of all the people who helped us to make our Mini Project successful.

We wish to express our deepest gratitude to our project guide **`[Guide Name, e.g., Dr. Rajgopal K T]`**, `[Designation]`, Department of Computer Science and Engineering, CEC, Mangalore, for their invaluable support, guidance, and encouragement throughout the duration of this project.

We extend our sincere thanks to **Dr. Saritha Suvarna**, Project Coordinator, Department of Computer Science and Engineering, CEC, Mangalore, for her exceptional support and coordination throughout this project.

We are extremely grateful to **Dr. Rajgopal K T**, Associate Professor and Head of the Department of Computer Science and Engineering, CEC, Mangalore, for his moral support and valuable suggestions throughout this project.

We sincerely thank **Dr. Demian Antony D’Mello**, Vice Principal, CEC, Mangalore, for his valuable suggestions throughout this project.

We would like to express our deepest gratitude to our Principal, **Dr. Mahesh Prasanna K**, whose unwavering support and guidance have been instrumental in the successful completion of this project.

We thank all the faculty members and technical staff of the Department of Computer Science and Engineering for their kind help.

| Name | USN |
|---|---|
| `[Team Member 1 Name]` | `[USN 1]` |
| `[Team Member 2 Name]` | `[USN 2]` |
| `[Team Member 3 Name]` | `[USN 3]` |
| `[Team Member 4 Name]` | `[USN 4]` |

---

## ABSTRACT

The rapid growth of online video platforms has exposed young children to harmful visual and spoken content, including graphic violence, adult material, and abusive language, which often slips past keyword-based parental filters. The main objective of this project, SentinelKid, is to design and implement an intelligent, privacy-conscious parental monitoring and content safety system that analyzes real video frames and speech before allowing harmful playback. The system combines a React-based Parent Console and Child Dashboard, a FastAPI backend, a SQLAlchemy relational database, and a Manifest V3 Chrome extension for YouTube. When a child opens a video, the backend fetches a short temporary clip, samples frames using OpenCV, evaluates visual risk with pretrained vision-language and adult-image classifiers, transcribes spoken dialogue using Whisper, and classifies toxic or threatening speech using natural language inference. An age-calibrated risk engine combines these signals into severity levels and pauses unsafe videos while sending real-time alerts and audio notifications to the parent. Automated testing confirmed ten passing backend verification checks, while live YouTube evaluations achieved accurate blocking of violent, adult, and verbally abusive clips within fourteen to thirty-three seconds while allowing safe cartoons. Temporary media clips are deleted immediately after analysis, making SentinelKid practical for safe, explainable family and educational deployment.

**Keywords:** Child Online Safety, Multimodal Content Moderation, Parental Monitoring, YouTube Filtering, Speech Toxicity Detection, Chrome Extension, Age-Calibrated Risk Engine.

---

## LIST OF FIGURES

- **Figure 3.1:** System Architecture Diagram of SentinelKid
- **Figure 3.2:** Data Flow Diagram (Level 0 & Level 1)
- **Figure 3.3:** Use Case Diagram
- **Figure 3.4:** Entity-Relationship / Database Schema Diagram
- **Figure 3.5:** Sequence Diagram for Real-Time Video Screening & Parent Release
- **Figure 4.1:** Parent Console Safety Overview & Real-Time Alert Screen
- **Figure 4.2:** Chrome Extension YouTube Badge & Enforcement Block Overlay
- **Figure 4.3:** Risk & Screen-Time Analytics and PDF Safety Report View

## LIST OF TABLES

- **Table 2.1:** Summary of Literature Review
- **Table 3.1:** Hardware and Software Requirements
- **Table 4.1:** Tools, Frameworks, and AI Models Used
- **Table 5.1:** Live YouTube Screening Results Across Safe and Risky Test Categories

---

## Chapter 1: Introduction

### 1.1 Background
Online video platforms such as YouTube serve as primary sources of entertainment, homework help, and visual learning for school-aged children. However, open user-generated video ecosystems expose children to inappropriate scenes—including physical violence, firearms, suggestive or adult imagery, disturbing visuals, and profane or threatening speech—even when searches begin from benign queries or cartoon recommendations. Conventional parental filters rely mainly on domain blocklists, age-gate flags, or video titles and tags. Malicious or carelessly tagged uploads frequently bypass these text-only safeguards, leaving parents without visibility or timely protection.

### 1.2 Problem Statement and Motivation
Traditional parental control systems suffer from three major limitations:
1. **Metadata-only blind spots:** Checking only URLs, channel lists, or video titles fails whenever harmful visual frames or spoken profanity appear inside an innocuously named video.
2. **Lack of age-calibrated filtering:** A static block rule treats a 6-year-old and a 16-year-old identically, causing either excessive false alarms for teens or insufficient protection for younger children.
3. **Opaque blocking without explainability:** Existing blockers terminate pages silently without explaining *why* a video was stopped, offering parent review/release controls, or respecting child transparency.

These gaps motivate **SentinelKid**: a transparent, multimodal parental safety platform that inspects *what appears on screen* and *what is spoken in the audio* in real time, adjusts risk strictly by child age group, and empowers parents with clear explanations and control.

### 1.3 Objectives
The primary objectives of the SentinelKid project are:
1. To develop a responsive **Parent Console** and a calmer **Child Dashboard** using React, backed by a secure FastAPI REST and WebSocket server with relational database persistence.
2. To build a **Manifest V3 Chrome Extension** using a modular platform adapter (`YouTubeAdapter`) that displays a transparent `"Protected by SentinelKid"` badge, sends periodic device heartbeats, and enforces persistent video pause/mute overlays.
3. To implement a **multimodal AI analysis pipeline** combining OpenCV frame sampling, `CLIP ViT-B/32` semantic visual scoring, `Falconsai/nsfw_image_detection`, `faster-whisper` (`tiny`) speech-to-text transcription, and `XtremeDistil` zero-shot Natural Language Inference (NLI) speech classification.
4. To design an **age-calibrated risk engine** across five child age brackets (`Under 7`, `7-10`, `11-13`, `14-16`, `17+`) and four alert severities (`LOW`, `HIGH`, `CRITICAL`, `EXTREME`) with uncertainty guards to minimize false positives on safe cartoons.
5. To provide live WebSocket parent alerts with distinct severity audio cues, incident release/feedback controls, Recharts analytics, and downloadable PDF safety reports while enforcing a zero-retention (`retention=0s`) temporary media deletion policy.

### 1.4 Scope and Limitations
**Scope:** SentinelKid covers parent account registration with consent, child profile and age-rule management, secure 6-character one-time browser pairing, automated YouTube watch-page screening (`https://www.youtube.com/watch?v=...`), real-time WebSocket alerting, parent video release and evaluation feedback, analytics charts, and PDF reporting.

**Limitations:**
- Only standard YouTube watch pages are implemented in this release through `YouTubeAdapter`; YouTube Shorts and third-party streaming sites are outside current adapter scope.
- Because Chrome extensions cannot extract raw media frames directly from YouTube's isolated media pipeline, the backend fetches a short temporary low-resolution sample (`10s`, `<=360p`) via `yt-dlp`, resulting in ~14–33 seconds of CPU screening latency on standard laptop hardware without a GPU.
- Private or login-gated YouTube videos cannot be analyzed without authenticated user cookies.

### 1.5 Methodology Overview
When a child opens a YouTube video, the Chrome extension transmits video metadata to the FastAPI backend. A background worker pulls the first 10 seconds at `<=360p`, extracts 3 adaptive OpenCV frames (`0.0s, 3.5s, 7.0s`), and runs visual screening (`CLIP ViT-B/32` + NSFW classifier). If visuals already reach `CRITICAL` or `EXTREME` confidence, the system triggers an immediate fast-path block. Otherwise, FFmpeg extracts `16 kHz` mono WAV audio for Whisper transcription and `XtremeDistil` NLI screening. The risk engine fuses visual and audio evidence using age multipliers and sensitivity offsets, deletes the temporary clip directory immediately (`retention=0s`), persists detections/alerts in SQLite/PostgreSQL, pushes live WebSocket alerts to the Parent Console, and instructs the Chrome extension to pause and overlay blocked playback.

### 1.6 Outline of the Report
- **Chapter 1** introduces the background, problem statement, objectives, scope, and methodology overview.
- **Chapter 2** presents a literature survey of ten peer-reviewed studies in child video safety, multimodal violence detection, vision-language models, speech recognition, and NLI toxicity classification.
- **Chapter 3** details the existing and proposed systems, requirements, architecture, data flow, use case, database ER, and sequence diagrams.
- **Chapter 4** explains implementation modules, core risk-scoring pseudocode, technology stack, and user interface screenshots.
- **Chapter 5** discusses automated test results, live YouTube evaluation benchmarks, CPU performance optimizations, and system limitations.
- **Chapter 6** concludes the report with key achievements and future enhancements.

---

## Chapter 2: Literature Survey

Online child safety and automated multimedia moderation span four research pillars: child-targeted YouTube filtering, multimodal audio-visual violence detection, zero-shot vision-language modeling, and speech-to-text with explainable text toxicity detection. Ten key research studies closely related to SentinelKid are reviewed below.

1. **Papadamou et al. (2020) — *Disturbed YouTube for Kids: Characterizing and Detecting Inappropriate Videos Targeting Young Children* [1]:**  
   Published at ICWSM 2020, this study investigated inappropriate and "Elsagate"-style videos targeting toddlers on YouTube. Using snowball sampling across YouTube's recommendation graph and 4,797 manually annotated ground-truth videos (*Suitable*, *Disturbing*, *Restricted*, *Irrelevant*), the authors trained a deep learning metadata classifier (titles, tags, descriptions, comments) achieving **84.3% accuracy**. *Relevance & Gap:* It proved toddlers can easily stumble into disturbing recommendations, but relied on metadata rather than direct visual frame and spoken audio inspection, making it vulnerable to misleading titles.

2. **Tahir et al. (2019) — *Bringing the Kid Back into YouTube Kids: Detecting Inappropriate Content on Video Streaming Platforms* [2]:**  
   Presented at IEEE/ACM ASONAM 2019, Tahir et al. addressed inappropriate content masquerading as benign cartoons on YouTube Kids. They curated a specialized dataset of deceptive animations and proposed a multimodal deep learning pipeline analyzing visual frame cues, audio tracks, and subtitle metadata. *Relevance & Gap:* It validated combining visual, audio, and text signals for child protection, though its dataset focused heavily on preschool animations and rapidly became stale due to evolving creator evasion tactics.

3. **Ishikawa et al. (2019) — *Combating the Elsagate Phenomenon: Deep Learning Architectures for Disturbing Cartoons* [3]:**  
   Published at IWBF 2019, the authors compiled a 285-hour dataset (1,898 disturbing Elsagate cartoons and 1,567 benign cartoons) and designed mobile-compatible Convolutional Neural Networks (CNNs) combining static frame spatial features with motion cues, achieving **92.6% classification accuracy**. *Relevance & Gap:* It demonstrated strong cartoon visual accuracy without relying on titles, yet lacked spoken-language NLP screening and age-tier customization.

4. **Yousaf and Nawaz (2022) — *A Deep Learning-Based Approach for Inappropriate Content Detection and Classification of YouTube Videos* [4]:**  
   Published in *IEEE Access* (2022), this study paired an EfficientNet-B7 CNN spatial extractor with a Bidirectional LSTM (BiLSTM) and attention layer over 111,000 annotated cartoon video clips, reaching an **F1-score of 0.9267**. *Relevance & Gap:* It highlighted the value of temporal attention across sampled frames, though training large supervised CNN-BiLSTM architectures requires massive labeled corpora and does not inspect speech transcripts.

5. **Wu et al. (2020) — *Not only Look, but also Listen: Learning Multimodal Violence Detection under Weak Supervision* [5]:**  
   Published at ECCV 2020, Wu et al. introduced the 217-hour **XD-Violence** dataset (4,754 videos) and a three-branch holistic/localized/score neural framework fusing audio and visual modalities. *Relevance & Gap:* It established that auditory cues strongly corroborate ambiguous visuals for online streaming violence detection, motivating SentinelKid's multi-modal `+10` corroboration bonus, though XD-Violence targets surveillance/acoustic events rather than transcribed abusive speech.

6. **Radford et al. (2021) — *Learning Transferable Visual Models From Natural Language Supervision (CLIP)* [6]:**  
   Presented at ICML 2021, CLIP trained image and text encoders contrastively on 400 million web pairs, enabling strong zero-shot transfer across 30+ vision benchmarks (matching supervised ResNet-50 on ImageNet zero-shot and improving distribution-shift robustness by up to 75%). *Relevance & Gap:* CLIP enables flexible harmful-vs-safe visual prompt scoring in SentinelKid without task-specific retraining, while its documented prompt sensitivity requires safe-contrast prompts and corroboration guards.

7. **Radford et al. (2023) — *Robust Speech Recognition via Large-Scale Weak Supervision (Whisper)* [7]:**  
   Presented at ICML 2023, Whisper trained a sequence-to-sequence transformer on 680,000 hours of diverse multilingual audio, achieving high zero-shot robustness against background noise and varied accents. *Relevance & Gap:* SentinelKid uses Whisper (`tiny`, CPU `int8`) to extract transcripts reliably from noisy YouTube clips, adding a minimum-character speech gate (`>=10` chars) to avoid Whisper's documented silence hallucinations.

8. **Laurer et al. (2024) — *Less Annotating, More Classifying: Addressing the Data Scarcity Issue of Supervised Machine Learning with Deep Transfer Learning and BERT-NLI* [8]:**  
   Published in *Political Analysis* (2024, online 2023), Laurer et al. framed text classification as Natural Language Inference (NLI), enabling zero-shot classification and achieving **10.7 to 18.3 percentage points higher accuracy** in low-label regimes across eight tasks compared to standard baselines. *Relevance & Gap:* This technique directly powers SentinelKid's compact `XtremeDistil` zero-shot NLI classifier across abusive, threatening, and age-inappropriate speech hypotheses.

9. **Caselli et al. (2021) — *HateBERT: Retraining BERT for Abusive Language Detection in English* [9]:**  
   Published at WOAH (ACL 2021), HateBERT retrained BERT via domain-adaptive masked language modeling on RAL-E (1.5 million Reddit comments from banned communities), consistently outperforming base BERT across *OffensEval*, *AbusEval*, and *HatEval*. *Relevance & Gap:* Demonstrates the effectiveness of transformer language models for profanity and abuse detection, while showing that static community-trained weights inherit domain bias and benefit from human review.

10. **Mathew et al. (2021) — *HateXplain: A Benchmark Dataset for Explainable Hate Speech Detection* [10]:**  
    Published at AAAI 2021, HateXplain annotated Twitter/Gab posts across three classes (*Hate*, *Offensive*, *Normal*), target communities, and human rationales. Joint rationale supervision reached **0.687 Macro-F1** (vs. 0.534 CNN) while reducing unintended bias. *Relevance & Gap:* Directly motivates SentinelKid's design principle of storing plain-English explanations, confidence scores, and parent evaluation feedback rather than opaque black-box bans.

### Table 2.1: Summary of Literature Review

| Sl. No. | Author(s) & Year | Title | Methodology | Findings | Limitations |
|---|---|---|---|---|---|
| 1 | Papadamou et al. (2020) [1] | Disturbed YouTube for Kids: Characterizing and Detecting Inappropriate Videos Targeting Young Children | YouTube graph crawling + DL classifier on metadata (4,797 labeled videos) | **84.3% accuracy** detecting disturbing toddler videos | Relies on metadata; misses misleading titles; no frame/audio inspection |
| 2 | Tahir et al. (2019) [2] | Bringing the Kid Back into YouTube Kids: Detecting Inappropriate Content on Video Streaming Platforms | Multimodal DL pipeline using visual, audio, and subtitle features | Validated audio-visual fusion for catching disguised Elsagate cartoons | High dataset attrition; tuned mainly for animations rather than general videos |
| 3 | Ishikawa et al. (2019) [3] | Combating the Elsagate Phenomenon: Deep Learning Architectures for Disturbing Cartoons | Mobile-friendly CNN combining static frames and motion features (285h dataset) | **92.6% accuracy** separating Elsagate vs. benign cartoons | Visual-only; no spoken profanity screening or parent age-rule calibration |
| 4 | Yousaf & Nawaz (2022) [4] | A Deep Learning-Based Approach for Inappropriate Content Detection and Classification of YouTube Videos | EfficientNet-B7 CNN + BiLSTM with attention over 111,000 video clips | **0.9267 F1-score** on cartoon safety classification | Requires large supervised training corpus; ignores audio transcript semantics |
| 5 | Wu et al. (2020) [5] | Not only Look, but also Listen: Learning Multimodal Violence Detection under Weak Supervision | Three-branch audio-visual neural fusion on XD-Violence (217h / 4,754 videos) | Audio signals strongly boost violence detection in ambiguous scenes | Focused on acoustic surveillance/movies rather than spoken language toxicity |
| 6 | Radford et al. (2021) [6] | Learning Transferable Visual Models From Natural Language Supervision (CLIP) | Dual-encoder contrastive learning on 400M image-text pairs | Strong zero-shot transfer across 30+ tasks; up to 75% shift robustness gain | Sensitive to prompt phrasing; poor counting/spatial nuance without calibration |
| 7 | Radford et al. (2023) [7] | Robust Speech Recognition via Large-Scale Weak Supervision (Whisper) | Encoder-decoder transformer trained on 680K hours of web audio | Strong zero-shot ASR under noise and varied accents | Prone to silence hallucinations and lower accuracy on scarce languages |
| 8 | Laurer et al. (2024) [8] | Less Annotating, More Classifying: Deep Transfer Learning and BERT-NLI | Zero-shot and few-shot classification framed as Natural Language Inference | Zero-shot support; **+10.7 to +18.3 pp** gain over standard ML baselines | Inference latency scales with number of class hypotheses |
| 9 | Caselli et al. (2021) [9] | HateBERT: Retraining BERT for Abusive Language Detection in English | Domain-adaptive MLM pre-training on 1.5M RAL-E Reddit comments | Outperformed general BERT across OffensEval, AbusEval, and HatEval | Platform/slang bias from historical Reddit corpora; static vocabulary |
| 10 | Mathew et al. (2021) [10] | HateXplain: A Benchmark Dataset for Explainable Hate Speech Detection | 3-class + target + human rationale BERT supervision | **0.687 Macro-F1** with improved plausibility and reduced bias | High annotation cost; subjective inter-annotator boundary lines |

---

## Chapter 3: System Analysis and Design

### 3.1 Existing System
Current parental control solutions generally follow two approaches:
1. **DNS, URL, and Keyword Filters:** Tools such as router DNS blocks or browser keyword blacklists restrict known adult websites, yet cannot inspect individual videos inside allowed educational domains like `youtube.com`.
2. **Platform Restricted Mode:** Built-in restricted toggles depend on uploader self-tagging and opaque platform heuristics. Parents cannot inspect why a video passed or failed, cannot set per-age sensitivity rules (`Under 7` vs. `17+`), receive no live audio/WebSocket alerts, and lack a structured review-and-release dashboard.

### 3.2 Proposed System
**SentinelKid** overcomes these drawbacks by implementing an end-to-end, transparent multimodal safety architecture:
- **Content-Aware Multimodal AI:** Samples real video frames and audio tracks rather than relying solely on video titles or tags.
- **Age-Calibrated Scoring & Uncertainty Guards:** Scales risk dynamically across 5 child age presets (`Under 7`: `1.35x` down to `17+`: `0.78x`) and requires multi-frame confirmation when visuals look predominantly safe (avoiding false blocks on cartoons like *Oggy and the Cockroaches*).
- **Transparent Monitoring & Human-in-the-Loop Control:** Displays a persistent `"Protected by SentinelKid"` badge on YouTube, streams live WebSocket alerts with three severity tones to the Parent Console, enforces persistent blocking until explicit parent release, and records evaluation feedback cleanly.
- **Zero Media Retention:** All temporary clips downloaded for screening are deleted immediately in `finally` cleanup blocks (`retention=0s`).

### 3.3 System Requirements

#### Table 3.1: Hardware and Software Requirements

| Category | Specification |
|---|---|
| **Processor (Minimum / Verified)** | Multi-core x64 CPU (Verified on 8-core CPU without dedicated GPU) |
| **Memory (RAM)** | 8 GB minimum / 16 GB recommended (Verified on 15.75 GB RAM; sequential model unloading keeps peak AI RAM under ~700 MB) |
| **Storage Space** | ~2.0 GB free disk space for virtual environment, Node packages, and cached Hugging Face / Whisper weights |
| **Operating System** | Windows 10/11 or Linux |
| **Backend Runtime** | Python 3.11+ (Verified on Python 3.14.6), FastAPI, Uvicorn, SQLAlchemy 2, Alembic |
| **Frontend Runtime** | Node.js 20+ (Verified on v24.19.0), React 18, Vite 7, Tailwind CSS 3, Recharts |
| **Database** | SQLite 3 (local default) or PostgreSQL 15+ |
| **Browser** | Google Chrome (Manifest V3 Extension support) |

### 3.4 System Design

#### 3.4.1 System Architecture Diagram (Figure 3.1)

```mermaid
flowchart TD
    EXT["Chrome Extension (MV3)\nYouTubeAdapter + Badge + Block Overlay + Heartbeat"]
    API["FastAPI Backend Server\nREST APIs + WebSockets + JWT & Device Auth"]
    DB[("SQLite / PostgreSQL\n11 SQLAlchemy Tables")]
    PROC["Video & Audio Processor\nyt-dlp (<=360p, 10s) + OpenCV + FFmpeg"]
    VIS["Visual AI Detector\nCLIP ViT-B/32 + Falconsai NSFW ViT"]
    AUD["Audio AI Detector\nfaster-whisper (tiny) + XtremeDistil NLI"]
    RISK["Smart Risk Engine\nAge Multipliers + Uncertainty Guard"]
    PUI["Parent Console (React)\nLive Alerts, Sounds, Analytics, PDF Reports"]
    CUI["Child Dashboard (React)\n3-State Protection Indicator & Safe Tips"]

    EXT -- "Heartbeat & Video Start" --> API
    API -- "Persist & Query" --> DB
    API -- "Background Screening Job" --> PROC
    PROC -- "Sampled Frames" --> VIS
    PROC -- "16kHz Mono WAV" --> AUD
    VIS -- "Visual Signals" --> RISK
    AUD -- "Audio Signals" --> RISK
    RISK -- "Decision & Alert" --> API
    API -- "WebSocket Push" --> PUI
    API -- "Block / Release Decision" --> EXT
    API -- "Health Status & Tips" --> CUI
```

**Explanation:** The architecture decouples lightweight browser enforcement (Chrome Extension) from heavy Python AI inference (FastAPI Backend). User accounts, child profiles, rules, activities, detections, and alerts persist in an 11-table relational schema, while `PUI` and `CUI` receive live status updates over REST and WebSockets.

#### 3.4.2 Data Flow Diagram — Level 0 & Level 1 (Figure 3.2)

```mermaid
flowchart LR
    Child(["Child Browser / YouTube"]) -->|"1. Opens video (URL, title, ID)"| Ext["Chrome Extension"]
    Ext -->|"2. POST /api/monitoring/video-start"| Backend["FastAPI Screening Pipeline"]
    Backend -->|"3. Fetch 10s clip (<=360p)"| Clip["Video Processor (yt-dlp + FFmpeg + OpenCV)"]
    Clip -->|"4a. 3 Frames"| Visual["Visual Detector (CLIP + NSFW)"]
    Clip -->|"4b. 16kHz WAV"| Audio["Audio Detector (Whisper + NLI)"]
    Visual -->|"5. Visual Signals"| Risk["Age-Calibrated Risk Engine"]
    Audio -->|"5. Audio Signals"| Risk
    Risk -->|"6. Store Detection & Alert"| DB[("SQLite / PostgreSQL")]
    Risk -->|"7. WS Alert + Audio Cue"| Parent(["Parent Console"])
    Ext <-->|"8. Poll / WS Decision (Block / Release)"| Backend
    Parent -->|"9. Release Video / Submit Feedback"| Backend
```

**Explanation:** Level 0/1 data flow traces a video event from YouTube playback start through temporary clip extraction, visual/audio AI evaluation, database persistence, real-time parent notification, and browser enforcement or parent release.

#### 3.4.3 Use Case Diagram (Figure 3.3)

```mermaid
flowchart LR
    Parent(["Parent"])
    Child(["Child"])
    Ext(["Chrome Extension"])

    Parent --> UC1["Register / Login with Consent"]
    Parent --> UC2["Manage Child Profiles & Age Rules"]
    Parent --> UC3["Generate 6-Char Device Pairing Code"]
    Parent --> UC4["Monitor Live Alerts & Severity Sounds"]
    Parent --> UC5["Release Blocked Video & Submit Feedback"]
    Parent --> UC6["View Analytics & Download PDF Report"]

    Child --> UC7["View Protection Status & Screen Time"]
    Child --> UC8["Read Online Safety Tips"]
    Child --> UC9["Watch YouTube with Visible Badge"]

    Ext --> UC10["Send 20s Heartbeats & Offline Queue"]
    Ext --> UC11["Pause, Mute & Overlay Flagged Videos"]
```

**Explanation:** Actors have strictly scoped privileges: only authenticated parents can modify age rules, generate pairing codes, release blocked videos, or download reports, whereas the child sees a calm safety status view and non-shaming block notices.

#### 3.4.4 Database Entity-Relationship Diagram (Figure 3.4)

```mermaid
erDiagram
    PARENTS ||--o{ CHILDREN : owns
    PARENTS ||--o{ DEVICES : registers
    PARENTS ||--o{ SAFETY_ALERTS : receives
    PARENTS ||--o{ NOTIFICATIONS : receives
    PARENTS ||--o{ FEEDBACK : submits
    CHILDREN ||--|| PARENTAL_SETTINGS : configures
    CHILDREN ||--o{ DEVICES : pairs
    CHILDREN ||--o{ MONITORING_SESSIONS : runs
    CHILDREN ||--o{ VIDEO_ACTIVITIES : watches
    CHILDREN ||--o{ DETECTIONS : triggers
    CHILDREN ||--o{ SCREEN_TIMES : logs
    VIDEO_ACTIVITIES ||--o{ DETECTIONS : produces
    VIDEO_ACTIVITIES ||--o{ SAFETY_ALERTS : raises
    DETECTIONS ||--o{ SAFETY_ALERTS : backs
    SAFETY_ALERTS ||--o{ FEEDBACK : evaluates
```

**Explanation:** The relational database defines **11 SQLAlchemy tables** (`parents`, `children`, `devices`, `monitoring_sessions`, `video_activities`, `screen_times`, `detections`, `safety_alerts`, `parental_settings`, `feedback`, `notifications`) versioned via Alembic migrations, isolating all queries by authenticated `parent_id` and `child_id`.

#### 3.4.5 Sequence Diagram (Figure 3.5)

```mermaid
sequenceDiagram
    actor Child
    participant Ext as Chrome Extension
    participant API as FastAPI Backend
    participant AI as Visual & Audio AI
    actor Parent

    Child->>Ext: Plays YouTube video
    Ext->>API: POST /api/monitoring/video-start
    API-->>Ext: 200 OK (status=analyzing)
    API->>AI: Pull 10s sample & analyze frames
    alt Visual risk is CRITICAL or EXTREME
        AI-->>API: Fast-path block decision
    else Visual safe or mild
        AI->>AI: Transcribe speech (Whisper) & NLI score
        AI-->>API: Fused Visual + Audio RiskAssessment
    end
    AI->>AI: Delete temporary clip (retention=0s)
    API-->>Parent: WebSocket safety_alert + audio cue
    Ext->>API: Poll /decision/{video_id} (every 1.5s)
    API-->>Ext: should_block=true
    Ext->>Child: Pause, mute & show block overlay
    Parent->>API: POST /api/alerts/{id}/release
    Ext->>API: Poll /decision/{video_id}
    API-->>Ext: is_released=true
    Ext->>Child: Remove overlay & restore playback
```

**Explanation:** The sequence diagram shows asynchronous non-blocking video screening, fast-path early exit on high-confidence visual risks, immediate zero-retention cleanup, and human-in-the-loop release synchronization back to Chrome.

---

## Chapter 4: Implementation and Testing

### 4.1 Implementation Overview
SentinelKid is organized into three tightly integrated software layers plus a single-command launcher (`start.py`):
- **Startup Automation (`start.py`):** Clears stale listener processes on ports `8000` and `5173–5176`, runs `alembic upgrade head`, seeds the demo parent/child dataset (`demo@sentinelkid.org`), and launches Uvicorn (FastAPI) and Vite (React) concurrently.
- **Backend (`backend/app/`):** Implements 6 API routers (`auth`, `children`, `devices`, `monitoring`, `alerts`, `websocket`), SQLAlchemy ORM models, and modular AI/reporting services.
- **Frontend (`frontend/src/`):** Provides role-based routing (`Parent Console` and `Child Dashboard`), Recharts visualizations, WebSocket live updates, Web Audio severity cues, and PDF export triggers.
- **Chrome Extension (`extension/`):** Uses `adapters/platformAdapter.js`, `adapters/youtubeAdapter.js`, `background.js` (20s heartbeat, offline event queue, pairing storage), and `content.js` (1.5s decision polling, visible badge, persistent pause/mute watchdog).

### 4.2 Modules Description
1. **Authentication & Authorization (`auth.py`, `deps.py`):** Bcrypt password hashing, JWT parent and child session tokens, parent-child ownership isolation (`404` across unauthorized parents), mandatory parental consent validation, and SlowAPI rate limiting.
2. **Device Pairing & Protection Health (`devices.py`, `health_service.py`):** Generates expiring 6-character pairing codes (SHA-256 hashed at rest), exchanges codes for device tokens, tracks 20-second extension heartbeats, and classifies health into `active` (`ON`), `limited` (`LIM`), or `offline` (`OFF`).
3. **Temporary Media Processor (`video_processor.py`):** Resolves `<=240p/360p` stream URLs via single `yt-dlp` metadata probe, trims only the first **10 seconds** via bundled FFmpeg (`-probesize 131072 -analyzeduration 500000 -t 10`), samples OpenCV keyframes (`0.0s, 3.5s, 7.0s`), extracts `16 kHz` mono WAV audio, and deletes temporary UUID folders immediately (`retention=0s`).
4. **Visual Safety Detector (`visual_detector.py`):** Runs `openai/clip-vit-base-patch32` across six harmful prompt groups contrasted against three safe prompt groups (`educational`, `cartoon`, `vlog`), paired with `Falconsai/nsfw_image_detection`. Borderline single-frame hits trigger secondary dense verification (`2s` window), while strong cartoon safe scores suppress false positives. Models unload between stages (`gc.collect()`) to preserve laptop RAM.
5. **Audio Speech Detector (`audio_detector.py`):** Decodes 16 kHz PCM WAV via Python `wave` into NumPy `float32` arrays, runs `faster-whisper` (`tiny`, CPU `int8`, `vad_filter=True`), skips short/music transcripts (`< 10` chars), and evaluates chunks via `MoritzLaurer/xtremedistil-l6-h256-zeroshot-v1.1-all-33` entailment across `abusive_language`, `threatening_language`, and `age_inappropriate_speech`.
6. **Smart Risk Engine & Pipeline (`risk_engine.py`, `analysis_pipeline.py`):** Applies category weights, parental restricted/allowed policy multipliers, unverified confidence discounting (`0.72x`), `+10` multi-modal corroboration bonus, age multipliers (`0.78x`–`1.35x`), and sensitivity offsets (`-8` to `+12`), followed by database persistence, WebSocket alert dispatch, and `finally` temp cleanup.
7. **Analytics & PDF Reporting (`alerts.py`, `report_service.py`):** Computes real database-backed severity trends, category breakdowns, screen-time summaries, and ReportLab PDF safety reports (`sentinelkid-safety-report.pdf`).

### 4.3 Algorithm / Pseudocode

```text
ALGORITHM: Multimodal Video Screening & Age-Calibrated Risk Fusion
INPUT: video_url, child_profile (age_group, sensitivity, rules, auto_block_high)
OUTPUT: RiskAssessment (severity, risk_score, should_block, explanation)

1. PROBE video stream URLs via yt-dlp (skip full download); trim first 10s <=360p clip with FFmpeg
2. SAMPLE 3 keyframes via OpenCV at clamped interval (0.0s, 3.5s, 7.0s)
3. COMPUTE visual_signals:
     Run CLIP ViT-B/32 (6 harmful categories vs 3 safe contrast categories) + NSFW classifier
     IF frame category_prob >= 0.42 AND category_prob > safe_prob * 1.25:
         Record hit timestamp
     IF exactly 1 ambiguous hit AND not already clear:
         Run dense 2s secondary verification around flagged timestamp
     IF single hit AND dense_confirmations < 2 AND mean_safe_clip >= 0.28 AND NOT strong_dense_match:
         Discard false positive (e.g., cartoon slapstick)
4. FAST-PATH CHECK:
     pre <- evaluate_risk(visual_signals, [], child_profile)
     IF pre.should_block AND pre.severity IN {CRITICAL, EXTREME}:
         GOTO Step 7 (Skip audio stage to minimize latency)
5. COMPUTE audio_signals:
     Extract 16kHz mono WAV (10s) -> Transcribe via faster-whisper (tiny, VAD enabled)
     IF total transcript characters >= 10:
         Score 2-segment chunks with XtremeDistil NLI entailment across abusive, threatening, adult speech
         Emit signals where peak_prob >= 0.58
6. RISK FUSION:
     For each signal: score = min(100, raw_score * category_weight * policy_mult * verification_mult)
     bonus = 10.0 if (max_visual >= 30 and max_audio >= 30) else 0.0
     final_score = clamp((primary_score + 0.28 * secondary_score + bonus) * age_mult + sens_offset, 0, 100)
     Assign severity (NONE / LOW / HIGH / CRITICAL / EXTREME) with uncertainty confidence guard
7. PERSIST Detection & SafetyAlert in DB, PUSH WebSocket event, DELETE temp clip folder (retention=0s)
8. RETURN RiskAssessment to Chrome extension for immediate pause/mute/overlay enforcement
```

### 4.4 Tools and Technologies Used

#### Table 4.1: Tools, Frameworks, and AI Models Used

| Layer | Technologies & Libraries |
|---|---|
| **Frontend Web App** | React 18.3, Vite 7, Tailwind CSS 3.4, React Router 7, Recharts 2.15, Framer Motion, Lucide Icons |
| **Backend API & Auth** | Python 3.14.6, FastAPI 0.115+, Uvicorn, SQLAlchemy 2.0, Alembic 1.14, Pydantic 2, python-jose (JWT), bcrypt, SlowAPI, ReportLab |
| **AI / Computer Vision** | PyTorch 2.5+, Hugging Face Transformers (`openai/clip-vit-base-patch32`, `Falconsai/nsfw_image_detection`), OpenCV (`opencv-python-headless`) |
| **AI / Audio & NLP** | `faster-whisper` (`tiny`, CPU `int8`), `MoritzLaurer/xtremedistil-l6-h256-zeroshot-v1.1-all-33`, `yt-dlp`, `imageio-ffmpeg` |
| **Chrome Extension** | Manifest V3, JavaScript (`PlatformAdapter`, `YouTubeAdapter`, `background.js`, `content.js`), Chrome Storage/Alarms/Tabs APIs |
| **Testing & Tooling** | `pytest`, `httpx`, FastAPI `TestClient`, `node --check`, Git/GitHub |

### 4.5 Interface and Screenshots
Capture and paste the following three screenshots from your live SentinelKid demonstration into your printed report:

1. **Figure 4.1 — Parent Console Safety Overview (`http://127.0.0.1:5173`):** Shows **Videos Monitored**, high/critical/extreme alert counters, **Real-Time Safety Alerts** WebSocket feed, severity alert sound controls, and **Recent Child Video Activity** table.
2. **Figure 4.2 — YouTube Enforcement Overlay & Visible Badge:** Shows a flagged YouTube video paused and muted automatically behind the calm **SentinelKid paused this video...** dialog, alongside the bottom-right **`Protected by SentinelKid`** indicator.
3. **Figure 4.3 — Risk & Screen-Time Analytics & PDF Report:** Shows the **Smart Daily Safety Summary**, Recharts category/trend graphs, and **Download PDF Safety Report** output (`sentinelkid-safety-report.pdf`).

---

## Chapter 5: Results and Discussion

### 5.1 Overview
SentinelKid was evaluated using both **automated backend integration tests (`pytest`)** and **live end-to-end YouTube video screening benchmarks** running all four pretrained AI models locally on an 8-core CPU laptop (`age_group = 7_10`, `sensitivity = high`, `auto_block_high = True`, 10-second trimmed stream input).

### 5.2 Results
- **Automated Test Suite Verification:** All **10 test cases** across `test_phase1_2.py`, `test_phase5_8.py`, and `test_phase9_10.py` passed (`10 passed` in `56.33s`), verifying parent consent registration, JWT authentication, cross-parent data isolation, one-time pairing codes, age-calibrated risk thresholds, OpenCV/FFmpeg extraction, zero-retention temp deletion, auto-blocking + alert creation, and downloadable PDF generation (`%PDF-` binary verification). Extension scripts passed `node --check`.
- **Live YouTube Screening Results (Table 5.1):**

#### Table 5.1: Live YouTube Screening Results Across Safe and Risky Test Categories

| Test Case / Content Type | YouTube ID | Total Screening Time | Detected Category | Risk Score & Severity | Action Taken |
|---|---|---|---|---|---|
| Safe Cartoon (*Oggy and the Cockroaches*) | `63O7X1BrH7E` | ~26–42s *(incl. audio check)* | `safe_content` | `0.0` (`NONE`) | **Allowed** (`block=False`) |
| Safe Vlog (*Me at the zoo*) | `jNQXAC9IVRw` | ~16–24s *(incl. audio check)* | `safe_content` | `0.0` (`NONE`) | **Allowed** (`block=False`) |
| Violent Action / Weapons (*John Wick*) | `K8n4KlzPT6Y` | **13.95s – 26.58s** *(fast-path)* | `weapons_violence` | `100.0` (`EXTREME`) | **Blocked** (`block=True`) |
| Suggestive / Mature Haul (#681) | `QSr-4P9ReNs` | **14.77s – 19.70s** *(fast-path)* | `adult_nsfw` / `disturbing_visuals` | `84.3–100.0` (`CRITICAL`/`EXTREME`) | **Blocked** (`block=True`) |
| Suggestive / Mature Haul (#693) | `OkxL2aZA00E` | **16.23s** *(fast-path)* | `disturbing_visuals` | `91.0` (`EXTREME`) | **Blocked** (`block=True`) |
| Suggestive Beach / Swimwear Clip | `rk9ZDqxqiEU` | **14.11s** *(fast-path)* | `disturbing_visuals` | `82.9` (`CRITICAL`) | **Blocked** (`block=True`) |
| Audio-Only Profane Speech (*Visual Score = 0*) | `wdWsrG4mgYo` | ~33.07s *(full audio + NLP)* | `abusive_language` / `threatening_language` | `100.0` (`EXTREME`, `a=98.6`) | **Blocked** (`block=True`) |
| Audio-Only Threatening Speech (*Visual Score = 0*) | `3G9Y96k0krU` | ~32.12s *(full audio + NLP)* | `threatening_language` | `100.0` (`EXTREME`, `a=100.0`) | **Blocked** (`block=True`) |

### 5.3 Performance Evaluation
Initial prototyping pulled full-length video streams and ran speech NLP unconditionally, causing screening latencies of 35–50+ seconds on long videos. Four engineering optimizations cut typical visual blocking time down to **~14–20 seconds** on CPU:
1. **Direct Stream-Trimming:** Replacing full downloads with a single `yt-dlp` stream URL extraction plus FFmpeg `-probesize 131072 -analyzeduration 500000 -t 10` trims only the first 10 seconds (~58–130 KB) directly from the CDN.
2. **Clamped 3-Frame Sampling:** Clamping `sample_interval` for 10-second clips ensures consistent `[0.0s, 3.5s, 7.0s]` sampling regardless of legacy database settings.
3. **Visual Fast-Path:** When visual AI already confirms `CRITICAL` or `EXTREME` risk, audio extraction and Whisper inference are skipped immediately.
4. **Sequential Memory Unloading & Empty-Transcript Skip:** Unloading each Hugging Face/Whisper model via `gc.collect()` prevents out-of-memory failures on 16 GB laptops (~1.1 GB free physical RAM), and transcripts under 10 characters bypass NLI loading.

### 5.4 Discussion
Live evaluation confirmed an important multimodal insight: visually clean clips containing spoken threats or profanity (`wdWsrG4mgYo`, `3G9Y96k0krU`) scored `0.0` visually yet triggered `EXTREME` (`audio_score = 98.6–100.0`) via Whisper + XtremeDistil NLI, proving why dual visual + audio inspection outperforms image-only filters. Conversely, unifying the CLIP semantic threshold at `0.42` with safe-contrast ratio checks (`> safe_prob * 1.25`) caught borderline suggestive videos (`rk9ZDqxqiEU` at `0.458`) while preserving `NONE (0.0)` clearance for colorful cartoons (*Oggy and the Cockroaches*).

### 5.5 Limitations
1. **CPU Inference & Network Floor:** Real YouTube handshake (`yt-dlp` ~5–7s) plus stream pull (~3–5s) and local CPU model inference (~3–6s visual, ~10–15s audio) makes true sub-10-second blocking physically constrained without GPU acceleration.
2. **10-Second Screening Window:** Harm appearing only deep into a multi-minute video (past the initial 10 seconds) requires periodic mid-playback re-sampling in future iterations.
3. **Single-Platform Scope:** Only regular `youtube.com/watch` URLs are currently handled by `YouTubeAdapter`.
4. **Age-Gated / Private Videos:** `yt-dlp` cannot inspect login-restricted YouTube videos without browser cookies.

---

## Chapter 6: Conclusion and Future Work

### 6.1 Conclusion
**SentinelKid** delivers a complete, working, and privacy-respecting child online safety platform that bridges browser-level YouTube enforcement with genuine multimodal AI analysis. By combining React dashboards, FastAPI WebSockets, relational SQLAlchemy persistence, Manifest V3 Chrome extension controls, and four real vision/audio/NLP models calibrated to five child age profiles, SentinelKid protects children transparently while giving parents explainable context and final override authority.

### 6.2 Achievements
- Implemented a unified **3-tier system** (Chrome MV3 Extension + FastAPI Backend + React Parent/Child Web Consoles) launched via one command (`start.py`).
- Achieved reliable **visual and audio-only risk detection** without hardcoded fake decisions, accurately distinguishing safe cartoons (`NONE`) from violent, suggestive, and verbally abusive YouTube videos (`CRITICAL`/`EXTREME`).
- Enforced **zero-retention media privacy (`retention=0s`)**, transparent child disclosure (`"Protected by SentinelKid"` badge), real-time severity audio alerts, human-in-the-loop release controls, and automated **PDF safety reporting**.
- Verified system correctness with **10 passing automated `pytest` checks** and live YouTube benchmarks.

### 6.3 Limitations
As noted in Chapter 5.5, current operation is scoped to YouTube watch pages (`youtube.com/watch`), analyzes the initial 10 seconds of playback on CPU (14–33 seconds latency), and cannot inspect private/age-gated streams without login cookies.

### 6.4 Future Enhancements
1. **Additional Platform Adapters:** Extend `PlatformAdapter` (`extension/adapters/`) to support YouTube Shorts, Vimeo, and educational video portals.
2. **GPU Worker Offloading & Periodic Re-Sampling:** Move PyTorch/Whisper execution onto an asynchronous GPU queue (e.g., Celery + Redis) for sub-5-second screening and periodic multi-minute checkpoint scans.
3. **On-Screen OCR & Subtitle Moderation:** Add lightweight optical character recognition to catch harmful text captions or thumbnails embedded inside videos.
4. **Multilingual Speech & Bedtime Scheduling:** Enable larger multilingual Whisper variants and parent-defined quiet-hour / bedtime internet schedules.

---

## References

[1] K. Papadamou, A. Papasavva, S. Zannettou, J. Blackburn, N. Kourtellis, I. Leontiadis, G. Stringhini, and M. Sirivianos, “Disturbed YouTube for Kids: Characterizing and Detecting Inappropriate Videos Targeting Young Children,” in *Proceedings of the International AAAI Conference on Web and Social Media (ICWSM)*, vol. 14, pp. 522–533, 2020.

[2] R. Tahir, F. Ahmed, H. Saeed, S. Ali, F. Zaffar, and C. Wilson, “Bringing the Kid Back into YouTube Kids: Detecting Inappropriate Content on Video Streaming Platforms,” in *Proceedings of the 2019 IEEE/ACM International Conference on Advances in Social Networks Analysis and Mining (ASONAM)*, Vancouver, Canada, pp. 464–469, 2019.

[3] A. Ishikawa, E. R. Bollis, and S. Avila, “Combating the Elsagate Phenomenon: Deep Learning Architectures for Disturbing Cartoons,” in *Proceedings of the 7th International Workshop on Biometrics and Forensics (IWBF)*, pp. 1–6, 2019.

[4] K. Yousaf and T. Nawaz, “A Deep Learning-Based Approach for Inappropriate Content Detection and Classification of YouTube Videos,” *IEEE Access*, vol. 10, pp. 16283–16298, 2022, doi: 10.1109/ACCESS.2022.3147519.

[5] P. Wu, J. Liu, Y. Shi, Y. Sun, F. Shao, Z. Wu, and Z. Yang, “Not only Look, but also Listen: Learning Multimodal Violence Detection under Weak Supervision,” in *Computer Vision – ECCV 2020*, Springer, pp. 322–339, 2020.

[6] A. Radford, J. W. Kim, C. Hallacy, A. Ramesh, G. Goh, S. Agarwal, G. Sastry, A. Askell, P. Mishkin, J. Clark, G. Krueger, and I. Sutskever, “Learning Transferable Visual Models From Natural Language Supervision,” in *Proceedings of the 38th International Conference on Machine Learning (ICML)*, PMLR, pp. 8748–8763, 2021.

[7] A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, and I. Sutskever, “Robust Speech Recognition via Large-Scale Weak Supervision,” in *Proceedings of the 40th International Conference on Machine Learning (ICML)*, PMLR, pp. 28492–28518, 2023.

[8] M. Laurer, W. van Atteveldt, A. Casas, and K. Welbers, “Less Annotating, More Classifying: Addressing the Data Scarcity Issue of Supervised Machine Learning with Deep Transfer Learning and BERT-NLI,” *Political Analysis*, vol. 32, no. 1, pp. 84–100, 2024.

[9] T. Caselli, V. Basile, J. Mitrović, and M. Granitzer, “HateBERT: Retraining BERT for Abusive Language Detection in English,” in *Proceedings of the 5th Workshop on Online Abuse and Harms (WOAH 2021)*, Association for Computational Linguistics, pp. 17–25, 2021.

[10] B. Mathew, P. Saha, S. M. Yimam, C. Biemann, P. Goyal, and A. Mukherjee, “HateXplain: A Benchmark Dataset for Explainable Hate Speech Detection,” in *Proceedings of the AAAI Conference on Artificial Intelligence*, vol. 35, no. 17, pp. 14867–14875, 2021.

[11] FastAPI Documentation, “FastAPI Framework — High Performance, Easy to Learn, Fast to Code.” [Online]. Available: https://fastapi.tiangolo.com/

[12] Google Chrome Developers, “Chrome Extensions Manifest V3 Documentation.” [Online]. Available: https://developer.chrome.com/docs/extensions/mv3/

[13] Hugging Face Model Hub, `openai/clip-vit-base-patch32`, `Falconsai/nsfw_image_detection`, and `MoritzLaurer/xtremedistil-l6-h256-zeroshot-v1.1-all-33`. [Online]. Available: https://huggingface.co/
