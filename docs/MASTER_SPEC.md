# SENTINELKID
## AI-Powered Child Online Safety & Intelligent Parental Monitoring System

Act as an expert full-stack developer, AI/ML engineer, software architect and UI/UX designer.

Build a complete, functional, modern web application named **SentinelKid – AI-Powered Child Online Safety and Intelligent Parental Monitoring System** FROM SCRATCH.

This is a CSE engineering mini-project. It should be technically impressive, visually premium, innovative and suitable for a live college project demonstration.

Do not create just a frontend prototype. Build the frontend, backend, AI detection pipeline, Chrome extension, database and real-time notification system.

Work directly in the Antigravity workspace. Create all required folders and files, install dependencies, implement the features and test the application.

Do not stop after creating the UI. Continue implementing the backend and integrations.

---

# 1. PROJECT VISION

SentinelKid is an intelligent child online safety platform that monitors supported online video content, detects potentially harmful or age-inappropriate material using AI, pauses or blocks flagged videos and immediately alerts parents.

The system must have two separate dashboards:

1. Parent Dashboard
2. Child Dashboard

The main objective is:

**When a child watches potentially harmful content, SentinelKid should identify the risk, pause/block the video and immediately notify the parent.**

Start with YouTube integration through a Chrome Extension. Design the architecture so that additional supported websites can be integrated later.

# 2. TECHNOLOGY STACK

Use the following technologies:

Frontend:
- React.js
- Vite
- Tailwind CSS
- Framer Motion
- Lucide React icons
- Recharts for analytics

Backend:
- Python
- FastAPI
- REST APIs
- WebSockets for real-time communication

Database:
- PostgreSQL
- SQLAlchemy ORM
- Alembic migrations

AI/ML:
- PyTorch
- Hugging Face Transformers
- OpenCV
- CLIP for visual content screening
- An NSFW image classifier
- Speech-to-text using Whisper or an appropriate lightweight alternative
- NLP-based abusive language detection

Browser integration:
- Chrome Extension Manifest V3
- JavaScript
- Chrome Storage API
- Content scripts
- Background service worker

Deployment:
- Render for backend and frontend hosting
- Environment variables for configuration

Use compatible package versions and document installation instructions.

# 3. PARENT DASHBOARD

Create a premium parent dashboard with the following sections.

### A. Overview
- Total videos monitored
- Total safety alerts
- High-risk detections
- Critical detections
- Extreme-risk detections
- Child monitoring status
- AI detection engine status
- Extension connection status
- Recent activity

### B. Real-Time Safety Alerts

When harmful content is detected, immediately display:

- Child profile name
- Video title
- Video URL
- Detection category
- Risk level
- AI confidence score
- Detection timestamp
- Explanation of why the content was flagged
- Action taken by SentinelKid

Show browser notifications and play distinct alert sounds based on severity.

### C. Child Activity Monitoring

Display:
- Videos watched
- Websites visited on supported platforms
- Video duration
- Date and time
- Risk classification
- Daily screen time
- Most-frequently accessed platforms

### D. Risk Analytics

Provide:
- Daily and weekly risk reports
- Risk distribution charts
- Category-wise detection statistics
- Screen-time analytics
- Weekly activity trends
- Frequently detected risk categories

Use attractive charts and visual analytics.

### E. Parental Controls

Allow parents to:
- Enable or disable monitoring
- Configure age groups
- Set content sensitivity
- Configure allowed and restricted categories
- Set screen-time limits
- Configure notification preferences
- Review detected incidents
- Release a blocked video after reviewing the alert

### F. Reports

Generate downloadable PDF safety reports containing:
- Child activity summary
- Number of detections
- Risk categories
- Severity distribution
- Screen-time information
- Recommendations for parents

# 4. CHILD DASHBOARD

Design a friendly, attractive and simple interface.

Include:

- Child profile
- Protection status
- Monitored activity
- Daily screen-time information
- Safe browsing guidance
- Friendly safety reminders
- Blocked-content history
- Safety tips

Display a highly visible protection indicator:

GREEN: Protection Active

YELLOW: Monitoring Limited

RED: Protection Offline

Do not show protection as active unless the extension, backend and detection services are actually operational.

When a video is blocked, show a friendly message:

"SentinelKid paused this video because it may contain content that is not suitable for your age. Your parent has been notified."

Do not shame or frighten the child.

# 5. AI-POWERED CONTENT DETECTION ENGINE

This is the most important module.

Implement a genuine AI-based content detection pipeline.

### A. Visual Content Detection

Analyze video frames to identify:

1. Adult/NSFW content
2. Physical violence
3. Blood and graphic scenes
4. Weapons-related violent imagery
5. Disturbing visuals
6. Dangerous or age-inappropriate content

