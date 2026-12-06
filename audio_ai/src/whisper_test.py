from pathlib import Path
from faster_whisper import WhisperModel

model = WhisperModel("base", compute_type="int8")
audio_dir = Path("test_clips/ADIMA_samples")

for audio_path in sorted(audio_dir.glob("*.wav")):
    print(f"\n--- {audio_path.name} ---")
  
    segments, info = model.transcribe(
        str(audio_path),
        word_timestamps=True
    )

    print("Detected language:", info.language)
    for segment in segments:
      print(f"[{segment.start:.2f}s - {segment.end:.2f}s] {segment.text}")
