

from detoxify import Detoxify

text = """
Paste the transcript from your Whisper output here.
"""

model = Detoxify("original")
results = model.predict(text)

print("Toxicity scores:")
for category, score in results.items():
    print(f"{category}: {float(score):.4f}")
