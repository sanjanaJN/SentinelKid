# SentinelKid Feature Checklist

Status legend:
- `TODO`: Not built yet
- `PARTIAL`: Built in part or pending integration/later phase or manual Chrome runtime verification
- `SIMULATED`: Runs with an explicit simulation mode (clearly labelled `SIMULATION`)
- `DONE`: Built, run, and verified working

---

## A. Parent Dashboard (Spec Section 3)
- [x] **Overview: Total videos monitored** — `DONE`
- [x] **Overview: Total safety alerts** — `DONE`
- [x] **Overview: High / Critical / Extreme detection counts** — `DONE`
- [x] **Overview: Child monitoring status** — `DONE`
- [x] **Overview: AI detection engine status** — `DONE` (Verified live `active` via `/api/monitoring/health`)
- [x] **Overview: Extension connection status** — `DONE`
- [x] **Overview: Recent activity feed** — `DONE`
- [x] **Real-time alerts: Child name, video title, URL, category, risk level, confidence, timestamp, explanation, action taken** — `DONE`
- [ ] **Real-time alerts: Browser notifications** — `PARTIAL` (Browser Notification API wired; awaits live desktop browser permission check)
- [ ] **Real-time alerts: 3 distinct alert sounds (high, critical, extreme)** — `PARTIAL` (Web Audio synthesizer wired; awaits live desktop audio playback check)
- [x] **Real-time alerts: Notification history** — `DONE`
- [x] **Child activity: Videos watched** — `DONE`
- [x] **Child activity: Websites visited on supported platforms** — `DONE` (`youtube`)
- [x] **Child activity: Video duration** — `DONE`
- [x] **Child activity: Date and time** — `DONE`
- [x] **Child activity: Risk classification** — `DONE`
- [x] **Child activity: Daily screen time** — `DONE`
- [x] **Child activity: Most-used platforms** — `DONE`
- [x] **Risk analytics: Daily and weekly reports (Recharts, DB-backed)** — `DONE`
- [x] **Risk analytics: Risk distribution chart** — `DONE`
- [x] **Risk analytics: Category-wise detection statistics** — `DONE`
- [x] **Risk analytics: Screen-time analytics** — `DONE`
- [x] **Risk analytics: Weekly activity trends** — `DONE`
- [x] **Risk analytics: Frequently detected risk categories** — `DONE`
- [x] **Parental controls: Enable / disable monitoring** — `DONE`
- [x] **Parental controls: Configure age groups** — `DONE`
- [x] **Parental controls: Set content sensitivity** — `DONE`
- [x] **Parental controls: Allowed and restricted categories** — `DONE`
- [x] **Parental controls: Screen-time limits** — `DONE`
- [x] **Parental controls: Notification preferences** — `DONE`
- [x] **Parental controls: Review detected incidents** — `DONE`
- [x] **Parental controls: Release a blocked video after review** — `DONE`
- [x] **Reports: Downloadable PDF safety report (activity summary, detection count, categories, severity distribution, screen time, recommendations)** — `DONE` (Verified in `pytest` & `AnalyticsPage.jsx`)

## B. Child Dashboard (Spec Section 4)
- [x] **Child profile summary** — `DONE`
- [x] **Protection status big indicator (GREEN Protection Active / YELLOW Monitoring Limited / RED Protection Offline tied to real service health)** — `DONE`
- [x] **Monitored activity view** — `DONE`
- [x] **Daily screen-time information** — `DONE`
- [x] **Safe browsing guidance** — `DONE`
- [x] **Friendly safety reminders** — `DONE`
- [x] **Blocked-content history** — `DONE`
- [x] **Safety tips** — `DONE`
- [x] **Exact non-shaming block message ("SentinelKid paused this video because it may contain content that is not suitable for your age. Your parent has been notified.")** — `DONE`

## C. Visual Content Detection (Spec Section 5A)
- [x] **OpenCV frame extraction with configurable sampling interval and adaptive suspicious-frame boost** — `DONE` (Verified in `pytest`)
- [x] **CLIP ViT-B/32 semantic visual screening** — `DONE` (Verified real inference on CPU)
- [x] **NSFW image classifier** — `DONE` (Verified real `Falconsai/nsfw_image_detection` inference on CPU)
- [x] **Secondary verification stage for uncertain detections** — `DONE` (Dense adaptive window verification in `visual_detector.py`)
- [x] **Categories: adult/NSFW, physical violence, blood/graphic, weapons-related violence, disturbing visuals, dangerous/age-inappropriate** — `DONE`
- [x] **Never classify using only title or URL** — `DONE` (`analysis_pipeline.py` marks `unavailable` if clip cannot be fetched)

