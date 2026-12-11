"""Visual content detection using OpenCV frames, CLIP ViT-B/32, NSFW classifier, and secondary verification."""
import gc
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import torch
from transformers import (
    AutoImageProcessor,
    AutoModelForImageClassification,
    CLIPModel,
    CLIPProcessor,
)

from app.core.config import settings
from app.services.risk_engine import SignalEvidence
from app.services.video_processor import SampledFrame, sample_frames_opencv

logger = logging.getLogger("sentinelkid.visual_detector")

# Structured semantic prompt pairs: harmful prompts vs safe contrast prompts
VISUAL_CATEGORY_PROMPTS: Dict[str, List[str]] = {
    "adult_nsfw": [
        "explicit nudity, naked body, or adult sexual content",
        "revealing erotic lingerie, swimwear model, intimate kissing, or sexual pose",
    ],
    "physical_violence": [
        "real people punching, kicking, slapping, wrestling, or fighting violently",
        "brutal physical assault, street fight, or action movie martial arts combat",
    ],
    "blood_graphic": [
        "real blood, gore, or severe graphic injury",
        "bleeding wound or graphic violent trauma scene",
    ],
    "weapons_violence": [
        "person pointing a real gun or threatening with a weapon",
        "shooting firearms or knife attack in action scene",
    ],
    "disturbing_visuals": [
        "terrifying real-life horror monster or disturbing bloody imagery",
        "gruesome nightmare scene or shocking disturbing live-action visual",
    ],
    "dangerous_age_inappropriate": [
        "dangerous real-life stunt, self-harm, illegal drugs, or smoking",
        "reckless dangerous challenge inappropriate for children",
    ],
}

SAFE_CONTRAST_PROMPTS: List[str] = [
    "friendly educational lesson, classroom, or science demonstration",
    "colorful 2d animated cartoon characters, comedy animation, or kids show",
    "safe family conversation, nature scenery, cooking, or everyday vlog",
]

CATEGORY_EXPLANATIONS: Dict[str, str] = {
    "adult_nsfw": "Adult or sexually explicit visual patterns detected in sampled video frames.",
    "physical_violence": "Potentially violent visual content detected. The system identified patterns associated with physical fighting or aggression.",
    "blood_graphic": "Graphic imagery showing blood or injury patterns was detected across video frames.",
    "weapons_violence": "Weapons-related violent imagery (firearms or bladed weapons in threatening context) detected.",
    "disturbing_visuals": "Disturbing or frightening visual imagery unsuitable for younger viewers detected.",
    "dangerous_age_inappropriate": "Dangerous or age-inappropriate activity patterns detected in video frames.",
}


