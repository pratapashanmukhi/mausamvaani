from typing import Dict, Any


CROP_NAMES = {
    "te": {
        "Chili": "మిర్చి", "Cotton": "పత్తి", "Paddy": "వరి", "Tomato": "టమాటా",
        "Onion": "ఉల్లిపాయ", "Groundnut": "వేరుశనగ", "Soybean": "సోయాబీన్",
        "Wheat": "గోధుమలు", "Maize": "మొక్కజొన్న",
    },
    "hi": {
        "Chili": "मिर्च", "Cotton": "कपास", "Paddy": "धान", "Tomato": "टमाटर",
        "Onion": "प्याज", "Groundnut": "मूंगफली", "Soybean": "सोयाबीन",
        "Wheat": "गेहूं", "Maize": "मक्का",
    },
    "mr": {
        "Chili": "मिरची", "Cotton": "कापूस", "Paddy": "भात", "Tomato": "टोमॅटो",
        "Onion": "कांदा", "Groundnut": "शेंगदाणा", "Soybean": "सोयाबीन",
        "Wheat": "गहू", "Maize": "मका",
    },
    "en": {},
}


def _crop_label(crop: str, lang: str) -> str:
    return CROP_NAMES.get(lang, {}).get(crop, crop)


def onboarding_reply(village: str, crop: str, lang: str) -> str:
    c = _crop_label(crop, lang)
    if lang == "te":
        return f"{village} మరియు {c} సేవ్ చేయబడింది. వర్షం, మందు కొట్టడం లేదా కోత గురించి అడగడానికి ఎప్పుడైనా మైక్ నొక్కండి."
    if lang == "hi":
        return f"{village} और {c} सेव हो गया है। बारिश, दवाई छिड़काव या कटाई के बारे में पूछने के लिए कभी भी माइक दबाएं।"
    if lang == "mr":
        return f"{village} आणि {c} सेव्ह झाले आहे. पाऊस, फवारणी किंवा कापणीबद्दल विचारण्यासाठी कधीही माइक दाबा."
    return f"Saved {village} and {crop}. Tap the mic anytime to ask about rain, spraying, or harvest."


def clarification_prompt(crop: str, lang: str) -> Dict[str, Any]:
    c = _crop_label(crop, lang)
    if lang == "te":
        spoken = f"మీరు {c} పంటకు మందు కొట్టడం గురించి అడిగారా లేక నీళ్ళు పెట్టడం గురించా?"
        opts = [
            {"id": "spray", "label": "మందు కొట్టడం (Spray)"},
            {"id": "irrigate", "label": "నీళ్ళు పెట్టడం (Water)"},
        ]
    elif lang == "hi":
        spoken = f"क्या आपने {c} की फसल पर दवाई छिड़कने के बारे में पूछा या पानी देने के बारे में?"
        opts = [
            {"id": "spray", "label": "दवाई छिड़काव (Spray)"},
            {"id": "irrigate", "label": "पानी देना (Water)"},
        ]
    elif lang == "mr":
        spoken = f"तुम्ही {c} पिकावर फवारणीबद्दल विचारले का पाणी देण्याबद्दल?"
        opts = [
            {"id": "spray", "label": "फवारणी (Spray)"},
            {"id": "irrigate", "label": "पाणी देणे (Water)"},
        ]
    else:
        spoken = f"Did you ask about spraying pesticide or watering your {crop} crop?"
        opts = [
            {"id": "spray", "label": "Spray Pesticide"},
            {"id": "irrigate", "label": "Water Crop"},
        ]
    return {"spoken_text": spoken, "options": opts}


