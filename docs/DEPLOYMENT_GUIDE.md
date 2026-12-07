# SentinelKid Deployment Guide (Render & HTTPS/WSS)

## Architecture & Hosting Notes
SentinelKid includes a [render.yaml](file:///c:/Users/Dell/OneDrive/Desktop/SentinelKid-Work/render.yaml) blueprint defining:
1. `sentinelkid-api`: FastAPI web service (`backend/`)
2. `sentinelkid-web`: Static React/Vite frontend (`frontend/dist`)
3. `sentinelkid-db`: Managed PostgreSQL database

## Important Model Size Constraint on Render Free Tier
Render's free web service tier provides **512 MB RAM**. PyTorch, `openai/clip-vit-base-patch32`, `Falconsai/nsfw_image_detection`, `faster-whisper`, and `XtremeDistil` require **~700 MB+ peak RAM** even with sequential stage unloading (`AI_UNLOAD_BETWEEN_STAGES=true`), plus disk space for model weights.

- **For college demo / live AI evaluation:** Run the full stack locally via `.\.venv\Scripts\python.exe start.py`.
- **For free-tier cloud preview on Render:** Set `AI_ENGINE_ENABLED=false` in Render environment variables so the dashboard, auth, PostgreSQL database, device pairing, WebSockets, PDF reports, and `SIMULATION` test flow run reliably within 512 MB RAM.
- **For cloud AI inference:** Upgrade `sentinelkid-api` to a 4 GB+ RAM instance (or deploy the AI worker on a GPU/high-RAM host) and set `AI_ENGINE_ENABLED=true`.

## HTTPS and WSS Configuration
1. **TLS termination:** Render automatically serves web services over `https://` and `wss://`.
2. **Frontend env vars:** Set `VITE_API_URL=https://sentinelkid-api.onrender.com` and `VITE_WS_URL=wss://sentinelkid-api.onrender.com` during the static build.
3. **CORS:** Update `ALLOWED_ORIGINS` and `FRONTEND_URL` on `sentinelkid-api` to `https://sentinelkid-web.onrender.com`.
4. **Chrome Extension:** Update `host_permissions` in `extension/manifest.json` (and the Options page Backend API URL) to `https://sentinelkid-api.onrender.com/*`.
5. **Secrets:** Never commit `.env`; let Render auto-generate `JWT_SECRET_KEY` and inject `DATABASE_URL` from PostgreSQL.
