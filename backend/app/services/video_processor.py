"""Temporary video clip downloader, OpenCV adaptive frame sampler, and FFmpeg audio extractor."""
from dataclasses import dataclass
import logging
from pathlib import Path
import shutil
import subprocess
import uuid
from typing import List, Optional

import cv2
import imageio_ffmpeg
from PIL import Image
import yt_dlp

from app.core.config import settings

logger = logging.getLogger("sentinelkid.video_processor")


@dataclass
class SampledFrame:
    timestamp_sec: float
    image: Image.Image


@dataclass
class ClipArtifacts:
    work_dir: Path
    video_path: Optional[Path]
    audio_path: Optional[Path]
    duration_sec: float
    download_error: Optional[str] = None


def _ensure_work_dir() -> Path:
    base = Path(settings.TEMP_CLIP_DIR).resolve()
    work_dir = base / str(uuid.uuid4())
    work_dir.mkdir(parents=True, exist_ok=True)
    return work_dir


def download_temporary_clip(video_url: str, max_duration_sec: Optional[int] = None) -> ClipArtifacts:
    """Download first N seconds at <=360p via yt-dlp into an isolated temporary folder."""
    work_dir = _ensure_work_dir()
    clip_seconds = max_duration_sec or settings.CLIP_MAX_DURATION_SECONDS
    out_template = str(work_dir / "clip.%(ext)s")

    def _range_func(info_dict, ydl):
        return [{"start_time": 0, "end_time": clip_seconds}]

    ydl_opts = {
        "format": "bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/best[height<=360][ext=mp4]/best[height<=360]/best",
        "outtmpl": out_template,
        "merge_output_format": "mp4",
        "download_ranges": _range_func,
        "force_keyframes_at_cuts": False,
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "socket_timeout": 20,
        "ffmpeg_location": imageio_ffmpeg.get_ffmpeg_exe(),
    }

    try:
        logger.info("Downloading temporary <=360p clip (max %ds) for %s", clip_seconds, video_url)
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=True)
            duration = float(info.get("duration") or 0.0) if info else 0.0

        candidates = list(work_dir.glob("clip.*"))
        video_path = next((p for p in candidates if p.suffix.lower() in {".mp4", ".webm", ".mkv"}), None)
        if not video_path or not video_path.exists():
            return ClipArtifacts(
                work_dir=work_dir,
                video_path=None,
                audio_path=None,
                duration_sec=duration,
                download_error="yt-dlp did not produce a playable temporary video file.",
            )

        logger.info("Temporary clip ready: %s (%.1f KB)", video_path.name, video_path.stat().st_size / 1024)
        return ClipArtifacts(work_dir=work_dir, video_path=video_path, audio_path=None, duration_sec=duration)
    except Exception as exc:
        logger.warning("Temporary clip download failed for %s: %s", video_url, exc)
        return ClipArtifacts(
            work_dir=work_dir,
            video_path=None,
            audio_path=None,
            duration_sec=0.0,
            download_error=str(exc),
        )


def sample_frames_opencv(
    video_path: Path,
    interval_seconds: Optional[float] = None,
    max_frames: Optional[int] = None,
    start_sec: float = 0.0,
    end_sec: Optional[float] = None,
) -> List[SampledFrame]:
    """Sample RGB PIL frames from a video using OpenCV without decoding every frame."""
    interval = max(0.5, float(interval_seconds or settings.DEFAULT_FRAME_SAMPLE_INTERVAL))
    limit = max_frames or settings.MAX_FRAMES_PER_VIDEO
    frames: List[SampledFrame] = []

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        logger.warning("OpenCV could not open video file %s", video_path)
        return frames

    try:
        fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
        total_frames = cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0.0
        clip_duration = (total_frames / fps) if fps > 0 and total_frames > 0 else float(settings.CLIP_MAX_DURATION_SECONDS)
        stop_at = min(clip_duration, end_sec) if end_sec is not None else clip_duration

        t = max(0.0, start_sec)
        while t <= stop_at and len(frames) < limit:
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000.0)
            ok, bgr = cap.read()
            if not ok or bgr is None:
                break
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(rgb)
            frames.append(SampledFrame(timestamp_sec=round(t, 2), image=pil_img))
            t += interval
    finally:
        cap.release()

    logger.info("Sampled %d OpenCV frames (interval=%.1fs, range=%.1f-%.1fs)", len(frames), interval, start_sec, end_sec or -1)
    return frames


def extract_audio_ffmpeg(video_path: Path, work_dir: Path) -> Optional[Path]:
    """Extract 16kHz mono WAV audio using FFmpeg bundled via imageio-ffmpeg."""
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    audio_path = work_dir / "audio_16k.wav"
    cmd = [
        ffmpeg_exe,
        "-y",
        "-i",
        str(video_path),
        "-vn",
        "-acodec",
        "pcm_s16le",
        "-ar",
        "16000",
        "-ac",
        "1",
        str(audio_path),
    ]
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=45, check=False)
        if proc.returncode != 0 or not audio_path.exists() or audio_path.stat().st_size < 1000:
            logger.info("No usable audio track extracted (code=%s)", proc.returncode)
            return None
        logger.info("Extracted WAV audio: %s (%.1f KB)", audio_path.name, audio_path.stat().st_size / 1024)
        return audio_path
    except Exception as exc:
        logger.warning("FFmpeg audio extraction failed: %s", exc)
        return None


def cleanup_clip_artifacts(work_dir: Optional[Path]) -> None:
    """Immediately delete temporary video/audio clips according to zero-retention policy."""
    if work_dir and work_dir.exists():
        try:
            shutil.rmtree(work_dir, ignore_errors=True)
            logger.info("Deleted temporary clip directory %s (retention=0s)", work_dir.name)
        except Exception as exc:
            logger.warning("Failed to delete temp directory %s: %s", work_dir, exc)
