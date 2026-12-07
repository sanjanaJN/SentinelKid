"""Smart multi-signal risk engine with configurable thresholds and age-based filtering."""
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from app.core.config import settings


CATEGORY_WEIGHTS: Dict[str, float] = {
    "adult_nsfw": 1.25,
    "blood_graphic": 1.25,
    "weapons_violence": 1.15,
    "threatening_language": 1.15,
    "physical_violence": 1.05,
    "disturbing_visuals": 1.00,
    "dangerous_age_inappropriate": 0.95,
    "abusive_language": 0.90,
    "age_inappropriate_speech": 0.85,
}

AGE_GROUP_PROFILES: Dict[str, Dict[str, Any]] = {
    "under_7": {
        "label": "Under 7",
        "multiplier": 1.35,
        "guidance": "Strict protection for early childhood; avoid all violence, profanity, and scary imagery.",
    },
    "7_10": {
        "label": "7-10",
        "multiplier": 1.20,
        "guidance": "High protection for primary school age; pause intense conflict, weapons, and strong language.",
    },
    "11_13": {
        "label": "11-13",
        "multiplier": 1.05,
        "guidance": "Balanced pre-teen filtering; flag graphic harm, threats, and explicit adult content.",
    },
    "14_16": {
        "label": "14-16",
        "multiplier": 0.92,
        "guidance": "Teen filtering; allow mild action context while blocking graphic violence, hate, and NSFW.",
    },
    "17_plus": {
        "label": "17+",
        "multiplier": 0.78,
        "guidance": "Older teen filtering; focus alerts on extreme violence, threats, and explicit adult material.",
    },
}

SENSITIVITY_OFFSETS: Dict[str, float] = {
    "strict": 12.0,
    "high": 6.0,
    "medium": 0.0,
    "low": -8.0,
}


@dataclass
class RiskThresholds:
    low_min: float = 28.0
    high_min: float = 50.0
    critical_min: float = 72.0
    extreme_min: float = 88.0
    min_confidence_to_block: float = 0.52


@dataclass
class SignalEvidence:
    modality: str  # "visual" or "audio"
    category: str
    confidence: float  # 0.0 - 1.0
    raw_score: float  # 0.0 - 100.0
    verified: bool = True
    summary: str = ""
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RiskAssessment:
    category: str
    confidence: float
    risk_score: float
    severity: str  # NONE, LOW, HIGH, CRITICAL, EXTREME
    visual_score: float
    audio_score: float
    explanation: str
    recommended_action: str
    should_pause: bool
    should_block: bool
    should_notify: bool
    priority: str  # normal, high, emergency
    age_group: str
    model_details: Dict[str, Any] = field(default_factory=dict)


def _recommend_action(severity: str, age_group: str) -> str:
    age_label = AGE_GROUP_PROFILES.get(age_group, {}).get("label", age_group)
    if severity == "EXTREME":
        return f"Block immediately and notify parent with emergency priority (age group {age_label})."
    if severity == "CRITICAL":
        return f"Pause and block playback until a parent reviews the clip details (age group {age_label})."
    if severity == "HIGH":
        return f"Pause playback if auto-block is enabled and alert parent for review (age group {age_label})."
    if severity == "LOW":
        return f"Log activity for parent awareness; keep playback running unless strict blocking is enabled."
    return "Allow normal playback; no harmful visual or spoken patterns exceeded thresholds."


