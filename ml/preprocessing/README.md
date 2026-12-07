# Preprocessing Pipeline

Implemented in `backend/app/services/video_processor.py`:
- Temporary <=360p clip fetching (`CLIP_MAX_DURATION_SECONDS=75`) via `yt-dlp`.
- OpenCV frame sampling (`DEFAULT_FRAME_SAMPLE_INTERVAL=5s`, adaptive dense boost `2s` on suspicious timestamps).
- FFmpeg 16kHz mono WAV extraction via `imageio-ffmpeg`.
- Immediate deletion of temporary folders after inference (`CLIP_RETENTION_SECONDS=0`).
