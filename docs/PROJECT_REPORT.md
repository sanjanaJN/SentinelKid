# SentinelKid: AI-Powered Child Online Safety & Intelligent Parental Monitoring System
### CSE Engineering Mini-Project Report

---

## 1. Abstract
Online video platforms expose children to visual violence, explicit content, abusive language, and dangerous challenges that keyword filters and metadata rules often miss. **SentinelKid** is an integrated four-part child safety system built with React, FastAPI, SQLAlchemy, multi-modal PyTorch/Transformers AI models, and a Manifest V3 Chrome extension. Instead of judging videos by titles or URLs alone, SentinelKid fetches short low-resolution temporary clips (`<=360p`), performs adaptive OpenCV frame sampling with CLIP ViT-B/32 and an NSFW image classifier, transcribes spoken audio using Whisper `tiny`, classifies abusive and threatening speech via an NLI model, and computes an age-adjusted risk score (`LOW`, `HIGH`, `CRITICAL`, `EXTREME`). When risk thresholds are exceeded, the Chrome extension pauses and mutes YouTube playback behind a calm, non-shaming overlay while pushing real-time WebSocket alerts and severity-specific audio cues to the Parent Console. Temporary media clips are deleted immediately after inference (`retention=0s`), monitoring is transparently disclosed to the child, and parents retain final release and evaluation feedback control.

---

## 2. Introduction
Digital learning and entertainment rely heavily on video platforms such as YouTube. While standard parental controls rely on channel whitelists, age gates, or video titles/descriptions, harmful segments frequently appear inside misleadingly titled uploads, user-edited compilations, or spoken commentary. SentinelKid addresses this gap by combining browser-level playback enforcement with genuine multi-modal visual and audio AI screening, transparent child communication, and real-time parent alerting.

---

## 3. Problem Statement
Existing child safety tools suffer from three main weaknesses:
1. **Metadata-only blind spots:** Checking only video titles, tags, or URLs fails when harmful visuals or spoken profanity appear inside innocuously named videos.
2. **Opaque blocking without context:** Traditional blockers silently terminate pages without explaining *why* content was flagged or offering parents a structured review and release workflow.
3. **Lack of age-calibrated risk fusion:** A single static threshold ignores the difference between a 6-year-old and a 16-year-old, and treating raw single-frame model confidence as certainty produces frequent false positives.

---

## 4. Objectives
- Build a responsive dual-dashboard web application (**Parent Console** and calmer **Child Dashboard**) backed by a relational database.
- Implement real visual AI screening (OpenCV + CLIP ViT-B/32 + NSFW classifier + secondary verification) and audio AI screening (FFmpeg + Whisper `tiny` + NLP abusive/threatening speech detection).
- Design an age-aware smart risk engine supporting five age groups (`Under 7`, `7-10`, `11-13`, `14-16`, `17+`) and four severity levels (`LOW`, `HIGH`, `CRITICAL`, `EXTREME`).
- Develop a Manifest V3 Chrome extension with a modular platform adapter architecture (YouTube implemented) that pairs securely via one-time codes, sends heartbeats, and enforces parent-controlled video blocks.
- Deliver real-time parent alerts over FastAPI WebSockets with browser notifications, three distinct severity sounds, false-positive evaluation feedback, analytics charts, and downloadable PDF safety reports.

---

## 5. Existing System
Traditional parental monitoring solutions fall into two categories:
- **DNS / URL / Keyword Blockers:** Fast and lightweight, yet incapable of inspecting video frames or spoken audio inside allowed domains like `youtube.com`.
- **Platform-Only Restricted Modes:** Rely on creator self-reporting or opaque platform algorithms that parents cannot customize per child age group, inspect for explainability, or override with per-video release controls.

---

## 6. Proposed System
SentinelKid introduces a transparent, multi-modal safety loop:
- **Visible Monitoring:** Displays a persistent `"Protected by SentinelKid"` badge on YouTube and a dedicated Child Dashboard showing live protection health (`Protection Active`, `Monitoring Limited`, `Protection Offline`).
- **Multi-Modal Inspection:** Samples frames adaptively and transcribes speech locally without storing raw media beyond the inference window.
- **Explainable Decisions & Human-in-the-Loop Control:** Every alert records category, confidence, visual/audio scores, plain-language explanation, parent release control, and evaluation feedback (`correct`, `false_positive`, `needs_review`) without automatic unverified retraining.

---

## 7. System Architecture