## D. Audio & Language Detection (Spec Section 5B)
- [x] **FFmpeg audio extraction from downloaded temporary clip** — `DONE` (Verified in `pytest` via `imageio-ffmpeg`)
- [x] **Speech-to-text conversion (Whisper tiny/base)** — `DONE` (Verified real `faster-whisper` `tiny` load & PCM decode)
- [x] **Abusive language detection (NLP)** — `DONE` (Verified `XtremeDistil` NLI on CPU)
- [x] **Threatening language detection** — `DONE` (Verified `XtremeDistil` NLI on CPU)
- [x] **Age-inappropriate spoken content detection** — `DONE` (Implemented in `audio_detector.py`)
- [x] **Combine audio and visual results** — `DONE` (Multi-modal fusion + corroboration in `risk_engine.py`)

## E. Risk Engine (Spec Section 5C)
- [x] **Four severity levels: LOW, HIGH, CRITICAL, EXTREME** — `DONE`
- [x] **Structured output: category, confidence, severity, explanation, recommended action** — `DONE`
- [x] **Configurable thresholds (do not treat confidence as certainty)** — `DONE` (Verified in `pytest`)
- [x] **Smart risk score combining visual risk, audio risk, confidence, category, and age appropriateness** — `DONE` (Verified in `pytest`)
- [x] **Age groups: Under 7, 7-10, 11-13, 14-16, 17+ with distinct sensitivity and recommendations** — `DONE` (Verified in `pytest`)

## F. Chrome Extension (Spec Section 6)
- [x] **Manifest V3 plain JS structure (manifest.json, background.js, content.js, popup.html, popup.js, options.html, options.js, styles.css)** — `DONE`
- [ ] **Detect YouTube video start and capture video metadata** — `PARTIAL` (Implemented & syntax-checked; awaits live desktop Chrome + YouTube test)
- [ ] **Send heartbeat and monitoring status to backend** — `PARTIAL` (Backend API verified; awaits live desktop Chrome test)
- [ ] **Apply real backend detection decisions (no random or hardcoded pausing)** — `PARTIAL` (Decision polling wired in `background.js`; awaits live desktop Chrome test)
- [ ] **CRITICAL/EXTREME: immediate pause, full-screen overlay, priority parent notification** — `PARTIAL` (Pipeline + overlay wired; awaits live YouTube Chrome test)
- [ ] **HIGH: pause and notify per parental settings** — `PARTIAL` (Policy logic verified; awaits live YouTube Chrome test)
- [ ] **LOW: record only unless configured** — `PARTIAL` (Policy logic verified; awaits live YouTube Chrome test)
- [ ] **Persistent overlay: re-pauses and mutes if player tries to resume, no "watch anyway" button** — `PARTIAL` (Watchdog implemented in `content.js`; awaits live Chrome test)
- [x] **Parent-authorized release from dashboard removes block** — `DONE`
- [x] **Pairing with one-time code from parent dashboard (no hardcoded child IDs)** — `DONE`
- [ ] **Detect disconnection, report monitoring failures, green/yellow/red icon badge, queue events offline** — `PARTIAL` (Implemented in `background.js`; awaits live Chrome disconnect test)
- [x] **Modular platform adapter architecture (YouTube implemented; extensible for future sites)** — `DONE`
- [ ] **Visible "Protected by SentinelKid" badge (no hidden surveillance)** — `PARTIAL` (Implemented in `content.js`; awaits live YouTube Chrome check)
- [ ] **Popup showing status, child name, last heartbeat, current video decision** — `PARTIAL` (Implemented; awaits Chrome popup check)
- [ ] **Options page for backend URL and pairing** — `PARTIAL` (Implemented; awaits Chrome options check)

## G. Real-Time Notifications (Spec Section 7)
- [x] **Pipeline: detection stored -> alert created -> WebSocket push to authenticated parent** — `DONE`
- [x] **Live dashboard updates without manual refresh** — `DONE`
- [ ] **Browser notification API integration** — `PARTIAL` (Wired; awaits desktop browser permission test)
- [ ] **3 distinct severity audio alerts (High, Critical, Extreme)** — `PARTIAL` (Wired; awaits desktop audio test)
- [x] **Notification history log** — `DONE`
- [x] **Emergency priority handling for Critical/Extreme** — `DONE`

## H. Extra Features (Spec Section 8)
- [x] **AI Explainable Detection (plain-language reason, category, confidence)** — `DONE`
- [x] **Age-Based Content Filtering** — `DONE`
- [x] **Smart Risk Scoring** — `DONE`
- [x] **Safety Health Monitor (extension, backend, AI engine, WebSocket, last heartbeat)** — `DONE`
- [x] **False-Positive Feedback (Correct / False positive / Needs review; no auto-retraining)** — `DONE`
- [x] **Smart Daily Safety Summary (videos, alerts, top category, screen time, suggested actions)** — `DONE`
- [x] **Emergency Alert Priority** — `DONE`
- [x] **Multiple child profiles per parent account** — `DONE`

