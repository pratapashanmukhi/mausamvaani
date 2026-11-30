import io
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from gtts import gTTS

from nlu import parse_onboarding, parse_query
from weather import get_hyperlocal_weather
from responses import onboarding_reply, clarification_prompt, build_decision

app = FastAPI(title="MausamVaani API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class OnboardRequest(BaseModel):
    text: str
    lang: str = "te"


class QueryRequest(BaseModel):
    text: str
    lang: str = "te"
    village: Optional[str] = "Guntur"
    crop: Optional[str] = "Chili"
    scenario: str = "live"  # 'live' | 'rain_risk' | 'clear_window'
    forced_intent: Optional[str] = None


class TTSRequest(BaseModel):
    text: str
    lang: str = "te"


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "MausamVaani"}


@app.get("/api/weather")
async def weather_endpoint(village: str = "Guntur", scenario: str = "live"):
    return await get_hyperlocal_weather(village, scenario)


@app.post("/api/onboard")
async def onboard(req: OnboardRequest):
    parsed = parse_onboarding(req.text)
    village = parsed["village"] or "Guntur"
    crop = parsed["crop"] or "Chili"
    reply = onboarding_reply(village, crop, req.lang)
    return {
        "village": village,
        "crop": crop,
        "confidence": parsed["confidence"],
        "complete": parsed["complete"],
        "spoken_text": reply,
    }


@app.post("/api/query")
async def query(req: QueryRequest):
    parsed = parse_query(req.text, default_village=req.village, default_crop=req.crop)

    if req.forced_intent:
        parsed["intent"] = req.forced_intent
        parsed["needs_clarification"] = False
        parsed["confidence"] = 1.0

    village = parsed["village"]
    crop = parsed["crop"]

    if parsed["needs_clarification"]:
        clar = clarification_prompt(crop, req.lang)
        return {
            "needs_clarification": True,
            "confidence": parsed["confidence"],
            "village": village,
            "crop": crop,
            "spoken_text": clar["spoken_text"],
            "clarification_options": clar["options"],
        }

    weather = await get_hyperlocal_weather(village, req.scenario)
    decision = build_decision(
        intent=parsed["intent"],
        village=weather["village"],
        crop=crop,
        weather=weather,
        lang=req.lang,
    )

    return {
        "needs_clarification": False,
        "confidence": parsed["confidence"],
        "decision": decision,
        "weather": weather,
    }


@app.post("/api/tts")
async def tts_endpoint(req: TTSRequest):
    """Zero-key TTS fallback using gTTS for Telugu, Hindi, Marathi, and English."""
    lang_map = {"te": "te", "hi": "hi", "mr": "mr", "en": "en"}
    tts_lang = lang_map.get(req.lang, "en")
    try:
        buf = io.BytesIO()
        tts = gTTS(text=req.text, lang=tts_lang, slow=False)
        tts.write_to_fp(buf)
        buf.seek(0)
        return StreamingResponse(buf, media_type="audio/mpeg")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"TTS failed: {exc}")