```mermaid
flowchart TD
    EXT["Chrome Extension (MV3)\nYouTubeAdapter + Overlay + Heartbeat"]
    API["FastAPI Backend\nREST APIs + WebSockets + Auth"]
    DB[("SQLite / PostgreSQL\n11 SQLAlchemy Tables")]
    PROC["Video Processor\nyt-dlp (<=360p) + OpenCV + FFmpeg"]
    VIS["Visual Detector\nCLIP ViT-B/32 + NSFW ViT"]
    AUD["Audio Detector\nWhisper tiny + XtremeDistil NLI"]
    RISK["Risk Engine\nAge Filtering + Thresholds"]
    PUI["Parent Console (React)\nLive Alerts, Analytics, PDF"]
    CUI["Child Dashboard (React)\nProtection Status & Tips"]

    EXT -- "Heartbeat & Video Start" --> API
    API -- "Persist & Query" --> DB
    API -- "Background Clip Job" --> PROC
    PROC -- "Sampled Frames" --> VIS
    PROC -- "16kHz WAV Audio" --> AUD
    VIS -- "Visual Signals" --> RISK
    AUD -- "Audio Signals" --> RISK
    RISK -- "Decision & Alert" --> API
    API -- "WS safety_alert" --> PUI
    API -- "Block / Release" --> EXT
    API -- "Child Health & Tips" --> CUI
```

---

## 8. Module Description
1. **Authentication & Authorization Module (`backend/app/api/auth.py`, `deps.py`):** Bcrypt password hashing, JWT parent and child-scoped tokens, parent-child ownership verification, SlowAPI rate limiting, and mandatory consent acceptance on registration.
2. **Device Pairing & Heartbeat Module (`backend/app/api/devices.py`, `health_service.py`):** One-time 6-character pairing codes hashed in DB, device token issuance, 20-second extension heartbeats, and live 3-state protection evaluation.
3. **Video & Audio AI Modules (`video_processor.py`, `visual_detector.py`, `audio_detector.py`):** Temporary `<=360p` clip fetch, OpenCV adaptive frame sampling, CLIP + NSFW screening with dense secondary verification, FFmpeg audio extraction, Whisper transcription, and NLI speech screening.
4. **Risk Scoring & Pipeline Orchestrator (`risk_engine.py`, `analysis_pipeline.py`):** Multi-modal risk fusion, age-group multipliers, uncertainty guards, database logging, WebSocket dispatch, and automatic temp-clip deletion.
5. **Analytics & PDF Reporting (`alerts.py`, `report_service.py`):** Real-time Recharts data aggregations, Smart Daily Safety Summary, and ReportLab PDF safety report generation.
6. **Frontend Consoles (`frontend/src/`):** Dark navy + maroon Parent Console, softer Child Dashboard, Recharts analytics, incident review, and per-child controls.
7. **Chrome Extension (`extension/`):** Modular `PlatformAdapter` + `YouTubeAdapter`, service worker heartbeat & offline queue, visible disclosure badge, and persistent blocking overlay.

---

## 9. Hardware and Software Requirements
- **Development & Verified Hardware:** 8-core x64 CPU, 15.75 GB RAM (`~1.13 GB` free physical RAM during test run; sequential stage unloading keeps peak model RAM under ~700 MB), ~1.5 GB disk space for Python packages and cached model weights.
- **Software Requirements:** Windows 10/11 or Linux, Python 3.11+ (verified on 3.14.6), Node.js 20+ (verified on v24.19.0), Google Chrome (Manifest V3), SQLite 3 or PostgreSQL 15+.

---

## 10. Technology Stack
- **Frontend:** React 18, Vite 7, Tailwind CSS 3, Framer Motion, Lucide React, Recharts.
- **Backend:** Python 3.14, FastAPI, Uvicorn, SQLAlchemy 2, Alembic, SlowAPI, python-jose, bcrypt, ReportLab.
- **Database:** PostgreSQL (via `DATABASE_URL`) / SQLite local fallback.
- **AI / ML:** PyTorch, Hugging Face Transformers (`openai/clip-vit-base-patch32`, `Falconsai/nsfw_image_detection`, `MoritzLaurer/xtremedistil-l6-h256-zeroshot-v1.1-all-33`), `faster-whisper` (`tiny`), OpenCV (`opencv-python-headless`), `yt-dlp`, `imageio-ffmpeg`.
- **Browser Integration:** Chrome Extension Manifest V3 (plain JavaScript, Chrome Storage, Alarms, Tabs API).

