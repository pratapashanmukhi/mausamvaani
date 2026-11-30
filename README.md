# MausamVaani — Voice-First Micro-Climate Advisor for Indian Farmers

**MausamVaani** is a vernacular, voice-first agricultural weather and crop-protection advisor built for smallholder farmers across rural India. Instead of navigating English weather charts or typing into menus with wet or muddy hands, farmers simply speak in **Telugu, Hindi, Marathi, or English** (including code-mixed speech like *"Repu varsham padutunda? Mirchi thota ki mandu kottacha?"*) and immediately receive a spoken **GO / WAIT** decision paired with a high-contrast visual card.

---

## Quick Start (Zero Secret Keys Required)

### Option 1: Docker Compose (Recommended)
```bash
docker compose up --build
```
- **App URL:** http://localhost:3000
- **Backend API:** http://localhost:8000/api/health
- **No API keys or `.env` files needed.** Live hyperlocal weather is fetched from [Open-Meteo](https://open-meteo.com/) (free, keyless), voice capture uses the browser Web Speech API + Web Audio API noise suppression, and speech synthesis uses `speechSynthesis` with a backend `gTTS` fallback.

### Option 2: Run Locally Without Docker
**1. Start Backend (FastAPI):**
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**2. Start Frontend (React + Vite):**
```bash
cd frontend
npm install
npm run dev
```
Open **http://localhost:3000** in Chrome or Edge (recommended for Web Speech API microphone support).

---

## Core End-to-End Voice Flow

1. **Voice Onboarding:** On first launch, MausamVaani greets the farmer aloud and asks for their village and main crop (e.g., *"Nenu Guntur nundi, mirchi pantanu"*). It extracts `Guntur` + `Chili` and confirms via voice.
2. **Code-Mixed Query:** The farmer taps the 80px bottom microphone button (or a 1-tap sample chip) and asks about spraying, watering, harvesting, or rain in Telugu, Hindi, Marathi, or English.
3. **Hyperlocal Decision Engine:**
   - Resolves village coordinates and fetches 12-hour rain probability, wind speed, humidity, and a 3-day outlook.
   - Applies crop-protection thresholds: **Red (`WAIT`)** if 12-hour rain probability `> 40%` or wind speed `> 15 km/h`; **Green (`GO`)** otherwise.
   - Speaks the actionable advice in the farmer's chosen language with **Replay Audio** and **1-Day Reminder** controls.
4. **Noise & Ambiguity Handling:**
   - **High Ambient Noise:** Web Audio API checks background decibels; if windy/noisy, displays a yellow caution banner and asks the farmer to move closer.
   - **Low-Confidence Input (`< 70%`):** Asks a single binary follow-up aloud with 2 large tap buttons (*Spray Pesticide* vs *Water Crop*).
   - **Repeated Speech Failure:** After 2 failed voice attempts, surfaces 3 large icon-based quick-ask buttons (*Rain Today?*, *Safe to Spray?*, *Harvest Alert?*).

---

## Project Structure
```
├── docker-compose.yml
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py          # FastAPI endpoints (/api/onboard, /api/query, /api/weather, /api/tts)
│   ├── nlu.py           # Code-mixed Telugu/Hindi/Marathi/English agricultural NLU
│   ├── weather.py       # Open-Meteo geocoding + 12h/3-day forecast + demo scenarios
│   └── responses.py     # GO/WAIT decision logic + localized spoken scripts
└── frontend/
    ├── Dockerfile
    ├── nginx.conf
    ├── package.json
    └── src/
        ├── App.jsx      # Mobile-first single-screen UI
        └── voice.js     # Web Speech API + Web Audio noise check + gTTS fallback
```
