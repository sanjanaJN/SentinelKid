# SentinelKid Installation Guide

## Prerequisites
- Python 3.11+ (tested on Python 3.14.6)
- Node.js 20+ and npm 10+ (tested on Node v24.19.0 / npm 11.17.0)
- Google Chrome (for loading the Manifest V3 extension)
- Optional: PostgreSQL 15+ (SQLite works automatically out of the box if PostgreSQL is not running locally)

## 1. Clone and Configure Environment

```powershell
git clone <your-repo-url>
cd SentinelKid-Work
copy .env.example .env
```

By default, `.env` uses local SQLite (`sqlite:///./backend/sentinelkid.db`) and sets `AI_ENGINE_ENABLED=true` with `AI_UNLOAD_BETWEEN_STAGES=true`.

## 2. Install Backend & AI Dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

This installs FastAPI, SQLAlchemy, Alembic, PyTorch, OpenCV (`opencv-python-headless`), Hugging Face `transformers`, `faster-whisper`, `yt-dlp`, `imageio-ffmpeg` (bundled FFmpeg binary), and `reportlab`.

## 3. Apply Database Migrations & Seed Demo Account

```powershell
cd backend
..\.venv\Scripts\alembic.exe upgrade head
..\.venv\Scripts\python.exe -m app.core.seed
cd ..
```

This creates one seeded demo parent account labelled **DEMO ACCOUNT**:
- Email: `demo@sentinelkid.org`
- Password: `DemoUser!2026`

## 4. Install Frontend Dependencies

```powershell
cd frontend
npm install
cd ..
```

## 5. Start Both Backend and Frontend (Single Command)

```powershell
.\.venv\Scripts\python.exe start.py
```

Open `http://127.0.0.1:5173` in Chrome.
