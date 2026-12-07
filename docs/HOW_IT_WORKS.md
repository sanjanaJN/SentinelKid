# How SentinelKid Works

SentinelKid connects four components into one live safety loop:

1. **Chrome Extension (Manifest V3, `extension/`)**
   - Uses `adapters/platformAdapter.js` + `adapters/youtubeAdapter.js` (only YouTube is supported).
   - Displays a visible `"Protected by SentinelKid"` badge on YouTube watch pages.
   - Pairs via a one-time 6-character code (`POST /api/devices/pair`) and sends 20s heartbeats (`POST /api/devices/heartbeat`), queuing events offline if the server is unreachable.
   - When a YouTube video starts, `content.js` sends metadata to `POST /api/monitoring/video-start`. While analysis is in progress (`analysis_status: "analyzing"`), `background.js` checks `GET /api/monitoring/decision/{video_id}` every 5s and immediately pauses, mutes, and displays the full-screen SentinelKid overlay if `should_block` becomes `true`.

2. **FastAPI Backend & WebSockets (`backend/`)**
   - Manages auth, parental controls, 11 SQLAlchemy models, `/ws/parent`, and `/ws/device`.
   - `health_service.py` verifies `AI_ENGINE_ENABLED=true` AND live ML imports (`torch`, `cv2`, `transformers`, `faster_whisper`, `yt_dlp`). Only when backend + extension heartbeat + AI runtime are all operational does protection status read **GREEN ("Protection Active")**.

3. **AI Content Detection & Risk Engine (`backend/app/services/`)**
   - `video_processor.py` downloads up to 75s at <=360p via `yt-dlp`, extracts OpenCV frames at configurable intervals (plus dense 2s adaptive sampling around suspicious timestamps), and extracts 16kHz mono WAV audio via FFmpeg.
   - `visual_detector.py` runs `openai/clip-vit-base-patch32` + `Falconsai/nsfw_image_detection` + secondary verification.
   - `audio_detector.py` runs `faster-whisper` (`tiny`, CPU `int8`) + `MoritzLaurer/xtremedistil-l6-h256-zeroshot-v1.1-all-33` across abusive, threatening, and age-inappropriate speech.
   - `risk_engine.py` combines visual + audio scores with age-group multipliers (`under_7` to `17+`), configurable thresholds, and uncertainty guards to emit `LOW`/`HIGH`/`CRITICAL`/`EXTREME` decisions and plain-language explanations.
   - Temporary clips are deleted immediately in a `finally` block (`CLIP_RETENTION_SECONDS=0`).

4. **React Frontend (`frontend/`)**
   - **Parent Console**: Live WebSocket alert stream, 3 distinct Web Audio alert tones, incident inspection, `"Release this video"` action, false-positive feedback (stored for offline evaluation, never auto-retrained), live YouTube URL screening (`POST /api/monitoring/analyze-url`), and Recharts analytics.
   - **Child Dashboard**: Calm palette, 3-state protection banner, screen-time meter, safety tips, and non-shaming paused-video notes.
