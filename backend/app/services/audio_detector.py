"""Audio extraction transcription (Whisper tiny) and lightweight real NLP abusive/threatening language detection."""
import gc
import logging
from pathlib import Path
import re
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

_ABUSIVE_RE = re.compile(
    r"\b(?:fuck(?:ing|ed|er|ers|s)?|motherfuck(?:er|ers|ing)?|bitch(?:es|ing)?|"
    r"asshole(?:s)?|bastard(?:s)?|cunt(?:s)?|whore(?:s)?|slut(?:s)?|bullshit|"
    r"shit(?:ting|ty)?|dickhead(?:s)?|dumbass(?:es)?|son\s+of\s+a\s+bitch|"
    r"madarchod|bhenchod|chutiya|gandu|harami)\b",
    re.IGNORECASE,
)
_THREAT_RE = re.compile(
    r"\b(?:i\s*(?:will|'ll|am\s+going\s+to|gonna)\s+(?:kill|murder|shoot|stab|beat)\s+you|"
    r"kill\s+yourself)\b",
    re.IGNORECASE,
)
_EXPLICIT_TITLE_RE = re.compile(
    r"\b(?:18\+|nsfw|porn(?:ography)?|xxx|sex\s*scene|lingerie\s+(?:haul|try[\s-]*on)|"
    r"sheer\s+transparent|micro\s+bikini|uncensored)\b",
    re.IGNORECASE,
)


def detect_explicit_title_signals(video_title: Optional[str]) -> List[SignalEvidence]:
    """Detect unambiguous explicit adult, profanity, or threat cues in authoritative video titles."""
    title = (video_title or "").strip()
    if not title:
        return []
    signals: List[SignalEvidence] = []
    if _EXPLICIT_TITLE_RE.search(title):
        signals.append(
            SignalEvidence(
                modality="audio",
                category="age_inappropriate_speech",
                confidence=0.82,
                raw_score=80.0,
                verified=True,
                summary="Explicit 18+ or adult-oriented video metadata detected.",
                details={"source": "title_explicit_check"},
            )
        )
    if _ABUSIVE_RE.search(title):
        signals.append(
            SignalEvidence(
                modality="audio",
                category="abusive_language",
                confidence=0.86,
                raw_score=84.0,
                verified=True,
                summary="Explicit profanity or abusive wording detected in video title.",
                details={"source": "title_profanity_check"},
            )
        )
    if _THREAT_RE.search(title):
        signals.append(
            SignalEvidence(
                modality="audio",
                category="threatening_language",
                confidence=0.88,
                raw_score=86.0,
                verified=True,
                summary="Explicit threatening language detected in video title.",
                details={"source": "title_threat_check"},
            )
        )
    return signals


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
        """Classify spoken segments via compact NLI entailment and explicit profanity/threat matching."""
        total_chars = sum(len(s.get("text", "")) for s in segments) if segments else 0
        if not segments or total_chars < 3:
            return [], {"segments_count": len(segments or []), "transcript_chars": total_chars, "skipped": "insufficient_speech"}

        full_text = " ".join(s.get("text", "") for s in segments).strip()
        explicit_abusive_hits = len(_ABUSIVE_RE.findall(full_text))
        explicit_threat_hits = len(_THREAT_RE.findall(full_text))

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
                    if entail_prob >= 0.52:
                        hit_counts[cat] += 1
        finally:
            self._unload_nlp()

        signals: List[SignalEvidence] = []
        for cat, prob in peak_probs.items():
            lex_hits = explicit_abusive_hits if cat == "abusive_language" else (explicit_threat_hits if cat == "threatening_language" else 0)
            if lex_hits > 0:
                boosted_prob = max(prob, min(0.96, 0.84 + (0.04 * min(3, lex_hits))))
                signals.append(
                    SignalEvidence(
                        modality="audio",
                        category=cat,
                        confidence=round(boosted_prob, 3),
                        raw_score=round(min(100.0, boosted_prob * 95.0), 1),
                        verified=True,
                        summary=AUDIO_EXPLANATIONS[cat],
                        details={
                            "model": settings.TOXIC_TEXT_MODEL_ID,
                            "entailment_prob": round(prob, 3),
                            "explicit_lexical_hits": lex_hits,
                            "confirming_chunks": max(1, hit_counts[cat]),
                        },
                    )
                )
            elif prob >= 0.50:
                verified = hit_counts[cat] >= 1 and prob >= 0.62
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
