# MausamVaani — Vernacular Voice-First Micro-Climate & Crop Advisor

**MausamVaani** is a voice-first micro-climate and crop-protection advisor built for smallholder and marginal farmers across rural India.

Farmers work outdoors with wet, muddy, or gloved hands under harsh sunlight, and many have low text literacy while speaking fluently in regional dialects. Instead of forcing them to read English weather charts or tap through menus, MausamVaani lets a farmer **speak naturally in Telugu, Hindi, Marathi, or English** (including code-mixed speech like *"Repu varsham padutunda? Mirchi thota ki mandu kottacha?"*) and immediately hear a clear **GO / WAIT** decision paired with a high-contrast visual card.

---

## Why Voice Comes First

- **Hands-Free in the Field:** A single `80px` bottom microphone button replaces multi-screen forms and text-heavy weather tables.
- **Code-Mixed Dialect Understanding:** Normalizes regional and code-mixed agricultural terms (`mirchi`/`mirapa` → Chili, `mandu`/`dawai`/`favarni` → Pesticide Spray, `varsham`/`barish`/`paus` → Rain, `kotha`/`katayi` → Harvest).
- **Zero Secret Keys:** Runs out of the box with `docker compose up` — no paid API keys, `.env` files, or cloud credentials required.

---

## Key Features & End-to-End Flow

### 1. Voice-First Onboarding
- On first launch, MausamVaani greets the farmer aloud in their selected language and asks for their village and main crop.
- Example: *"Nenu Guntur nundi, mirchi pantanu"* → automatically extracts **Guntur** and **Chili**, updates the header chips, and confirms aloud.

### 2. Hyperlocal Weather & GO / WAIT Decision Engine
- Resolves village coordinates and fetches **next 12-hour rain probability, wind speed, humidity, and a 3-day outlook** via [Open-Meteo](https://open-meteo.com/) (free, keyless API).
- Applies crop-protection thresholds:
  - **Red (`WAIT`):** Rain probability `> 40%` or wind speed `> 15 km/h` (prevents washing away expensive pesticides or harvesting before a storm).
  - **Green (`GO`):** Safe weather window to spray, irrigate, or harvest.
- Speaks the actionable advice in the farmer's chosen language with **Replay Audio** and **1-Day Reminder** buttons.

### 3. Real-World Resilience (Noise, Ambiguity & Fallbacks)
- **Ambient Noise Detection:** Uses the Web Audio API (`noiseSuppression` + RMS decibel check) to detect wind, tractor, or crowd noise, showing a yellow caution banner and speaking a prompt to move closer to the mic.
- **Low-Confidence Clarification (`< 70%`):** Never guesses silently — asks a single binary follow-up aloud with 2 large tap buttons (*Spray Pesticide* vs *Water Crop*).
- **2-Failure Quick-Tap Fallback:** If speech recognition fails twice, displays 3 large icon-based quick-ask buttons (*Rain Today?*, *Safe to Spray?*, *Harvest Alert?*).
- **Demo & Testing Controls:** Includes a weather mode selector (`Live Weather`, `Demo: Rain Risk`, `Demo: Clear Sky`) and 1-tap sample voice chips across all 4 languages so evaluators can test every scenario immediately.

---

## Architecture

```
+-------------------------------------------------------+
|  Frontend (React + Vite + Tailwind CSS)               |
|  - Mobile-first single-screen UI (http://localhost:3000)|
|  - Web Speech API (te-IN, hi-IN, mr-IN, en-IN)        |
|  - Web Audio API ambient noise detector               |
|  - speechSynthesis + /api/tts MP3 fallback            |
+--------------------------+----------------------------+
                           | /api/*
                           v
+-------------------------------------------------------+
|  Backend (Python FastAPI · Port 8000)                 |
|  - nlu.py: Code-mixed agricultural NLU & confidence   |
|  - weather.py: Open-Meteo geocoding + 12h/3d forecast |
|  - responses.py: GO/WAIT rules + vernacular scripts   |
|  - main.py: /api/onboard, /api/query, /api/tts (gTTS) |
+-------------------------------------------------------+
```

---

## Quick Start (Zero Secret Keys)

### Option 1: Docker Compose (Recommended)
```bash
git clone https://github.com/pratapashanmukhi/mausamvaani.git
cd mausamvaani
docker compose up --build
```
- **App:** http://localhost:3000
- **Backend Health:** http://localhost:8000/api/health

### Option 2: Run Locally Without Docker
**1. Start Backend:**
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**2. Start Frontend (in a second terminal):**
```bash
cd frontend
npm install
npm run dev
```
Open **http://localhost:3000** in **Google Chrome** or **Microsoft Edge** (for Web Speech API microphone support).

*Windows shortcut:* Double-click or run `start.bat` from the root folder after setting up `backend/.venv` and `frontend/node_modules`.

---

## Supported Languages & Sample Voice Queries

| Language | Sample Spoken Query | Extracted Intent |
|---|---|---|
| **Telugu (`te-IN`)** | *"Nenu Guntur nundi, mirchi pantanu"* | Onboarding (`Guntur`, `Chili`) |
| **Telugu (`te-IN`)** | *"Repu varsham padutunda? Mirchi thota ki mandu kottacha?"* | Pesticide Spray Check |
| **Hindi (`hi-IN`)** | *"Kya kal barish hogi? Kapas par dawai chhidak sakte hain?"* | Pesticide Spray Check |
| **Marathi (`mr-IN`)** | *"Udya paus padel ka? Kanda var favarni karu ka?"* | Pesticide Spray Check |
| **English (`en-IN`)** | *"Will it rain tomorrow? Can I harvest my chili crop?"* | Harvest Window Check |

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service health check |
| `GET` | `/api/weather?village=Guntur&scenario=live` | 12-hour metrics + 3-day outlook (`live`, `rain_risk`, `clear_window`) |
| `POST` | `/api/onboard` | Parses spoken village & crop, returns localized confirmation |
| `POST` | `/api/query` | Parses code-mixed query, evaluates weather, returns GO/WAIT or clarification |
| `POST` | `/api/tts` | Generates MP3 speech audio via `gTTS` for cross-browser regional playback |

---

## Project Structure

```
mausamvaani/
├── docker-compose.yml          # One-command container orchestration
├── start.bat                   # Windows local dev launcher
├── DEMO_SCRIPT.md              # 3-minute walkthrough script
├── PITCH_DECK.html             # Printable 5-slide pitch deck
├── MausamVaani_Pitch_Deck.pdf  # Exported PDF pitch deck
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py                 # FastAPI app & routes
│   ├── nlu.py                  # Multilingual code-mixed NLU
│   ├── weather.py              # Open-Meteo client & demo profiles
│   └── responses.py            # Decision engine & localized scripts
└── frontend/
    ├── Dockerfile
    ├── nginx.conf
    ├── package.json
    └── src/
        ├── App.jsx             # Mobile-first voice UI
        └── voice.js            # Web Speech API, noise meter & TTS
```
