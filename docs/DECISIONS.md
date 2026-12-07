# SentinelKid Architectural & Design Decisions

Notes documenting engineering and design choices not explicitly pinned down in `docs/MASTER_SPEC.md`.

---

## 1. Environment & Database Selection
- **Decision**: Support PostgreSQL via `DATABASE_URL` when available, with automatic fallback to local SQLite (`sqlite:///./sentinelkid.db`) through `.env` configuration.
- **Why**: Local laptops without a running PostgreSQL server can run and test immediately with SQLite, while Render/production uses PostgreSQL without code changes. We log the active database engine clearly on backend startup and surface it in `/api/health`.

## 2. Authentication & Child Dashboard Access
- **Decision**: Parents authenticate with email + password (bcrypt/pbkdf2 via `passlib` or direct `bcrypt`) and receive JWT access tokens (`role: "parent"`). Child access uses either:
  1. Parent-issued child session selection from the Role Selection / Child Profile switch (authenticated via parent JWT + scoped child token or child PIN/code), OR
  2. A device pairing token issued via a one-time 6-character pairing code from the Parent Dashboard (`POST /api/devices/pair`).
- **Why**: No hardcoded child IDs are ever used for authorization. Parents must own the child profile (`child.parent_id == current_parent.id`), and extensions authenticate with a signed/hashed device token tied to a paired `Device` + `Child`.

## 3. Password Hashing Library on Python 3.14
- **Decision**: Check compatibility of `passlib` / `bcrypt` / `argon2-cffi` on Python 3.14; prefer `bcrypt` directly or `pwdlib` / `argon2-cffi` if `passlib` hits Python 3.14 deprecation issues (`crypt` module removed in Python 3.13+).
- **Why**: Python 3.14 removed standard-library `crypt` and older `passlib` releases warn or fail with newer `bcrypt`. Using `bcrypt` directly (or `pwdlib[argon2]`) keeps hashing clean and reliable.

## 4. Chrome Extension Icon Badges & State
- **Decision**: Generate clean PNG icons (`16`, `48`, `128`) or dynamically update `chrome.action.setBadgeText` / `setBadgeBackgroundColor` + icon state for Green (`Protection Active`), Yellow (`Monitoring Limited`), and Red (`Protection Offline`).
- **Why**: Manifest V3 requires valid PNG files in `manifest.json` (`icons`/`default_icon`). Generating crisp local PNG assets via Python ensures Chrome loads the extension cleanly without missing-asset warnings, while badge colours reflect live state.

## 5. YouTube Video Clip Analysis Architecture (Phase 1-4 vs Phase 5-8)
- **Decision**: In Phases 1-4, the backend exposes `/api/monitoring/video-start` and `/api/monitoring/heartbeat`, creates `VideoActivity` and `MonitoringSession` records, updates `ScreenTime`, and returns real policy-driven decisions (e.g., `monitoring_disabled`, `restricted_category`, or `pending_ai_analysis` / `allow` when AI pipeline is not yet wired in Phase 5). Any test simulation endpoint is explicitly marked `is_simulated = True` and labelled `SIMULATION`.
- **Why**: Strict adherence to the honesty rules: never fake AI detections in Phases 1-4 before the real OpenCV/CLIP/Whisper models are built in Phases 5-6.

## 6. Typography & Visual Design Tokens
- **Decision**: Use Google Fonts `Plus Jakarta Sans` or `Space Grotesk`? Wait — `Space Grotesk` can feel default-AI if overused. Let's use `Fraunces` (warm editorial serif for headings on landing/parent headers? Or `Syne` / `Instrument Serif` + `DM Sans` / `IBM Plex Sans`). Actually, `Instrument Serif` or `Newsreader` or `Outfit`? Let's pick **`Bricolage Grotesque`** or **`Plus Jakarta Sans`**? Wait: "two fonts with character from Google Fonts (a serif or geometric display font for headings, a clean sans for body). Not Inter or Roboto everywhere."
  - Display headings: **`Newsreader`** (or **`Fraunces`**) or **`Space Grotesk`** -> **`Bricolage Grotesque`** for Parent/Hero display + **`DM Sans`** for crisp readable body, and **`JetBrains Mono`** for codes/timestamps/scores. Actually `Fraunces` (or `Newsreader`) for editorial display headings + `DM Sans` for body gives a human-crafted, authoritative trust-and-safety feel rather than generic crypto/SaaS sans-everywhere!
