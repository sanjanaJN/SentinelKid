
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from faster_whisper import WhisperModel
from detoxify import Detoxify


def extract_audio(video_path: Path, wav_path: Path):
    """Extract mono, 16 kHz audio from a video using FFmpeg."""
    command = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-c:a", "pcm_s16le",
        str(wav_path),
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError(
            "FFmpeg could not extract audio.\n" + result.stderr[-2000:]
        )


def transcribe_audio(wav_path: Path, whisper_model):
    """Detect spoken language and return timestamped transcript segments."""
    segments, info = whisper_model.transcribe(
        str(wav_path),
        word_timestamps=True,
    )

    transcript_segments = []

    for segment in segments:
        transcript_segments.append({
            "start": round(segment.start, 2),
            "end": round(segment.end, 2),
            "text": segment.text.strip(),
        })

    transcript = " ".join(
        item["text"] for item in transcript_segments
    )

    return info.language, transcript, transcript_segments


def score_toxicity(transcript: str, toxicity_model):
    """Score the transcript. This is not a multilingual abuse guarantee."""
    if not transcript.strip():
        return {
            "scores": {},
            "flagged": False,
            "reason": "No speech transcript was detected.",
        }

    scores = toxicity_model.predict(transcript)
    scores = {key: float(value) for key, value in scores.items()}

    # Preliminary English-oriented threshold, not a validated
    # threshold for Bengali, Bhojpuri, or Gujarati.
    toxicity = scores.get("toxicity", 0.0)

    return {
        "scores": scores,
        "flagged": toxicity >= 0.5,
        "reason": (
            "Potentially toxic speech flagged by the model."
            if toxicity >= 0.5
            else "No toxicity flag at the configured threshold."
        ),
    }


def run_pipeline(video_file: str):
    video_path = Path(video_file).resolve()

    if not video_path.is_file():
        raise FileNotFoundError(f"Video not found: {video_path}")

    print("Loading speech and toxicity models...")
    whisper_model = WhisperModel("base", compute_type="int8")
    toxicity_model = Detoxify("original")

    with tempfile.TemporaryDirectory() as temp_dir:
        wav_path = Path(temp_dir) / "audio.wav"

        print("Extracting audio...")
        extract_audio(video_path, wav_path)

        print("Detecting language and transcribing...")
        language, transcript, segments = transcribe_audio(
            wav_path, whisper_model
        )

    print("Scoring transcript...")
    abuse_result = score_toxicity(transcript, toxicity_model)

    result = {
        "video": str(video_path),
        "detected_language": language,
        "transcript": transcript,
        "segments": segments,
        "toxicity": abuse_result,
        "warning": (
            "Detoxify is primarily English-focused. Results for "
            "Bengali, Bhojpuri, and Gujarati may be unreliable."
        ),
    }

    output_dir = Path("outputs")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{video_path.stem}_analysis.json"
    output_path.write_text(
        json.dumps(result, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\n--- AUDIO AI RESULTS ---")
    print("Detected language:", language)
    print("Transcript:", transcript or "(No speech detected)")
    print("Potential toxicity flagged:", abuse_result["flagged"])
    print("Toxicity scores:", abuse_result["scores"])
    print("Saved results to:", output_path.resolve())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="SentinelKid video audio analysis pipeline"
    )
    parser.add_argument("video", help="Path to an input video file")
    args = parser.parse_args()

    try:
        run_pipeline(args.video)
    except Exception as exc:
        raise SystemExit(f"Pipeline failed: {exc}")