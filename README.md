# SentinelKid

**AI-Powered Child Online Safety & Intelligent Parental Monitoring System**

We built SentinelKid as a complete, integrated child online safety platform combining a React web app (Parent Console & Child Dashboard), a FastAPI + WebSocket backend, a multi-modal PyTorch/Transformers AI engine, and a Manifest V3 Chrome extension for YouTube.

## Completed Modules (Phases 1–10)
- **Parent Console & Child Dashboard:** Dark navy + maroon Parent Console with real-time WebSocket alerts, 3 severity sounds, Recharts DB-backed analytics, downloadable PDF safety reports, and a calmer Child Dashboard with a live 3-state protection indicator.
- **AI Content Detection & Risk Engine:** Temporary `<=360p` clip fetch via `yt-dlp`, OpenCV adaptive frame sampling, `CLIP ViT-B/32` + `Falconsai/nsfw_image_detection`, FFmpeg + `faster-whisper` (`tiny`) + `XtremeDistil` NLI speech detection, age-calibrated risk scoring (`Under 7` to `17+`), and immediate temporary clip deletion (`retention=0s`).
- **Chrome Extension (Manifest V3):** Modular `YouTubeAdapter`, visible `"Protected by SentinelKid"` badge, 20-second heartbeat, offline event queue, one-time pairing codes, and persistent blocking overlay until parent release.

## Honest Limitations
- **Why `yt-dlp` is used:** A Chrome extension cannot read raw frames or audio directly from YouTube's isolated media pipeline. SentinelKid fetches up to 75 seconds at `<=360p` via `yt-dlp`, runs local CPU inference, and deletes the temporary clip immediately (`CLIP_RETENTION_SECONDS=0`).
- **YouTube-only:** Only regular YouTube watch pages are implemented (`YouTubeAdapter`).
- **Render free tier:** Heavy PyTorch/CLIP/Whisper weights do not fit Render's 512 MB free tier; run locally via `start.py` for full AI screening or disable AI (`AI_ENGINE_ENABLED=false`) on free-tier hosting.

## Quick Start (One Command)

```powershell
.\.venv\Scripts\python.exe start.py
```

- **Frontend:** `http://127.0.0.1:5173`
- **Backend API Docs:** `http://127.0.0.1:8000/docs`
- **DEMO ACCOUNT:** `demo@sentinelkid.org` / `DemoUser!2026`

## Documentation Index
- [21-Section CSE Project Report](docs/PROJECT_REPORT.md)
- [Installation Guide](docs/INSTALLATION_GUIDE.md)
- [API Documentation](docs/API_DOCS.md)
- [Chrome Extension Setup Guide](docs/EXTENSION_SETUP_GUIDE.md)
- [Render & HTTPS/WSS Deployment Guide](docs/DEPLOYMENT_GUIDE.md)
- [5-Minute Demo Walkthrough](docs/DEMO_WALKTHROUGH.md)
- [Feature Checklist](docs/FEATURE_CHECKLIST.md) | [Engineering Decisions](docs/DECISIONS.md) | [How It Works](docs/HOW_IT_WORKS.md)
