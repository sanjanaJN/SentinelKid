# SentinelKid ML Workspace

This directory holds model setup notes, preprocessing utilities, and evaluation scripts for Phases 5–7:
- `models/`: Model loaders and configuration (CLIP ViT-B/32, NSFW image classifier, Whisper tiny/base, NLP abusive/threatening speech classifier).
- `preprocessing/`: OpenCV adaptive frame sampling and FFmpeg audio extraction helpers.
- `evaluation/`: Offline evaluation scripts using parent false-positive feedback (never automatic retraining on unverified labels).

Phases 1–4 focus on the database, authentication, APIs, dashboards, and Chrome extension heartbeat. AI inference modules will be wired in Phases 5–7.
