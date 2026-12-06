
import json
from pathlib import Path
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix

SAMPLES_DIR = Path("test_clips/ADIMA_samples")
OUTPUT_DIR = Path("outputs")
THRESHOLD = 0.5

rows = []

for audio_file in sorted(SAMPLES_DIR.glob("*.wav")):
    result_file = OUTPUT_DIR / f"{audio_file.stem}_analysis.json"

    if not result_file.exists():
        print(f"Skipping {audio_file.name}: run it through main.py first.")
        continue

    with open(result_file, encoding="utf-8") as f:
        result = json.load(f)

    # Actual labels from the ADIMA sample names
    actual = 0 if audio_file.stem == "Abuse_3" else 1

    score = result["toxicity"]["scores"].get("toxicity", 0.0)
    predicted = int(score >= THRESHOLD)

    rows.append({
        "filename": audio_file.name,
        "language": result["detected_language"],
        "actual_label": actual,
        "toxicity_score": score,
        "predicted_abusive": predicted,
        "correct": actual == predicted
    })

if not rows:
    print("No results found. Run main.py on the five ADIMA samples first.")
else:
    df = pd.DataFrame(rows)
    OUTPUT_DIR.mkdir(exist_ok=True)
    df.to_csv(OUTPUT_DIR / "adima_evaluation.csv", index=False)

    print("\n--- ADIMA EVALUATION ---")
    print(df.to_string(index=False))
    print("\nConfusion matrix:")
    print(confusion_matrix(df["actual_label"],
                           df["predicted_abusive"], labels=[0, 1]))
    print("\nClassification report:")
    print(classification_report(
        df["actual_label"],
        df["predicted_abusive"],
        labels=[0, 1],
        target_names=["Non-abusive", "Abusive"],
        zero_division=0
    ))
    print("Saved: outputs/adima_evaluation.csv")