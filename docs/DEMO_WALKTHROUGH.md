# SentinelKid 5-Minute Evaluation Walkthrough

## Before the Demo Starts
1. Run `.\.venv\Scripts\python.exe start.py` from `SentinelKid-Work`.
2. Confirm terminal shows `Application startup complete.` and `VITE ... ready in ...` on `http://127.0.0.1:5173`.
3. Open Chrome with the `extension/` folder already loaded via `chrome://extensions` (Developer mode).
4. Have one tab open at `http://127.0.0.1:5173` and one empty tab ready for `https://www.youtube.com`.

## 5-Minute Script

### Minute 0:00 – 1:00 | Landing & Parent Login
- Show `http://127.0.0.1:5173` (asymmetric hero + Live System Check shield card reading `AI + Backend Ready`).
- Click **Open Parent Console**.
- On Login, click **Fill DEMO ACCOUNT credentials** (`demo@sentinelkid.org` / `DemoUser!2026`) and sign in.
- On Role Selection, show both **Parent Console** and the two seeded child profiles (**Aarav** and **Diya**), then click **Enter Parent Dashboard**.

### Minute 1:00 – 2:00 | Child Pairing & Honest Health Monitor
- Point out the protection badge currently shows **Protection Offline** (red) because no browser extension is paired yet.
- Click **Pair a device**, copy the 6-character code, click the SentinelKid extension icon -> **Pairing & Setup**, paste the code, and click **Pair This Browser**.
- Click **Refresh** on the Parent Console -> protection status turns **Protection Active** (green) because backend + paired extension heartbeat + AI engine are all running.

### Minute 2:00 – 3:30 | YouTube Monitoring & Real-Time Alerts
- Open a YouTube video in the second tab; point out the visible `"Protected by SentinelKid"` badge at the bottom right (transparent disclosure, never hidden).
- Show backend terminal logs downloading the temporary `<=360p` clip, sampling OpenCV frames, running CLIP/NSFW + Whisper/XtremeDistil, scoring risk, and deleting the temporary clip immediately (`retention=0s`).
- For a fast deterministic blocking demo alongside live AI: on the Parent Console, click **Trigger SIMULATION alert** (pointing out the clear `SIMULATION` badge) or play a flagged clip. Watch the alert appear on the dashboard without refreshing, hear the severity tone, and view the full-screen blocking overlay on YouTube.

### Minute 3:30 – 4:15 | Parent Review, Release & False-Positive Feedback
- On the YouTube overlay, attempt to press play -> show that SentinelKid re-pauses and mutes automatically (`no "watch anyway"` button for the child).
- On the Parent Console, click **Inspect** on the alert -> explain the plain-language explanation, confidence score, and age-adjusted risk score.
- Submit evaluation feedback (`False positive` or `Correct detection`, noting no unverified auto-retraining) and click **Release this video**. Switch back to YouTube to show the block overlay disappears.

### Minute 4:15 – 5:00 | Child Dashboard, Analytics & PDF Safety Report
- Click **Open Child Dashboard** in the Parent Console header -> show the calmer amber-gold Child View, **Protection Active** banner, screen-time meter, and friendly tips.
- Return to Parent Console -> **Analytics** -> show DB-backed Recharts charts, Smart Daily Safety Summary, and click **Download PDF Safety Report** to open the generated `sentinelkid-safety-report.pdf`.

## What Could Fail in a Live Demo & How to Avoid It
1. **Slow Wi-Fi or YouTube `yt-dlp` throttling during evaluation:** Keep a 15-second pre-tested YouTube URL ready and also demonstrate the **Trigger SIMULATION alert** flow (honestly labelled `SIMULATION`) if college Wi-Fi blocks `yt-dlp`.
2. **Audio sounds muted in Chrome:** Click once anywhere on the Parent Console before triggering an alert (browsers require one user gesture before Web Audio API plays).
3. **Browser notifications blocked:** Click **Enable desktop alerts** on the Parent Console ahead of time and allow notifications in Chrome.
4. **Low RAM or `C:` disk space:** Close extra Chrome tabs before starting `start.py` so `AI_UNLOAD_BETWEEN_STAGES=true` runs CLIP/Whisper cleanly.
5. **Accidentally opening `:8000` instead of `:5173`:** Always open `http://127.0.0.1:5173` in Chrome (`:8000` is the API server).
