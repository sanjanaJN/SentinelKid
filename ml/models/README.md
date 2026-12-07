# SentinelKid ML Models

The AI pipeline uses three real pre-trained model stages on CPU:
1. **CLIP ViT-B/32** (`openai/clip-vit-base-patch32`): Semantic visual screening across 6 risk categories vs safe contrast prompts.
2. **NSFW Image Classifier** (`Falconsai/nsfw_image_detection`): Specialized NSFW frame classification.
3. **Whisper Tiny** (`faster-whisper` `tiny`, CPU `int8`): Speech-to-text transcription of extracted 16kHz mono audio.
4. **Compact NLI Speech Classifier** (`MoritzLaurer/xtremedistil-l6-h256-zeroshot-v1.1-all-33`, ~51 MB): Classifies abusive, threatening, and age-inappropriate spoken segments without exceeding tight local C: disk limits.

## Hardware & Memory Management
- On this laptop, `C:` had under 1 GB free and ~1.1 GB free physical RAM during testing, so `AI_UNLOAD_BETWEEN_STAGES=true` unloads each model after its stage completes and uses the 51 MB XtremeDistil NLI model instead of two 268 MB DistilBERT models.
- If you move Hugging Face cache to a drive with more space (e.g., `set HF_HOME=D:\hf_cache`), you can optionally configure larger NLP models via `TOXIC_TEXT_MODEL_ID` in `.env`.