def build_decision(
    intent: str,
    village: str,
    crop: str,
    weather: Dict[str, Any],
    lang: str = "te",
) -> Dict[str, Any]:
    rain = weather["rain_prob_12h"]
    wind = weather["wind_speed_kmh"]
    humidity = weather["humidity_pct"]
    c = _crop_label(crop, lang)

    is_rain_risk = rain > 40
    is_wind_risk = wind > 15

    # Core Round-1 rule: Red WAIT if rain > 40% or wind > 15 km/h
    if intent in ("spray", "harvest"):
        is_wait = is_rain_risk or is_wind_risk
    else:
        is_wait = is_rain_risk

    status = "WAIT" if is_wait else "GO"
    color = "red" if is_wait else "green"

    if intent == "spray":
        if is_wait:
            reason_en = (
                f"{rain}% chance of rain tonight in {village}, which will wash away your pesticide."
                if is_rain_risk
                else f"Wind speed is {wind} km/h in {village}, which will blow away your spray."
            )
            spoken = {
                "te": f"రేపు సాయంత్రం వరకు ఆగండి. {village}లో రాత్రి {rain}% వర్షం పడే అవకాశం ఉంది, లేదా గాలి {wind} కిలోమీటర్ల వేగంతో ఉంది. మందు కొడితే వృథా అవుతుంది.",
                "hi": f"कल शाम तक रुकें। {village} में रात को {rain}% बारिश की संभावना है और हवा {wind} किमी प्रति घंटा है, जिससे दवाई धुल जाएगी।",
                "mr": f"उद्या संध्याकाळपर्यंत थांबा. {village} मध्ये रात्री {rain}% पावसाची शक्यता आहे आणि वारा {wind} किमी तास आहे, फवारणी वाया जाईल.",
                "en": f"Wait until tomorrow evening. {reason_en}",
            }
            headline = {
                "te": "ఆగండి — మందు కొట్టవద్దు",
                "hi": "रुकें — दवाई न छिड़कें",
                "mr": "थांबा — फवारणी करू नका",
                "en": "WAIT — Do Not Spray",
            }
        else:
            spoken = {
                "te": f"ఇప్పుడు {c} పంటకు మందు కొట్టవచ్చు. {village}లో రాబోయే 12 గంటల్లో వర్షం అవకాశం {rain}% మాత్రమే, గాలి {wind} కిలోమీటర్ల వేగంతో ప్రశాంతంగా ఉంది.",
                "hi": f"अभी {c} की फसल पर दवाई छिड़कना सुरक्षित है। {village} में अगले 12 घंटे में बारिश की संभावना सिर्फ {rain}% है और हवा शांत है।",
                "mr": f"आता {c} पिकावर फवारणी करणे सुरक्षित आहे. {village} मध्ये पुढील १२ तासांत पावसाची शक्यता फक्त {rain}% आहे.",
                "en": f"Safe to spray your {crop} crop now. Only {rain}% rain chance and calm {wind} km/h wind in {village} for the next 12 hours.",
            }
            headline = {
                "te": "సురక్షితం — మందు కొట్టవచ్చు",
                "hi": "सुरक्षित — दवाई छिड़कें",
                "mr": "सुरक्षित — फवारणी करा",
                "en": "GO — Safe to Spray",
            }

    elif intent == "irrigate":
        if is_wait:
            spoken = {
                "te": f"ఇప్పుడు నీళ్ళు పెట్టాల్సిన అవసరం లేదు. {village}లో {rain}% వర్షం వచ్చే అవకాశం ఉంది.",
                "hi": f"अभी सिंचाई करने की जरूरत नहीं है। {village} में {rain}% बारिश की संभावना है।",
                "mr": f"आता पाणी देण्याची गरज नाही. {village} मध्ये {rain}% पावसाची शक्यता आहे.",
                "en": f"Skip watering today. There is a {rain}% chance of rain in {village} in the next 12 hours.",
            }
            headline = {
                "te": "ఆగండి — వర్షం రావచ్చు",
                "hi": "रुकें — बारिश हो सकती है",
                "mr": "थांबा — पाऊस येऊ शकतो",
                "en": "WAIT — Rain Expected",
            }
        else:
            spoken = {
                "te": f"{c} పంటకు ఇప్పుడు నీళ్ళు పెట్టవచ్చు. {village}లో వర్షం అవకాశం {rain}% మాత్రమే.",
                "hi": f"आप अभी {c} की फसल को पानी दे सकते हैं। {village} में बारिश की संभावना सिर्फ {rain}% है।",
                "mr": f"तुम्ही आता {c} पिकाला पाणी देऊ शकता. {village} मध्ये पावसाची शक्यता फक्त {rain}% आहे.",
                "en": f"Safe to water your {crop} crop now. Rain chance in {village} is only {rain}%.",
            }
            headline = {
                "te": "సురక్షితం — నీళ్ళు పెట్టవచ్చు",
                "hi": "सुरक्षित — सिंचाई करें",
                "mr": "सुरक्षित — पाणी द्या",
                "en": "GO — Safe to Water",
            }

    elif intent == "harvest":
        if is_wait:
            spoken = {
                "te": f"{village}లో {rain}% వర్షం లేదా గాలి ప్రమాదం ఉంది. {c} పంటను వెంటనే సురక్షిత ప్రాంతానికి తరలించండి లేదా కోత వాయిదా వేయండి.",
                "hi": f"{village} में {rain}% बारिश या तेज हवा का खतरा है। {c} की कटाई में सावधानी रखें या फसल को ढककर रखें।",
                "mr": f"{village} मध्ये {rain}% पाऊस किंवा वाऱ्याचा धोका आहे. {c} पिकाची काढणी पुढे ढकला किंवा पीक सुरक्षित ठेवा.",
                "en": f"Weather alert in {village}: {rain}% rain chance and {wind} km/h wind. Protect harvested {crop} or delay cutting.",
            }
            headline = {
                "te": "జాగ్రత్త — వర్షం/గాలి ప్రమాదం",
                "hi": "सावधान — बारिश/हवा का खतरा",
                "mr": "सावधान — पाऊस/वाऱ्याचा धोका",
                "en": "WAIT — Protect Harvest",
            }
        else:
            spoken = {
                "te": f"{village}లో వాతావరణం అనుకూలంగా ఉంది. {c} పంట కోతకు ఇది సరైన సమయం.",
                "hi": f"{village} में मौसम साफ है। {c} की कटाई के लिए यह सही समय है।",
                "mr": f"{village} मध्ये हवामान स्वच्छ आहे. {c} पिकाच्या काढणीसाठी ही योग्य वेळ आहे.",
                "en": f"Clear weather in {village} ({rain}% rain). Good window to harvest your {crop} crop.",
            }
            headline = {
                "te": "సురక్షితం — కోత కోయవచ్చు",
                "hi": "सुरक्षित — कटाई करें",
                "mr": "सुरक्षित — काढणी करा",
                "en": "GO — Safe to Harvest",
            }

    else:  # rain_check
        if is_wait:
            spoken = {
                "te": f"అవును, {village}లో రాబోయే 12 గంటల్లో {rain}% వర్షం పడే అవకాశం ఉంది. గాలి వేగం {wind} కిలోమీటర్లు.",
                "hi": f"हाँ, {village} में अगले 12 घंटों में {rain}% बारिश की संभावना है। हवा {wind} किमी प्रति घंटा है।",
                "mr": f"होय, {village} मध्ये पुढील १२ तासांत {rain}% पावसाची शक्यता आहे. वारा {wind} किमी तास आहे.",
                "en": f"Yes, {rain}% chance of rain in {village} over the next 12 hours, with {wind} km/h wind.",
            }
            headline = {
                "te": f"వర్షం అవకాశం: {rain}%",
                "hi": f"बारिश की संभावना: {rain}%",
                "mr": f"पावसाची शक्यता: {rain}%",
                "en": f"RAIN ALERT — {rain}% Chance",
            }
        else:
            spoken = {
                "te": f"{village}లో వాతావరణం పొడిగా ఉంటుంది. వర్షం అవకాశం {rain}% మాత్రమే, తేమ {humidity}% ఉంది.",
                "hi": f"{village} में मौसम साफ रहेगा। बारिश की संभावना केवल {rain}% है और नमी {humidity}% है।",
                "mr": f"{village} मध्ये हवामान कोरडे राहील. पावसाची शक्यता फक्त {rain}% आहे.",
                "en": f"Weather looks clear in {village}. Only {rain}% rain chance and {humidity}% humidity.",
            }
            headline = {
                "te": f"వాతావరణం బాగుంది ({rain}% వర్షం)",
                "hi": f"मौसम साफ है ({rain}% बारिश)",
                "mr": f"हवामान स्वच्छ ({rain}% पाऊस)",
                "en": f"CLEAR — Only {rain}% Rain",
            }

    return {
        "status": status,
        "color": color,
        "headline": headline.get(lang, headline["en"]),
        "spoken_text": spoken.get(lang, spoken["en"]),
        "spoken_text_en": spoken["en"],
        "intent": intent,
        "village": village,
        "crop": crop,
    }
