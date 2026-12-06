from pathlib import Path
import pandas as pd

dataset_dir = Path("datasets/ADIMA")
output_dir = Path("test_clips/ADIMA_samples")
output_dir.mkdir(parents=True, exist_ok=True)

files = sorted(dataset_dir.rglob("*.parquet"))
df = pd.read_parquet(files[0])

count = 0

for _, row in df.iterrows():
    audio = row["path_to_audio"]

    if isinstance(audio, dict) and audio.get("bytes"):
        filename = Path(audio.get("path") or f"sample_{count}.wav").name
        (output_dir / filename).write_bytes(audio["bytes"])

        print(
            f"{filename} | Abuse: {row['abuse']} | "
            f"Language: {row['language']}"
        )
        count += 1

    if count >= 5:
        break

print(f"\nExtracted {count} audio files to: {output_dir}")
