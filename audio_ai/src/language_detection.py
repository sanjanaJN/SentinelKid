
from faster_whisper import WhisperModel

# Load multilingual speech recognition model
model = WhisperModel("base", device="cpu", compute_type="int8")

audio_file = input("Enter audio file path: ")

# Automatically detect the language
segments, info = model.transcribe(
    audio_file,
    beam_size=5
)

print("\nDetected language:", info.language)
print("Language probability:", round(info.language_probability, 3))

print("\nTranscription:")

for segment in segments:
    print(f"[{segment.start:.2f}s - {segment.end:.2f}s] {segment.text}")