- **Why**: Pairing an expressive display font (`Fraunces` or `Bricolage Grotesque`) with `DM Sans` avoids the Inter/Roboto AI-template look while preserving WCAG AA legibility.

## 7. Single Start Command
- **Decision**: Provide a cross-platform `start.py` (and `scripts/dev.ps1` / root `package.json` script or `python start.py`) that launches both the FastAPI backend (`uvicorn`) and Vite frontend (`npm run dev`) with one command: `python start.py`.
- **Why**: Works identically in PowerShell and bash without needing extra global tools like `concurrently`.

## 8. Demo Account Email Domain
- **Decision**: Use `demo@sentinelkid.org` instead of `.local` for the seeded `DEMO ACCOUNT`.
- **Why**: Pydantic's `email-validator` rejects `.local` as a reserved TLD (`The part after the @-sign is a special-use or reserved name`). Switching to `.org` passes strict validation everywhere.

## 9. Phase 3 UI Self-Review (Colour System & Human-Made Check)
- **What we verified and changed**:
  - Defined every colour token once in `frontend/tailwind.config.js` and CSS variables in `frontend/src/index.css` (zero hardcoded hex values in any `.jsx`/`.js` component, verified by regex scan).
  - Replaced Inter/Roboto with `Fraunces` (display serif), `DM Sans` (body), and `JetBrains Mono` (codes, timestamps, scores).
  - Used an asymmetric landing hero (headline left, live system shield card right) and mixed-width bento layout rather than a centered 3-card template.
  - Kept glassmorphism strictly to hero-level surfaces (the landing shield card, the live alert feed panel, and the extension blocking overlay) while using solid `bg-bg-card` on regular cards.
  - Audited copy across `frontend/src/` and `extension/manifest.json` to remove em-dashes and banned marketing words (replaced `"PDF export unlocks in Phase 9"` in `AnalyticsPage.jsx`).
  - Separated the Child Dashboard palette (`child-base`, `child-card`, `child-warm` amber-gold) from the Parent Console so the child view feels calm and non-alarming.
- **Screens that still look somewhat generic and can be refined in Phase 9**:
  - `SettingsPage.jsx`: currently uses a straightforward two-column form + device list; adding inline category explanation tooltips and visual age-group preset previews in Phase 7/9 will give it more personality.
  - `AnalyticsPage.jsx`: charts are clean and DB-backed, though empty states on the bar/area charts could use custom SVG zero-data overlays rather than empty axes when zero videos exist.

## 10. Phases 5–8 Hardware Constraints & Model Choices
- **Measured hardware headroom**: 8 logical CPUs, 15.75 GB total RAM with ~1.13 GB free physical RAM while browser/IDE are open, and ~766 MB free space on `C:` (while `D:` has ~238 GB free).
- **Decisions**:
  1. **Sequential stage unloading (`AI_UNLOAD_BETWEEN_STAGES=true`)**: After CLIP, NSFW, Whisper `tiny`, or the NLP classifier finishes its stage, references are deleted and `gc.collect()` runs so peak inference RAM stays under ~700 MB instead of holding all four models resident at once (~1.8+ GB).
  2. **Compact NLI speech model (`MoritzLaurer/xtremedistil-l6-h256-zeroshot-v1.1-all-33`, ~51 MB)**: Replaced two separate 268 MB DistilBERT checkpoints (`martin-ha/toxic-comment-model` + `typeform/distilbert-base-uncased-mnli`) after hitting `Errno 28 No space left on device` on `C:`. XtremeDistil fits in ~51 MB and genuinely classifies abusive, threatening, and age-inappropriate speech without swapping in a keyword stub. Users with extra disk space can move `HF_HOME` to `D:\hf_cache` and swap `TOXIC_TEXT_MODEL_ID` in `.env`.
  3. **Direct 16kHz PCM array decoding for `faster-whisper`**: `av 19.0.2` on Python 3.14 removed `metadata_errors` from `av.open()`, causing `faster_whisper.audio.decode_audio` to raise `TypeError`. Reading the FFmpeg-extracted 16kHz mono WAV via Python's built-in `wave` module and passing a `float32` NumPy array directly to `whisper.transcribe` avoids the crash cleanly.
  4. **Disabled `hf_xet` on Windows (`HF_HUB_DISABLE_XET=1`)**: `hf_xet` threw CDN CAS errors on `openai/clip-vit-base-patch32`; disabling Xet uses reliable chunked HTTPS downloads.