Use:
- OpenCV for frame extraction
- CLIP for semantic visual screening
- An appropriate NSFW classifier
- A secondary verification stage for uncertain detections

Do not classify videos using only their titles or URLs.

Sample frames intelligently rather than processing every frame.

Use configurable sampling intervals and increase sampling when suspicious content is identified.

### B. Audio Detection

Implement:
- Audio extraction
- Speech-to-text conversion
- Abusive language detection
- Threatening language detection
- Age-inappropriate spoken content detection

Use Whisper or another suitable speech recognition model.

Combine audio and visual results where possible.

### C. Risk Classification

Implement four severity levels:

LOW:
Minor concern or potentially unsuitable material.

HIGH:
Potentially inappropriate content requiring attention.

CRITICAL:
Clearly concerning content requiring immediate intervention.

EXTREME:
Severe content requiring urgent intervention.

Each classification should include:
- Category
- Confidence score
- Severity
- Explanation
- Recommended action

Make risk thresholds configurable.

Avoid treating model confidence as guaranteed certainty. Use secondary verification and configurable thresholds to reduce false positives.

# 6. AUTOMATIC VIDEO PAUSE AND BLOCKING

Implement a Chrome Extension using Manifest V3.

Initially support regular YouTube video playback.

Required functionality:

1. Detect when a video starts playing.
2. Capture video metadata.
3. Report monitoring status to the backend.
4. Receive detection results from the backend.
5. Pause the currently flagged video.
6. Display a full-screen SentinelKid blocking overlay.
7. Prevent accidental immediate playback while the block remains active.
8. Send the detection result to the parent dashboard.
9. Allow a parent-authorized release action.

For CRITICAL and EXTREME risks:
- Immediately pause the video.
- Display the blocking overlay.
- Send a priority parent notification.

For HIGH risks:
- Pause playback and notify the parent according to parental settings.

For LOW risks:
- Record the event without automatically blocking unless configured.

Important: The extension must apply actual backend detection decisions. Do not simply pause random videos or use hardcoded detection results.

The extension should detect disconnection and report monitoring failures.

Do not claim to support every website. Design a modular platform adapter architecture so more sites can be added later.

# 7. REAL-TIME PARENT NOTIFICATIONS

Use FastAPI WebSockets.

When a detection is confirmed:

1. Backend stores the detection.
2. Backend creates an alert.
3. Backend sends the alert to the authenticated parent.
4. Parent dashboard updates immediately.
5. Browser notification appears.
6. Appropriate alert sound plays.
7. Child's matching video is paused and blocked.

Create different sounds for:
- High
- Critical
- Extreme

Also include a notification history.

Notifications must not depend on the parent manually refreshing the dashboard.

# 8. INNOVATIVE EXTRA FEATURES

Implement the following additional features to make the project stand out.

### A. AI Explainable Detection

For every detection, show why the content was flagged.

Example:

"Potentially violent visual content detected. The system identified visual patterns associated with physical aggression."

Display confidence and the category.

### B. Age-Based Content Filtering

Allow parents to configure age groups:
- Under 7
- 7–10
- 11–13
- 14–16
- 17+

Adjust content sensitivity and recommendations based on the selected age group.

### C. Smart Risk Scoring

Combine:
- Visual risk
- Audio risk
- Detection confidence
- Content category
- Age appropriateness

Generate an overall risk score.

### D. Safety Health Monitor

Continuously monitor:
- Extension connection
- Backend connection
- AI model availability
- Notification connection
- Last successful heartbeat

If monitoring becomes unavailable, notify the parent and display Protection Offline.

### E. False Positive Feedback

Allow parents to mark an alert as:
- Correct detection
- False positive
- Needs review

Store feedback for future model evaluation.

Do not automatically retrain models from unverified feedback.

### F. Smart Daily Safety Summary

Generate a daily summary for parents with:
- Videos monitored
- Alerts detected
- Most common risk category
- Screen-time statistics
- Suggested parental actions

### G. Emergency Alert Priority

Use priority handling for critical and extreme incidents.

### H. Family Multiple-Child Support

Design the database and UI to support multiple child profiles under one parent account.

# 9. DATABASE DESIGN

Create suitable SQLAlchemy models for:

- Parent
- Child
- Device
- MonitoringSession
- VideoActivity
- Detection
- SafetyAlert
- ParentalSettings
- ScreenTime
- Feedback
- Notification

Create proper relationships and database migrations.

Implement secure parent-child authorization.

Do not use hardcoded demo IDs as the actual authentication system.

# 10. SECURITY AND PRIVACY

Implement:
- Parent authentication
- Secure password hashing
- JWT-based authentication
- Role-based authorization
- Secure API validation
- Environment variable configuration
- HTTPS/WSS deployment
- Rate limiting
- Consent and privacy controls
- Secure handling of child activity data