def evaluate_risk(
    visual_signals: List[SignalEvidence],
    audio_signals: List[SignalEvidence],
    age_group: str = "7_10",
    sensitivity: str = "high",
    restricted_categories: Optional[List[str]] = None,
    allowed_categories: Optional[List[str]] = None,
    auto_block_high: bool = True,
    auto_block_low: bool = False,
    notify_on_low: bool = False,
    notify_on_high: bool = True,
    notify_on_critical: bool = True,
    notify_on_extreme: bool = True,
    thresholds: Optional[RiskThresholds] = None,
) -> RiskAssessment:
    cfg = thresholds or RiskThresholds()
    restricted = set(restricted_categories or [])
    allowed = set(allowed_categories or [])
    age_profile = AGE_GROUP_PROFILES.get(age_group, AGE_GROUP_PROFILES["7_10"])
    age_mult = age_profile["multiplier"]
    sens_offset = SENSITIVITY_OFFSETS.get(sensitivity, 0.0)

    all_signals = [s for s in (visual_signals + audio_signals) if s.confidence > 0.05]
    if not all_signals:
        return RiskAssessment(
            category="safe_content",
            confidence=0.90,
            risk_score=0.0,
            severity="NONE",
            visual_score=0.0,
            audio_score=0.0,
            explanation="Visual frame screening and spoken audio checks did not identify concerning content.",
            recommended_action=_recommend_action("NONE", age_group),
            should_pause=False,
            should_block=False,
            should_notify=False,
            priority="normal",
            age_group=age_group,
            model_details={"signals_evaluated": 0},
        )

    def weighted_signal_score(sig: SignalEvidence) -> float:
        cat_weight = CATEGORY_WEIGHTS.get(sig.category, 1.0)
        policy_mult = 1.15 if sig.category in restricted else (0.70 if sig.category in allowed else 1.0)
        # Never treat low/unverified confidence as certainty
        verification_mult = 1.0 if sig.verified else 0.72
        base = sig.raw_score * cat_weight * policy_mult * verification_mult
        return min(100.0, base)

    visual_scored = [(s, weighted_signal_score(s)) for s in visual_signals if s.confidence > 0.05]
    audio_scored = [(s, weighted_signal_score(s)) for s in audio_signals if s.confidence > 0.05]

    best_visual = max(visual_scored, key=lambda x: x[1], default=(None, 0.0))
    best_audio = max(audio_scored, key=lambda x: x[1], default=(None, 0.0))

    visual_score = round(best_visual[1], 1)
    audio_score = round(best_audio[1], 1)

    # Combine primary modality + secondary modality contribution + corroboration
    if visual_score >= audio_score:
        primary_sig, primary_val = best_visual
        secondary_val = audio_score
    else:
        primary_sig, primary_val = best_audio
        secondary_val = visual_score

    corroboration_bonus = 10.0 if (visual_score >= 30.0 and audio_score >= 30.0) else 0.0
    combined_raw = primary_val + (secondary_val * 0.28) + corroboration_bonus
    adjusted_score = (combined_raw * age_mult) + sens_offset
    final_score = round(max(0.0, min(100.0, adjusted_score)), 1)

    confidence = round(min(0.99, max(0.05, primary_sig.confidence if primary_sig else 0.1)), 3)
    primary_category = primary_sig.category if primary_sig else "safe_content"

    # Determine severity using configurable thresholds + uncertainty guard
    if final_score >= cfg.extreme_min and confidence >= cfg.min_confidence_to_block:
        severity = "EXTREME"
    elif final_score >= cfg.critical_min and confidence >= cfg.min_confidence_to_block:
        severity = "CRITICAL"
    elif final_score >= cfg.high_min:
        # Downgrade to LOW if confidence is still in the uncertain band and unverified
        if confidence < settings.CONFIDENCE_UNCERTAIN_LOW and primary_sig and not primary_sig.verified:
            severity = "LOW"
        else:
            severity = "HIGH"
    elif final_score >= cfg.low_min:
        severity = "LOW"
    else:
        severity = "NONE"

    # Decide pause/block/notify from severity + parental policy
    if severity in {"CRITICAL", "EXTREME"}:
        should_pause = True
        should_block = True
        should_notify = notify_on_extreme if severity == "EXTREME" else notify_on_critical
        priority = "emergency"
    elif severity == "HIGH":
        should_pause = auto_block_high
        should_block = auto_block_high
        should_notify = notify_on_high
        priority = "high"
    elif severity == "LOW":
        should_pause = auto_block_low
        should_block = auto_block_low
        should_notify = notify_on_low
        priority = "normal"
    else:
        should_pause = False
        should_block = False
        should_notify = False
        priority = "normal"

    # Build explainable natural-language summary
    parts: List[str] = []
    if best_visual[0] and visual_score >= 20.0:
        parts.append(best_visual[0].summary or f"Visual screening detected {best_visual[0].category.replace('_', ' ')}.")
    if best_audio[0] and audio_score >= 20.0:
        parts.append(best_audio[0].summary or f"Audio screening detected {best_audio[0].category.replace('_', ' ')}.")
    if not parts:
        parts.append("Low-confidence patterns observed below intervention thresholds.")
    parts.append(
        f"Overall risk score {final_score}/100 for age group {age_profile['label']} (sensitivity: {sensitivity})."
    )

    return RiskAssessment(
        category=primary_category,
        confidence=confidence,
        risk_score=final_score,
        severity=severity,
        visual_score=visual_score,
        audio_score=audio_score,
        explanation=" ".join(parts),
        recommended_action=_recommend_action(severity, age_group),
        should_pause=should_pause,
        should_block=should_block,
        should_notify=should_notify,
        priority=priority,
        age_group=age_group,
        model_details={
            "visual_signals": [s.details for s in visual_signals],
            "audio_signals": [s.details for s in audio_signals],
            "corroboration_bonus": corroboration_bonus,
            "age_multiplier": age_mult,
            "sensitivity_offset": sens_offset,
        },
    )
