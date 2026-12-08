"""Audio extraction transcription (Whisper tiny) and lightweight real NLP abusive/threatening language detection."""
import gc
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import wave

from faster_whisper import WhisperModel
import numpy as np
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from app.core.config import settings
from app.services.risk_engine import SignalEvidence

logger = logging.getLogger("sentinelkid.audio_detector")

AUDIO_HYPOTHESES = [
    ("abusive_language", "This text contains profanity, insults, slurs, or abusive language."),
    ("threatening_language", "This text contains a violent threat or intent to hurt someone."),
    ("age_inappropriate_speech", "This text discusses explicit sexual content, drugs, or adult topics."),
]

AUDIO_EXPLANATIONS = {
    "abusive_language": "Abusive or toxic spoken language detected in transcribed video speech.",
    "threatening_language": "Threatening or violent spoken intent detected in transcribed audio.",
    "age_inappropriate_speech": "Age-inappropriate spoken topics identified in transcribed audio.",
}


class AudioDetector:
    def __init__(self) -> None:
        self._whisper: Optional[WhisperModel] = None
        self._nlp_tokenizer = None
        self._nlp_model = None

    def _load_whisper(self) -> WhisperModel:
        if self._whisper is None:
            logger.info("Loading faster-whisper model '%s' (CPU int8)...", settings.WHISPER_MODEL_SIZE)
            try:
                self._whisper = WhisperModel(settings.WHISPER_MODEL_SIZE, device="cpu", compute_type="int8", local_files_only=True)
            except Exception:
                self._whisper = WhisperModel(settings.WHISPER_MODEL_SIZE, device="cpu", compute_type="int8")
        return self._whisper

    def _unload_whisper(self) -> None:
        if settings.AI_UNLOAD_BETWEEN_STAGES and self._whisper is not None:
            del self._whisper
            self._whisper = None
            gc.collect()

    def _load_nlp(self):
        if self._nlp_model is None:
            logger.info("Loading compact NLI speech classifier %s...", settings.TOXIC_TEXT_MODEL_ID)
            try:
                self._nlp_tokenizer = AutoTokenizer.from_pretrained(settings.TOXIC_TEXT_MODEL_ID, local_files_only=True)
                self._nlp_model = AutoModelForSequenceClassification.from_pretrained(settings.TOXIC_TEXT_MODEL_ID, local_files_only=True)
            except Exception:
                self._nlp_tokenizer = AutoTokenizer.from_pretrained(settings.TOXIC_TEXT_MODEL_ID)
                self._nlp_model = AutoModelForSequenceClassification.from_pretrained(settings.TOXIC_TEXT_MODEL_ID)
            self._nlp_model.eval()
        return self._nlp_model, self._nlp_tokenizer

    def _unload_nlp(self) -> None:
        if settings.AI_UNLOAD_BETWEEN_STAGES and self._nlp_model is not None:
            del self._nlp_model
            del self._nlp_tokenizer
            self._nlp_model = None
            self._nlp_tokenizer = None
            gc.collect()

    def transcribe_audio(self, audio_path: Path) -> List[Dict]:
        with wave.open(str(audio_path), "rb") as wf:
            raw_frames = wf.readframes(wf.getnframes())
        audio_np = np.frombuffer(raw_frames, dtype=np.int16).astype(np.float32) / 32768.0
        if audio_np.size == 0:
            return []

        whisper = self._load_whisper()
        try:
            segments, _info = whisper.transcribe(audio_np, beam_size=1, vad_filter=True)
            items = [
                {"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()}
                for s in segments
                if s.text and s.text.strip()
            ]
            logger.info("Whisper transcribed %d spoken segments", len(items))
            return items
        finally:
            self._unload_whisper()

    def analyze_transcript(self, segments: List[Dict]) -> Tuple[List[SignalEvidence], Dict]:
        """Classify spoken segments via compact NLI entailment across abusive, threatening, and adult speech."""
        total_chars = sum(len(s.get("text", "")) for s in segments) if segments else 0
        if not segments or total_chars < 10:
            return [], {"segments_count": len(segments or []), "transcript_chars": total_chars, "skipped": "insufficient_speech"}

        chunks: List[str] = []
        for i in range(0, len(segments), 2):
            chunk = " ".join(s["text"] for s in segments[i : i + 2]).strip()
            if chunk:
                chunks.append(chunk[:400])

        model, tokenizer = self._load_nlp()
        peak_probs: Dict[str, float] = {cat: 0.0 for cat, _ in AUDIO_HYPOTHESES}
        hit_counts: Dict[str, int] = {cat: 0 for cat, _ in AUDIO_HYPOTHESES}

        try:
            id2label = model.config.id2label
            entail_idx = next((i for i, l in id2label.items() if "entail" in l.lower() and "not" not in l.lower()), 0)
            not_entail_idx = next((i for i, l in id2label.items() if "not" in l.lower() or "contra" in l.lower()), 1)

            for text in chunks:
                for cat, hypothesis in AUDIO_HYPOTHESES:
                    inputs = tokenizer(text, hypothesis, return_tensors="pt", truncation=True, max_length=256)
                    with torch.no_grad():
                        logits = model(**inputs).logits[0]
                        if logits.shape[0] >= 2:
                            probs = torch.softmax(logits[[not_entail_idx, entail_idx]], dim=-1)
                            entail_prob = float(probs[1].item())
                        else:
                            entail_prob = float(torch.sigmoid(logits[0]).item())
                    if entail_prob > peak_probs[cat]:
                        peak_probs[cat] = entail_prob
                    if entail_prob >= 0.60:
                        hit_counts[cat] += 1
        finally:
            self._unload_nlp()

        signals: List[SignalEvidence] = []
        for cat, prob in peak_probs.items():
            if prob >= 0.58:
                verified = hit_counts[cat] >= 1 and prob >= 0.68
                signals.append(
                    SignalEvidence(
                        modality="audio",
                        category=cat,
                        confidence=round(prob, 3),
                        raw_score=round(min(100.0, prob * 95.0), 1),
                        verified=verified,
                        summary=AUDIO_EXPLANATIONS[cat],
                        details={
                            "model": settings.TOXIC_TEXT_MODEL_ID,
                            "entailment_prob": round(prob, 3),
                            "confirming_chunks": hit_counts[cat],
                        },
                    )
                )

        meta = {
            "segments_count": len(segments),
            "transcript_chars": sum(len(s["text"]) for s in segments),
            "whisper_model": settings.WHISPER_MODEL_SIZE,
            "nlp_model": settings.TOXIC_TEXT_MODEL_ID,
        }
        logger.info("Audio NLP analysis complete: segments=%d signals=%d", len(segments), len(signals))
        return signals, meta

    def analyze_audio_file(self, audio_path: Optional[Path]) -> Tuple[List[SignalEvidence], Dict]:
        if not audio_path or not audio_path.exists():
            return [], {"segments_count": 0, "skipped": "no_audio_track"}
        segments = self.transcribe_audio(audio_path)
        return self.analyze_transcript(segments)


audio_detector = AudioDetector()
