# MausamVaani — 3-Minute YouTube Demo Script

**Total Target Time:** ~2 min 45 sec (under the 3-minute limit)  
**Setup before recording:**
- Start the app (`docker compose up` or local backend + frontend) and open `http://localhost:3000` in Chrome/Edge.
- Resize browser to a mobile viewport (or DevTools mobile view, ~400px wide) so it looks crisp and mobile-first.
- Ensure system audio + microphone are enabled so viewers hear MausamVaani speak aloud.

---

### 0:00 – 0:25 | The Problem & Hook
- **Show:** Slide 1–2 of the Pitch Deck (or start directly on the MausamVaani welcome screen).
- **Say:**  
  *"In India, over 120 million smallholder farmers lose ₹2,000 to ₹5,000 in a single day when sudden rain washes away freshly sprayed pesticide. Existing weather apps are in English, full of charts, and impossible to use with muddy hands in bright sunlight. That’s why we built **MausamVaani** — a voice-first micro-climate advisor in regional Indian languages."*

### 0:25 – 0:55 | Step 1: Voice Onboarding (Telugu)
- **Action:** Click **Hear Greeting**, then tap the **80px green Mic button** and speak:  
  `"Nenu Guntur nundi, mirchi pantanu"` *(or click the sample onboarding button if recording silently)*.
- **Show:** The header chips immediately update to **Guntur** and **Chili**, and MausamVaani speaks back in Telugu confirming the setup.
- **Say:**  
  *"No typing, no forms. Just one sentence in Telugu-English, and MausamVaani saves Guntur and Chili."*

### 0:55 – 1:40 | Step 2: Live Voice Query — Red WAIT Decision
- **Action:** Switch the top-right weather mode to **Demo: Rain Risk** (or use **Live Weather** if rain is forecast), tap the **Mic button**, and ask in Telugu:  
  `"Repu varsham padutunda? Mirchi thota ki mandu kottacha?"`
- **Show:** The full-screen **Red WAIT** card appears with 72% rain probability and 18 km/h wind, and MausamVaani speaks the warning in Telugu. Tap **Replay Audio** and **1-Day Reminder**.
- **Say:**  
  *"Within seconds, MausamVaani understands the code-mixed Telugu query, checks the 12-hour forecast, flashes a high-contrast Red WAIT card, and speaks the warning aloud."*

### 1:40 – 2:10 | Step 3: Green GO Window & Multilingual Support (Hindi / Marathi)
- **Action:** Switch weather mode to **Demo: Clear Sky**, tap the **Hindi** or **Marathi** sample chip (or speak into the mic).
- **Show:** The **Green GO** card appears with spoken advice in Hindi/Marathi and the 3-day outlook strip below.

### 2:10 – 2:45 | Step 4: Real-World Resilience & Wrap-Up
- **Action:** Trigger an ambiguous phrase (or show the binary follow-up / quick-tap fallback) and mention the Web Audio noise check.
- **Say:**  
  *"Real farms are noisy and speech isn’t always clear. MausamVaani checks background wind noise, asks a simple 2-button follow-up if confidence is under 70%, and falls back to 3 large icon buttons if speech fails twice. It runs completely with zero secret API keys via `docker compose up`. Thank you!"*