Avoid storing raw video or audio unless explicitly required and consented to. Prefer processing temporary samples and deleting them according to a retention policy.

Clearly disclose monitoring to children and parents. Do not implement hidden surveillance or bypass website security restrictions.

# 11. UI/UX DESIGN

The website must look like a premium modern SaaS application.

Theme:
- Deep navy / near-black background
- Dark maroon accents
- Soft red and violet highlights
- Glassmorphism cards
- Smooth gradients
- Subtle animations
- Rounded dashboard panels
- Professional typography
- Consistent spacing

Use a premium dark theme throughout.

Create:
- Modern login page
- Registration page
- Role selection
- Parent dashboard
- Child dashboard
- Alert detail view
- Analytics page
- Settings page

Use Framer Motion for subtle transitions.

Use responsive layouts for desktop, tablet and mobile.

Avoid clutter, excessive neon colors and generic template-like design.

# 12. PROJECT STRUCTURE

Organize the code professionally.

Suggested structure:

SentinelKid/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── dashboards/
│   │   │   ├── ParentDashboard.jsx
│   │   │   └── ChildDashboard.jsx
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── context/
│   │   └── assets/
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── video_processor.py
│   │   │   ├── visual_detector.py
│   │   │   ├── audio_detector.py
│   │   │   ├── risk_engine.py
│   │   │   └── notification_service.py
│   │   ├── websocket/
│   │   └── main.py
│   ├── migrations/
│   └── requirements.txt
│
├── extension/
│   ├── manifest.json
│   ├── background.js
│   ├── content.js
│   ├── popup.html
│   ├── popup.js
│   └── styles.css
│
├── ml/
│   ├── models/
│   ├── preprocessing/
│   ├── evaluation/
│   └── README.md
│
├── docs/
├── .env.example
├── README.md
└── requirements.txt

You may improve the structure when technically necessary.

# 13. TESTING

Create tests for:

- Parent registration and login
- Child profile creation
- Video activity reporting
- AI visual classification
- Audio classification
- Risk scoring
- False-positive feedback
- WebSocket notifications
- Automatic video blocking
- Extension connection status
- Parent release action

Include a simulated test mode clearly labelled as simulation. Never present simulated detections as genuine AI predictions.

# 14. MINI-PROJECT DOCUMENTATION

Create documentation suitable for a CSE engineering mini-project.

Include:

1. Abstract
2. Introduction
3. Problem Statement
4. Objectives
5. Existing System
6. Proposed System
7. System Architecture
8. Module Description
9. Hardware and Software Requirements
10. Technology Stack
11. AI/ML Methodology
12. Database Design
13. Data Flow Diagram
14. Use Case Diagram
15. Implementation Details
16. Testing and Results
17. Advantages
18. Limitations
19. Future Enhancements
20. Conclusion
21. References

Also create:
- Project README
- Installation guide
- API documentation
- Chrome extension setup guide
- Deployment guide
- Screenshots folder placeholder
- Demo walkthrough

# 15. DEVELOPMENT INSTRUCTIONS

Follow this implementation order:

PHASE 1: Project architecture and database.

PHASE 2: Authentication and backend APIs.

PHASE 3: Premium React frontend and both dashboards.

PHASE 4: Chrome extension and monitoring heartbeat.

PHASE 5: AI visual detection.

PHASE 6: Audio and language detection.

PHASE 7: Risk scoring and age-based filtering.

PHASE 8: Automatic pause/block and parent notifications.

PHASE 9: Analytics, reports and additional features.

PHASE 10: Testing, documentation and Render deployment.

After each phase:
- Run the application.
- Test the implemented functionality.
- Fix errors before continuing.
- Update the README.
- Maintain a list of completed and pending features.

Do not use fake data for features claimed to be functional.

If a model requires a large download or GPU, provide a lightweight alternative and a clear setup procedure. Do not silently substitute a placeholder model.

# FINAL EXPECTATION

Deliver a complete, professional, functional SentinelKid application that can be demonstrated during a college mini-project evaluation.

The most important demonstration scenario is:

1. Parent logs into the Parent Dashboard.
2. Parent creates a child profile and connects the child's Chrome extension.
3. Child opens YouTube and watches a supported video.
4. SentinelKid monitors and analyzes the video.
5. AI identifies potentially harmful content.
6. The system assigns a risk level and generates an explanation.
7. The video is automatically paused and blocked according to the configured policy.
8. The parent receives an immediate browser notification and dashboard alert.
9. The parent reviews the incident.
10. Parent can review or release the block.

Build this as a real integrated system, not merely a collection of disconnected screens.

Start by creating the project architecture, then implement the application step by step. Do not stop at planning or asking me what to build next.