---

## 11. AI/ML Methodology
1. **Frame Extraction:** OpenCV reads keyframes at configurable intervals (`default = 5s`) without decoding every frame. When suspicious probabilities emerge, an adaptive dense window (`2s` interval around the flagged timestamp) extracts extra frames for secondary verification.
2. **Visual Screening:** `CLIP ViT-B/32` scores each frame against six harmful prompt categories alongside three safe contrast prompts (`educational`, `cartoon/nature`, `family vlog`) to compute calibrated relative probabilities. Simultaneously, `Falconsai/nsfw_image_detection` produces dedicated NSFW scores.
3. **Speech & Language Screening:** Bundled FFmpeg converts audio to 16kHz mono PCM WAV; `faster-whisper` (`tiny`, CPU `int8`) transcribes spoken segments; `XtremeDistil` NLI evaluates entailment probabilities for abusive, threatening, and age-inappropriate speech.
4. **Multi-Modal Risk Engine:** Visual and audio `SignalEvidence` objects are weighted by category, parental restricted/allowed lists, multi-modal corroboration (`+10` bonus when both modalities flag risk), age-group multipliers (`0.78x` to `1.35x`), and sensitivity offsets (`-8` to `+12`), guarded against treating low unverified confidence as certainty.

---

## 12. Database Design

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
    DEVICES ||--o{ MONITORING_SESSIONS : opens
    VIDEO_ACTIVITIES ||--o{ DETECTIONS : produces
    VIDEO_ACTIVITIES ||--o{ SAFETY_ALERTS : raises
    DETECTIONS ||--o{ SAFETY_ALERTS : backs
    SAFETY_ALERTS ||--o{ FEEDBACK : evaluates
    SAFETY_ALERTS ||--o{ NOTIFICATIONS : dispatches
```

All 11 SQLAlchemy tables (`parents`, `children`, `devices`, `monitoring_sessions`, `video_activities`, `detections`, `safety_alerts`, `parental_settings`, `screen_times`, `feedback`, `notifications`) are managed via Alembic migration [6e4c087f8a32_initial_schema.py](file:///c:/Users/Dell/OneDrive/Desktop/SentinelKid-Work/backend/migrations/versions/6e4c087f8a32_initial_schema.py).

---

## 13. Data Flow Diagram

```mermaid
flowchart LR
    Child["Child on YouTube"] -->|"1. Play Video"| Ext["Chrome Extension"]
    Ext -->|"2. POST /video-start"| Backend["FastAPI Server"]
    Backend -->|"3. Temp 360p Clip"| AI["Visual + Audio AI + Risk Engine"]
    AI -->|"4. Detection & Score"| DB[("Database")]
    AI -->|"5. Alert WS Push"| Parent["Parent Dashboard"]
    Ext <-->|"6. Heartbeat / Decision Poll"| Backend
    Parent -->|"7. Release / Feedback"| Backend
```

---

## 14. Use Case Diagram

```mermaid
flowchart LR
    Parent(["Parent"])
    Child(["Child"])
    Ext(["Chrome Extension"])

    Parent --> UC1["Register / Login & Consent"]
    Parent --> UC2["Manage Child Profiles & Age Rules"]
    Parent --> UC3["Generate Device Pairing Code"]
    Parent --> UC4["Receive Real-Time Alerts & Sounds"]
    Parent --> UC5["Release Blocked Video & Submit Feedback"]
    Parent --> UC6["View Analytics & Download PDF Report"]

    Child --> UC7["View Protection Status & Screen Time"]
    Child --> UC8["Read Safe Browsing Tips"]
    Child --> UC9["Watch YouTube with Visible Badge"]

    Ext --> UC10["Send 20s Heartbeats & Queue Offline"]
    Ext --> UC11["Pause & Overlay Flagged Videos"]
```

---

## 15. Implementation Details
- **Memory-Safe Sequential Loading:** `AI_UNLOAD_BETWEEN_STAGES=true` frees each model and runs `gc.collect()` after its stage completes.
- **Zero-Retention Media Policy:** Temporary clips reside in UUID-scoped folders under `backend/tmp_clips/` and are removed in `finally` blocks immediately after inference (`CLIP_RETENTION_SECONDS=0`).
- **PyAV 19 Compatibility:** `audio_detector.py` decodes 16kHz PCM WAV via Python's `wave` module into `float32` NumPy arrays before calling `faster-whisper`, bypassing `av.open(..., metadata_errors="ignore")`.
- **Single-Command Startup:** `start.py` applies Alembic migrations, ensures the `DEMO ACCOUNT` seed exists, and runs FastAPI + Vite simultaneously.

---

## 16. Testing and Results
Automated verification executed in this repository:
- **Backend Test Suite (`pytest` across `test_phase1_2.py`, `test_phase5_8.py`, `test_phase9_10.py`):**
  - Parent registration consent enforcement, login, child profile creation, settings update.
  - One-time pairing code generation, token exchange, code reuse rejection (`404`), heartbeats, video-start reporting.
  - Parent-child authorization isolation (`404` across parent accounts).
  - WebSocket real-time `safety_alert` delivery (`SIMULATION` mode), false-positive feedback, and parent release clearing active blocks.
  - Age-based filtering (`under_7` vs `17_plus`), uncertain confidence guard, configurable thresholds, OpenCV frame sampling, FFmpeg audio extraction, zero-retention temp deletion, and Phase 8 DB/alert/block pipeline execution.
  - Downloadable PDF report generation (`application/pdf`, `%PDF-` verification) and cross-parent isolation.
- **Live Model Verification:** Loaded and executed `openai/clip-vit-base-patch32`, `Falconsai/nsfw_image_detection`, `faster-whisper` (`tiny`), and `MoritzLaurer/xtremedistil-l6-h256-zeroshot-v1.1-all-33` on CPU, verifying `0` signals on neutral inputs and accurate high-confidence detection (`0.863` abusive, `0.849` threatening) on hostile text.
- **Frontend & Extension Verification:** `vite build` completed with `0` errors; all 6 extension JS files passed `node --check`; `manifest.json` validated.

---

## 17. Advantages
1. Genuine visual + audio multi-modal screening instead of fragile title/URL filtering.
2. Explainable alerts with confidence scores, category labels, and parent evaluation feedback.
3. Age-calibrated thresholds and calm, non-shaming child communication.
4. Real-time parent alerts over WebSockets with three distinct severity sounds and PDF reporting.
5. Modular Chrome extension adapter architecture ready for additional video platforms.

---

## 18. Limitations
1. **Temporary clip download dependency:** Browser extensions cannot extract pixels or audio streams from YouTube's DRM/isolated media pipeline directly, so the backend downloads up to 75 seconds at `<=360p` via `yt-dlp`, introducing ~5–20 seconds of CPU inference latency and failing if a video is private or age-gated behind login.
2. **YouTube-only scope:** Only regular YouTube watch pages (`youtube.com/watch?v=...`) are implemented in `YouTubeAdapter`.
3. **Render free-tier RAM limit:** Heavy PyTorch/CLIP/Whisper weights cannot fit inside Render's 512 MB free-tier container; full AI inference runs locally or requires a higher-memory host.
4. **Live browser extension runtime:** Extension scripts were validated syntactically and against live backend APIs, while interactive desktop Chrome + YouTube playback depends on the local Chrome session during evaluation.

---

## 19. Future Enhancements
- Add platform adapters for YouTube Shorts, Vimeo, and educational video portals.
- Offload AI inference to an asynchronous GPU worker queue (e.g., Celery + Redis / Cloud GPU).
- Integrate OCR on video frames for detecting harmful on-screen text and captions.
- Support optional multi-language Whisper models and per-schedule bedtime internet rules.

---

## 20. Conclusion
SentinelKid demonstrates an end-to-end, privacy-conscious approach to child online safety by unifying a Chrome MV3 extension, FastAPI WebSockets, relational persistence, real visual/audio AI models, and human-friendly parent and child dashboards into one cohesive system.

---

## 21. References
1. Radford, A. et al., *"Learning Transferable Visual Models From Natural Language Supervision (CLIP)"*, ICML 2021.
2. Radford, A. et al., *"Robust Speech Recognition via Large-Scale Weak Supervision (Whisper)"*, OpenAI, 2022.
3. Hugging Face Model Hub: `openai/clip-vit-base-patch32`, `Falconsai/nsfw_image_detection`, `MoritzLaurer/xtremedistil-l6-h256-zeroshot-v1.1-all-33`.
4. FastAPI Documentation: https://fastapi.tiangolo.com/
5. Chrome Extensions Manifest V3 Documentation: https://developer.chrome.com/docs/extensions/mv3/
6. SQLAlchemy 2.0 & Alembic Documentation: https://docs.sqlalchemy.org/
