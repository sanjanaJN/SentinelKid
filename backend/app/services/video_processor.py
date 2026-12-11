"""Temporary video clip downloader, OpenCV adaptive frame sampler, and FFmpeg audio extractor."""
from dataclasses import dataclass
import logging
import os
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
    audio_stream_url: Optional[str] = None
    video_title: Optional[str] = None


def _get_ffmpeg_exe() -> str:
    """Return a path to an executable literally named ffmpeg.exe (yt-dlp requires that exact filename)."""
    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg

    src_exe = Path(imageio_ffmpeg.get_ffmpeg_exe())
    bin_dir = settings.resolved_temp_clip_dir / "_bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    target_name = "ffmpeg.exe" if src_exe.suffix.lower() == ".exe" else "ffmpeg"
    target_exe = bin_dir / target_name
    if not target_exe.exists() or target_exe.stat().st_size != src_exe.stat().st_size:
        shutil.copy2(src_exe, target_exe)
    bin_str = str(bin_dir)
    if bin_str not in os.environ.get("PATH", ""):
        os.environ["PATH"] = bin_str + os.pathsep + os.environ.get("PATH", "")
    return str(target_exe)


def _ensure_work_dir() -> Path:
    base = settings.resolved_temp_clip_dir
    work_dir = base / str(uuid.uuid4())
    work_dir.mkdir(parents=True, exist_ok=True)
    return work_dir


def _trim_clip_ffmpeg(ffmpeg_exe: str, src_path: Path, dst_path: Path, max_sec: int) -> Path:
    cmd = [
        ffmpeg_exe,
        "-y",
        "-i",
        str(src_path),
        "-t",
        str(max_sec),
        "-c",
        "copy",
        str(dst_path),
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=45, check=False)
    if proc.returncode == 0 and dst_path.exists() and dst_path.stat().st_size > 1000:
        return dst_path
    return src_path


def download_temporary_clip(
    video_url: str,
    max_duration_sec: Optional[int] = None,
    include_audio: bool = True,
) -> ClipArtifacts:
    """Download first N seconds at <=240p/360p video (and optional audio) into an isolated temp folder."""
    work_dir = _ensure_work_dir()
    clip_seconds = max_duration_sec or settings.CLIP_MAX_DURATION_SECONDS
    ffmpeg_exe = _get_ffmpeg_exe()

    video_opts = {
        "format": "bestvideo[height<=240][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=360][ext=mp4]+bestaudio/best[height<=360]/worst",
        "outtmpl": str(work_dir / "raw_video.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "socket_timeout": 15,
        "ffmpeg_location": ffmpeg_exe,
        "js_runtimes": {"node": {}},
    }

    try:
        logger.info("Fetching <=240p/360p stream clip (first %ds) for %s", clip_seconds, video_url)
        duration = 0.0
        video_path = None
        audio_stream_url = None
        video_title = None

        # Single yt-dlp probe gets BOTH video and audio CDN URLs; FFmpeg pulls only first clip_seconds
        with yt_dlp.YoutubeDL({**video_opts, "skip_download": True}) as ydl:
            info = ydl.extract_info(video_url, download=False)
            duration = float(info.get("duration") or 0.0) if info else 0.0
            video_title = (info.get("title") or "").strip() or None if info else None
            req_formats = info.get("requested_formats") or [] if info else []
            if req_formats:
                stream_url = req_formats[0].get("url")
                ext = req_formats[0].get("ext") or "mp4"
                if len(req_formats) > 1:
                    audio_stream_url = req_formats[1].get("url")
            else:
                stream_url = info.get("url") if info else None
                ext = (info.get("ext") or "mp4") if info else "mp4"

        if stream_url:
            fast_out = work_dir / f"clip.{ext if ext in {'mp4', 'webm', 'mkv'} else 'mp4'}"
            cmd = [
                ffmpeg_exe,
                "-y",
                "-probesize",
                "131072",
                "-analyzeduration",
                "500000",
                "-i",
                stream_url,
                "-t",
                str(clip_seconds),
                "-c",
                "copy",
                str(fast_out),
            ]
            try:
                proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=25, check=False)
                if proc.returncode == 0 and fast_out.exists() and fast_out.stat().st_size > 10_000:
                    video_path = fast_out
            except Exception as fast_exc:
                logger.info("Fast stream copy failed (%s); falling back to yt-dlp clip download", fast_exc)

        # Fallback: partial range download + local FFmpeg trim if stream URL copy timed out or failed
        if video_path is None:
            fallback_opts = {
                **video_opts,
                "format": "bestvideo[height<=240][ext=mp4]/best[height<=360]/worst",
                "download_ranges": yt_dlp.utils.download_range_func(None, [(0, clip_seconds + 2)]),
            }
            with yt_dlp.YoutubeDL(fallback_opts) as ydl_dl:
                info = ydl_dl.extract_info(video_url, download=True)
                if not duration and info:
                    duration = float(info.get("duration") or 0.0)
                if not video_title and info:
                    video_title = (info.get("title") or "").strip() or None
            v_candidates = list(work_dir.glob("raw_video.*"))
            raw_video = next((p for p in v_candidates if p.suffix.lower() in {".mp4", ".webm", ".mkv"}), None)
            if raw_video and raw_video.exists():
                trimmed_path = work_dir / f"clip{raw_video.suffix}"
                video_path = _trim_clip_ffmpeg(ffmpeg_exe, raw_video, trimmed_path, clip_seconds)
                if video_path == trimmed_path and raw_video.exists():
                    raw_video.unlink(missing_ok=True)

        if not video_path or not video_path.exists():
            return ClipArtifacts(
                work_dir=work_dir,
                video_path=None,
                audio_path=None,
                duration_sec=duration,
                download_error="yt-dlp did not produce a playable temporary video file.",
            )

        audio_path = None
        if include_audio:
            audio_path = download_temporary_audio(
                video_url,
                work_dir,
                clip_seconds,
                fallback_video=video_path,
                audio_stream_url=audio_stream_url,
            )

        logger.info(
            "Temporary clip ready: video=%s (%.1f KB) audio=%s",
            video_path.name,
            video_path.stat().st_size / 1024,
            audio_path.name if audio_path else "deferred",
        )
        return ClipArtifacts(
            work_dir=work_dir,
            video_path=video_path,
            audio_path=audio_path,
            duration_sec=duration,
            audio_stream_url=audio_stream_url,
            video_title=video_title,
        )
    except Exception as exc:
        logger.warning("Temporary clip download failed for %s: %s", video_url, exc)
        return ClipArtifacts(
            work_dir=work_dir,
            video_path=None,
            audio_path=None,
            duration_sec=0.0,
            download_error=str(exc),
        )


