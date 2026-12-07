# Chrome Extension Setup Guide (Manifest V3)

SentinelKid monitors YouTube playback through a Manifest V3 Chrome extension using a modular platform adapter design (`extension/adapters/platformAdapter.js` and `youtubeAdapter.js`). Only YouTube is supported in this version.

## 1. Load the Extension in Chrome
1. Open `chrome://extensions` in Google Chrome.
2. Enable **Developer mode** in the top-right corner.
3. Click **Load unpacked** and select the `extension/` folder inside `SentinelKid-Work`.
4. Pin the **SentinelKid** icon to your toolbar so you can see the colour badge (`ON` green, `LIM` amber, `OFF` red).

## 2. Pair with a Child Profile (No Hardcoded IDs)
1. Start SentinelKid (`.\.venv\Scripts\python.exe start.py`).
2. Sign in to the Parent Console at `http://127.0.0.1:5173`.
3. Choose the child profile in the left sidebar and click **Pair a device** on the Overview page.
4. Copy the 6-character one-time code (valid for 15 minutes).
5. Click the SentinelKid extension icon -> **Pairing & Setup** (Options page).
6. Confirm Backend API URL is `http://127.0.0.1:8000`, paste the pairing code, and click **Pair This Browser**.

## 3. What to Expect on YouTube
- A visible `"Protected by SentinelKid"` badge appears at the bottom right of YouTube watch pages so monitoring is transparent.
- If a video is flagged (`HIGH` when auto-block is on, or `CRITICAL`/`EXTREME`), playback pauses and mutes immediately and a full-screen overlay shows:
  `"SentinelKid paused this video because it may contain content that is not suitable for your age. Your parent has been notified."`
- The child cannot dismiss the overlay. Only clicking **Release this video** in the Parent Dashboard removes the block.