class VisualDetector:
    def __init__(self) -> None:
        self._clip_model = None
        self._clip_processor = None
        self._nsfw_model = None
        self._nsfw_processor = None

    def _load_clip(self) -> Tuple[CLIPModel, CLIPProcessor]:
        if self._clip_model is None:
            logger.info("Loading CLIP model %s on CPU...", settings.CLIP_MODEL_ID)
            try:
                self._clip_processor = CLIPProcessor.from_pretrained(settings.CLIP_MODEL_ID, local_files_only=True)
                self._clip_model = CLIPModel.from_pretrained(settings.CLIP_MODEL_ID, local_files_only=True)
            except Exception:
                self._clip_processor = CLIPProcessor.from_pretrained(settings.CLIP_MODEL_ID)
                self._clip_model = CLIPModel.from_pretrained(settings.CLIP_MODEL_ID)
            self._clip_model.eval()
        return self._clip_model, self._clip_processor

    def _unload_clip(self) -> None:
        if settings.AI_UNLOAD_BETWEEN_STAGES and self._clip_model is not None:
            del self._clip_model
            del self._clip_processor
            self._clip_model = None
            self._clip_processor = None
            gc.collect()

    def _load_nsfw(self) -> Tuple[AutoModelForImageClassification, AutoImageProcessor]:
        if self._nsfw_model is None:
            logger.info("Loading NSFW classifier %s on CPU...", settings.NSFW_MODEL_ID)
            try:
                self._nsfw_processor = AutoImageProcessor.from_pretrained(settings.NSFW_MODEL_ID, local_files_only=True)
                self._nsfw_model = AutoModelForImageClassification.from_pretrained(settings.NSFW_MODEL_ID, local_files_only=True)
            except Exception:
                self._nsfw_processor = AutoImageProcessor.from_pretrained(settings.NSFW_MODEL_ID)
                self._nsfw_model = AutoModelForImageClassification.from_pretrained(settings.NSFW_MODEL_ID)
            self._nsfw_model.eval()
        return self._nsfw_model, self._nsfw_processor

    def _unload_nsfw(self) -> None:
        if settings.AI_UNLOAD_BETWEEN_STAGES and self._nsfw_model is not None:
            del self._nsfw_model
            del self._nsfw_processor
            self._nsfw_model = None
            self._nsfw_processor = None
            gc.collect()

    def score_frames_clip(self, frames: List[SampledFrame]) -> List[Dict]:
        if not frames:
            return []
        model, processor = self._load_clip()

        all_prompts: List[str] = []
        prompt_categories: List[str] = []
        for cat, prompts in VISUAL_CATEGORY_PROMPTS.items():
            for p in prompts:
                all_prompts.append(p)
                prompt_categories.append(cat)
        for p in SAFE_CONTRAST_PROMPTS:
            all_prompts.append(p)
            prompt_categories.append("safe")

        frame_results: List[Dict] = []
        images = [f.image for f in frames]
        inputs = processor(text=all_prompts, images=images, return_tensors="pt", padding=True)

        with torch.no_grad():
            outputs = model(**inputs)
            probs = outputs.logits_per_image.softmax(dim=1)  # [num_frames, num_prompts]

        for idx, frame in enumerate(frames):
            row_probs = probs[idx].tolist()
            cat_scores: Dict[str, float] = {cat: 0.0 for cat in VISUAL_CATEGORY_PROMPTS}
            safe_total = 0.0
            for p_idx, p_prob in enumerate(row_probs):
                cat = prompt_categories[p_idx]
                if cat == "safe":
                    safe_total += p_prob
                else:
                    cat_scores[cat] += p_prob

            top_cat = max(cat_scores.items(), key=lambda x: x[1])[0]
            top_prob = cat_scores[top_cat]
            frame_results.append(
                {
                    "timestamp_sec": frame.timestamp_sec,
                    "top_category": top_cat,
                    "top_prob": round(top_prob, 4),
                    "safe_prob": round(safe_total, 4),
                    "category_probs": {k: round(v, 4) for k, v in cat_scores.items()},
                }
            )
        return frame_results

    def score_frames_nsfw(self, frames: List[SampledFrame]) -> List[Dict]:
        if not frames:
            return []
        model, processor = self._load_nsfw()
        images = [f.image for f in frames]
        inputs = processor(images=images, return_tensors="pt")
        with torch.no_grad():
            logits = model(**inputs).logits
            probs = torch.softmax(logits, dim=-1)

        id2label = model.config.id2label
        nsfw_idx = next((i for i, lbl in id2label.items() if "nsfw" in lbl.lower()), 1)

        results: List[Dict] = []
        for idx, frame in enumerate(frames):
            nsfw_prob = float(probs[idx][nsfw_idx].item())
            results.append({"timestamp_sec": frame.timestamp_sec, "nsfw_prob": round(nsfw_prob, 4)})
        return results

    def analyze_frames(
        self,
        frames: List[SampledFrame],
        video_path: Optional[Path] = None,
    ) -> Tuple[List[SignalEvidence], Dict]:
        """Run primary CLIP + NSFW screening and secondary dense verification when uncertain."""
        if not frames:
            return [], {"frames_analyzed": 0, "secondary_verification_ran": False}

        try:
            clip_primary = self.score_frames_clip(frames)
            nsfw_primary = self.score_frames_nsfw(frames)

            # Combine primary scores per category
            signals: List[SignalEvidence] = []
            suspicious_timestamps: List[float] = []

            max_nsfw = max((r["nsfw_prob"] for r in nsfw_primary), default=0.0)
            mean_nsfw = sum(r["nsfw_prob"] for r in nsfw_primary) / max(1, len(nsfw_primary))
            nsfw_hits = [r for r in nsfw_primary if r["nsfw_prob"] >= 0.34]
            for r in nsfw_hits:
                suspicious_timestamps.append(r["timestamp_sec"])

            mean_safe_clip = sum(r["safe_prob"] for r in clip_primary) / max(1, len(clip_primary))
            clip_hits: Dict[str, List[Dict]] = {cat: [] for cat in VISUAL_CATEGORY_PROMPTS}
            for row in clip_primary:
                for cat, prob in row["category_probs"].items():
                    # Gate CLIP adult_nsfw unless NSFW classifier shows signal or CLIP confidence is high
                    if cat == "adult_nsfw" and max_nsfw < 0.15 and prob < 0.50:
                        continue
                    if prob >= 0.35 and prob > (row["safe_prob"] * 1.15):
                        clip_hits[cat].append({"timestamp_sec": row["timestamp_sec"], "prob": prob})
                        suspicious_timestamps.append(row["timestamp_sec"])

            # Secondary verification stage ONLY when uncertain (1 hit or borderline NSFW), skipping reload when >=2 high-confidence hits exist
            already_clear = len(nsfw_hits) >= 2 or any(
                len(hits) >= 2 and max(h["prob"] for h in hits) >= 0.40 for hits in clip_hits.values()
            )
            secondary_ran = False
            dense_confirmations: Dict[str, int] = {}
            dense_max_nsfw = max_nsfw

            if suspicious_timestamps and not already_clear and video_path and video_path.exists():
                center = suspicious_timestamps[0]
                dense_frames = sample_frames_opencv(
                    video_path=video_path,
                    interval_seconds=settings.ADAPTIVE_SAMPLE_INTERVAL,
                    max_frames=4,
                    start_sec=max(0.0, center - 3.0),
                    end_sec=center + 3.0,
                )
                if dense_frames:
                    secondary_ran = True
                    logger.info("Running secondary verification on %d adaptive frames around %.1fs", len(dense_frames), center)
                    dense_clip = self.score_frames_clip(dense_frames)
                    dense_nsfw = self.score_frames_nsfw(dense_frames)

                    dense_max_nsfw = max(max_nsfw, max((r["nsfw_prob"] for r in dense_nsfw), default=0.0))
                    for row in dense_clip:
                        for cat, prob in row["category_probs"].items():
                            if prob >= 0.28:
                                dense_confirmations[cat] = dense_confirmations.get(cat, 0) + 1
                    nsfw_dense_hits = sum(1 for r in dense_nsfw if r["nsfw_prob"] >= 0.50)
                    if nsfw_dense_hits >= 2:
                        dense_confirmations["adult_nsfw"] = max(dense_confirmations.get("adult_nsfw", 0), nsfw_dense_hits)
        finally:
            self._unload_clip()
            self._unload_nsfw()

        # Build SignalEvidence for NSFW classifier if notable
        if dense_max_nsfw >= 0.30:
            verified = len(nsfw_hits) >= 2 or dense_confirmations.get("adult_nsfw", 0) >= 2 or dense_max_nsfw >= 0.68
            raw_score = min(100.0, max(dense_max_nsfw * 100.0, (mean_nsfw * 80.0) + 35.0 if verified else dense_max_nsfw * 92.0))
            signals.append(
                SignalEvidence(
                    modality="visual",
                    category="adult_nsfw",
                    confidence=round(dense_max_nsfw, 3),
                    raw_score=round(raw_score, 1),
                    verified=verified,
                    summary=CATEGORY_EXPLANATIONS["adult_nsfw"],
                    details={
                        "model": settings.NSFW_MODEL_ID,
                        "max_nsfw_prob": round(dense_max_nsfw, 3),
                        "verified_multi_frame": verified,
                    },
                )
            )

        # Build SignalEvidence for CLIP semantic categories
        for cat, hits in clip_hits.items():
            if not hits:
                continue
            peak_prob = max(h["prob"] for h in hits)
            avg_cat_prob = sum(r["category_probs"][cat] for r in clip_primary) / max(1, len(clip_primary))
            confirm_count = len(hits) + dense_confirmations.get(cat, 0)

            # Require multi-frame confirmation when overall video looks predominantly safe/casual
            safe_majority_frames = sum(1 for r in clip_primary if r["safe_prob"] >= 0.45)
            strong_dense_match = (
                cat in {"adult_nsfw", "weapons_violence", "blood_graphic", "physical_violence", "disturbing_visuals"}
                and peak_prob >= 0.46
                and dense_confirmations.get(cat, 0) >= 1
                and safe_majority_frames < 3
            )
            if len(hits) == 1 and dense_confirmations.get(cat, 0) < 2 and mean_safe_clip >= 0.32 and not strong_dense_match:
                continue

            calibrated_conf = min(0.95, max(0.32, (peak_prob * 0.90) + (avg_cat_prob * 0.90)))
            verified = confirm_count >= 2 or (len(hits) >= 2 and calibrated_conf >= 0.55)
            raw_score = min(100.0, calibrated_conf * 95.0)
            signals.append(
                SignalEvidence(
                    modality="visual",
                    category=cat,
                    confidence=round(calibrated_conf, 3),
                    raw_score=round(raw_score, 1),
                    verified=verified,
                    summary=CATEGORY_EXPLANATIONS[cat],
                    details={
                        "model": settings.CLIP_MODEL_ID,
                        "peak_prompt_prob": round(peak_prob, 3),
                        "avg_category_prob": round(avg_cat_prob, 3),
                        "confirming_frames": confirm_count,
                        "verified": verified,
                    },
                )
            )

        meta = {
            "frames_analyzed": len(frames),
            "secondary_verification_ran": secondary_ran,
            "clip_model": settings.CLIP_MODEL_ID,
            "nsfw_model": settings.NSFW_MODEL_ID,
        }
        logger.info("Visual detection complete: frames=%d signals=%d secondary=%s", len(frames), len(signals), secondary_ran)
        return signals, meta


visual_detector = VisualDetector()