def download_temporary_audio(
    video_url: str,
    work_dir: Path,
    max_duration_sec: Optional[int] = None,
    fallback_video: Optional[Path] = None,
    audio_stream_url: Optional[str] = None,
) -> Optional[Path]:
    """Download and extract 16kHz mono WAV audio (using cached stream URL + FFmpeg trim first)."""
    clip_seconds = max_duration_sec or settings.CLIP_MAX_DURATION_SECONDS
    ffmpeg_exe = _get_ffmpeg_exe()

    if audio_stream_url:
        audio_out = work_dir / "audio_16k.wav"
        cmd = [
            ffmpeg_exe,
            "-y",
            "-probesize",
            "131072",
            "-analyzeduration",
            "500000",
            "-i",
            audio_stream_url,
            "-t",
            str(clip_seconds),
            "-vn",
            "-acodec",
            "pcm_s16le",
            "-ar",
            "16000",
            "-ac",
            "1",
            str(audio_out),
        ]
        try:
            proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=22, check=False)
            if proc.returncode == 0 and audio_out.exists() and audio_out.stat().st_size > 1000:
                return audio_out
        except Exception as aud_fast_exc:
            logger.info("Fast audio stream extract failed (%s); falling back to yt-dlp audio fetch", aud_fast_exc)

    audio_opts = {
        "format": "bestaudio[ext=m4a]/bestaudio/best[height<=360]",
        "outtmpl": str(work_dir / "raw_audio.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "socket_timeout": 20,
        "download_ranges": yt_dlp.utils.download_range_func(None, [(0, clip_seconds + 2)]),
        "ffmpeg_location": ffmpeg_exe,
        "js_runtimes": {"node": {}},
    }
    try:
        with yt_dlp.YoutubeDL(audio_opts) as ydl_a:
            ydl_a.extract_info(video_url, download=True)
        a_candidates = list(work_dir.glob("raw_audio.*"))
        raw_audio = next((p for p in a_candidates if p.exists() and p.stat().st_size > 500), None)
        if raw_audio:
            audio_path = extract_audio_ffmpeg(raw_audio, work_dir, max_sec=clip_seconds)
            raw_audio.unlink(missing_ok=True)
            return audio_path
    except Exception as audio_exc:
        logger.info("Separate audio fetch skipped (%s); trying video file track", audio_exc)
    if fallback_video and fallback_video.exists():
        return extract_audio_ffmpeg(fallback_video, work_dir, max_sec=clip_seconds)
    return None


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


def extract_audio_ffmpeg(video_path: Path, work_dir: Path, max_sec: Optional[int] = None) -> Optional[Path]:
    """Extract 16kHz mono WAV audio using FFmpeg bundled via imageio-ffmpeg."""
    ffmpeg_exe = _get_ffmpeg_exe()
    audio_path = work_dir / "audio_16k.wav"
    cmd = [
        ffmpeg_exe,
        "-y",
        "-i",
        str(video_path),
    ]
    if max_sec:
        cmd.extend(["-t", str(max_sec)])
    cmd.extend([
        "-vn",
        "-acodec",
        "pcm_s16le",
        "-ar",
        "16000",
        "-ac",
        "1",
        str(audio_path),
    ])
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
