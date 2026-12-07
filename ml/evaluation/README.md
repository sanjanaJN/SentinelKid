# Offline Model Evaluation

Parent incident verdicts (`correct`, `false_positive`, `needs_review`) are stored in the `feedback` database table via `POST /api/alerts/{alert_id}/feedback`.
SentinelKid intentionally **never auto-retrains models** from unverified parent feedback; stored labels are used solely for offline threshold calibration and accuracy evaluation.