## I. Database Design (Spec Section 9)
- [x] **SQLAlchemy models: Parent, Child, Device, MonitoringSession, VideoActivity, Detection, SafetyAlert, ParentalSettings, ScreenTime, Feedback, Notification** — `DONE`
- [x] **Proper foreign key relationships and cascades** — `DONE`
- [x] **Alembic migrations configured and verified** — `DONE`
- [x] **Secure parent-child authorization (no hardcoded demo IDs as auth)** — `DONE`

## J. Security and Privacy (Spec Section 10)
- [x] **Parent registration & login with secure password hashing** — `DONE`
- [x] **JWT-based authentication & role-based authorization** — `DONE`
- [x] **Pydantic input validation** — `DONE`
- [x] **Environment variables (.env.example)** — `DONE`
- [x] **API rate limiting** — `DONE`
- [x] **Consent and privacy controls** — `DONE`
- [x] **HTTPS/WSS deployment guidance** — `DONE` (`docs/DEPLOYMENT_GUIDE.md` + `render.yaml`)
- [x] **Temporary clip deletion after analysis (retention policy; no raw video/audio stored)** — `DONE` (Verified in `pytest`)
- [x] **Disclosed monitoring notice for parent and child** — `DONE`

## K. UI/UX Design (Spec Section 11 & Brand Guidelines)
- [x] **Tailwind colour tokens (60-30-10 dark navy, maroon, soft red accent, rare violet, separate status colours, child palette, 5 chart colours)** — `DONE`
- [x] **Human-made typography (Google Fonts display + body), Lucide icons only, custom SVG logo & empty-state illustrations** — `DONE`
- [x] **Landing page with animated live protection-status shield (Framer Motion)** — `DONE`
- [x] **Login page** — `DONE`
- [x] **Registration page** — `DONE`
- [x] **Role selection page** — `DONE`
- [x] **Parent Dashboard** — `DONE`
- [x] **Child Dashboard (softer, calmer palette and tone)** — `DONE`
- [x] **Alert detail view** — `DONE`
- [x] **Analytics page** — `DONE`
- [x] **Settings page** — `DONE`
- [x] **Responsive layout (desktop, tablet, mobile), skeleton loaders, empty states, prefers-reduced-motion** — `DONE`

## L. Testing (Spec Section 13)
- [x] **Test: Parent registration and login** — `DONE`
- [x] **Test: Child profile creation** — `DONE`
- [x] **Test: Video activity reporting** — `DONE`
- [x] **Test: AI visual classification** — `DONE` (Real CLIP + NSFW verified on CPU; OpenCV sampling verified in `pytest`)
- [x] **Test: Audio classification** — `DONE` (Real Whisper `tiny` + XtremeDistil verified on CPU; FFmpeg extraction verified in `pytest`)
- [x] **Test: Risk scoring** — `DONE` (Verified in `pytest`)
- [x] **Test: False-positive feedback** — `DONE`
- [x] **Test: WebSocket notifications** — `DONE`
- [x] **Test: Automatic video blocking** — `DONE` (Verified end-to-end in `test_phase8_pipeline_auto_block_and_alert_creation`)
- [x] **Test: Extension connection status** — `DONE`
- [x] **Test: Parent release action** — `DONE`
- [x] **Explicitly labelled SIMULATION test mode (never disguised as real AI)** — `SIMULATED`

## M. Mini-Project Documentation & Guides (Spec Section 14)
- [x] **21-section CSE engineering mini-project report** — `DONE` (`docs/PROJECT_REPORT.md`)
- [x] **Project README (first person plural, honest limitations)** — `DONE`
- [x] **Installation guide** — `DONE` (`docs/INSTALLATION_GUIDE.md`)
- [x] **API documentation** — `DONE` (`docs/API_DOCS.md` + live OpenAPI `/docs`)
- [x] **Chrome extension setup guide** — `DONE` (`docs/EXTENSION_SETUP_GUIDE.md`)
- [x] **Deployment guide (Render + HTTPS/WSS + model size notes)** — `DONE` (`docs/DEPLOYMENT_GUIDE.md` + `render.yaml`)
- [x] **Screenshots folder placeholder (`docs/screenshots/`)** — `DONE`
- [x] **Demo walkthrough & 5-minute demo script** — `DONE` (`docs/DEMO_WALKTHROUGH.md`)
- [x] **Architecture & progress docs (`docs/DECISIONS.md`, `docs/PROGRESS.md`, `docs/HOW_IT_WORKS.md`)** — `DONE`
