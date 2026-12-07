# SentinelKid REST & WebSocket API Documentation

Interactive OpenAPI documentation is available at `http://127.0.0.1:8000/docs` while the backend runs.

## Authentication Headers
- **Parent / Child JWT:** `Authorization: Bearer <jwt>`
- **Chrome Extension Device:** `X-Device-Token: <sk_dev_...>`

## Health
- `GET /` — Service metadata and links.
- `GET /api/health` — Public health status (`status`, `database_engine`, `ai_engine_enabled`, `simulation_mode_allowed`).

## Auth (`/api/auth`)
- `POST /api/auth/register` — Register parent (`consent_accepted=true` required). Rate limited (`20/minute`).
- `POST /api/auth/login` — Authenticate parent and return JWT. Rate limited (`20/minute`).
- `GET /api/auth/me` — Current parent profile.
- `POST /api/auth/child-session` — Mint child-scoped JWT for a child owned by the authenticated parent.
- `GET /api/auth/child-me` — Current child profile (requires child JWT).

## Children & Parental Settings (`/api/children`)
- `GET /api/children` — List parent's active child profiles.
- `POST /api/children` — Create child profile + age-matched `ParentalSettings`.
- `GET /api/children/{child_id}` — Fetch child details.
- `PATCH /api/children/{child_id}` — Update child profile.
- `DELETE /api/children/{child_id}` — Delete child profile.
- `GET /api/children/{child_id}/settings` — Get parental controls.
- `PUT /api/children/{child_id}/settings` — Update age group, sensitivity, restricted categories, screen-time limits, notification & auto-block settings.

## Devices & Heartbeats (`/api/devices`)
- `GET /api/devices` — List devices and live status (`online`, `limited`, `offline`, `unpaired`).
- `POST /api/devices/pairing-code` — Generate a 6-character one-time pairing code (15-minute expiry).
- `POST /api/devices/pair` — Extension exchanges one-time code for a `device_token`.
- `DELETE /api/devices/{device_id}` — Revoke/delete device.
- `POST /api/devices/heartbeat` — Extension heartbeat (`X-Device-Token`); updates `MonitoringSession`, `ScreenTime`, and returns active block status.
- `POST /api/devices/report-failure` — Extension reports monitoring disconnection or error.

## Monitoring & AI Screening (`/api/monitoring`)
- `POST /api/monitoring/video-start` — Extension reports YouTube playback; triggers background AI analysis when enabled.
- `GET /api/monitoring/decision/{video_id}` — Extension polls live analysis status and block decision.
- `POST /api/monitoring/analyze-url` — Parent runs synchronous live AI check on a YouTube URL.
- `GET /api/monitoring/activities` — List recorded `VideoActivity` rows.
- `GET /api/monitoring/health` — Full Safety Health Monitor status across backend, extension, AI, and WebSocket.
- `GET /api/monitoring/child-dashboard` — Child Dashboard aggregate payload (requires child JWT).

## Alerts, Feedback, Analytics & Reports (`/api/alerts`)
- `GET /api/alerts/overview` — Parent Dashboard metrics, service states, recent activity, and alerts.
- `GET /api/alerts` — Filterable list of `SafetyAlert` records.
- `GET /api/alerts/{alert_id}` — Full incident breakdown (`alert`, `detection`, `feedback`).
- `POST /api/alerts/{alert_id}/review` — Mark alert reviewed.
- `POST /api/alerts/{alert_id}/release` — Parent releases blocked video and notifies child extension.
- `POST /api/alerts/{alert_id}/feedback` — Submit `correct`, `false_positive`, or `needs_review` (stored for evaluation only).
- `GET /api/alerts/notifications/history` — Parent notification history.
- `POST /api/alerts/notifications/{notification_id}/read` — Mark notification read.
- `GET /api/alerts/analytics/summary` — DB-backed Recharts series + Smart Daily Safety Summary.
- `GET /api/alerts/report/pdf` — Downloadable PDF safety report (`application/pdf`).
- `POST /api/alerts/simulate` — Explicitly labelled `SIMULATION` alert generator for testing.

## WebSockets
- `WS /ws/parent?token=<parent_jwt>` — Pushes `safety_alert` and `system_notification` frames live.
- `WS /ws/device?token=<device_token>` — Pushes `apply_decision` and `video_released` frames to connected extensions.
