import re
from typing import Optional, Dict, Any

# Normalized crop synonyms across Telugu, Hindi, Marathi, and English
CROP_SYNONYMS: Dict[str, str] = {
    # Chili
    "chili": "Chili", "chilli": "Chili", "mirchi": "Chili", "mirapa": "Chili",
    "mirapakaya": "Chili", "mirch": "Chili", "lal mirch": "Chili",
    "మిర్చి": "Chili", "మిరప": "Chili", "మిరపకాయ": "Chili",
    "मिर्च": "Chili", "मिर्ची": "Chili", "मिरची": "Chili",
    # Cotton
    "cotton": "Cotton", "patti": "Cotton", "kapas": "Cotton", "kappas": "Cotton",
    "పత్తి": "Cotton", "कपास": "Cotton", "कापूस": "Cotton",
    # Paddy / Rice
    "paddy": "Paddy", "rice": "Paddy", "vari": "Paddy", "dhan": "Paddy", "bhat": "Paddy",
    "వరి": "Paddy", "धान": "Paddy", "भात": "Paddy",
    # Tomato
    "tomato": "Tomato", "tamatar": "Tomato", "ramphal": "Tomato",
    "టమాటా": "Tomato", "టమోటా": "Tomato", "टमाटर": "Tomato",
    # Onion
    "onion": "Onion", "ullipaya": "Onion", "pyaz": "Onion", "kanda": "Onion",
    "ఉల్లిపాయ": "Onion", "प्याज": "Onion", "कांदा": "Onion",
    # Groundnut
    "groundnut": "Groundnut", "peanut": "Groundnut", "verusenaga": "Groundnut",
    "mungfali": "Groundnut", "shengdana": "Groundnut",
    "వేరుశనగ": "Groundnut", "मूंगफली": "Groundnut", "शेंगदाणा": "Groundnut",
    # Soybean
    "soybean": "Soybean", "soya": "Soybean", "soyabean": "Soybean",
    "సోయాబీన్": "Soybean", "सोयाबीन": "Soybean",
    # Wheat
    "wheat": "Wheat", "godhumalu": "Wheat", "gehu": "Wheat", "gahu": "Wheat",
    "గోధుమలు": "Wheat", "गेहूं": "Wheat", "गहू": "Wheat",
    # Maize
    "maize": "Maize", "corn": "Maize", "mokka jonna": "Maize", "makka": "Maize",
    "మొక్కజొన్న": "Maize", "मक्का": "Maize",
}

# Action / intent keywords across Telugu, Hindi, Marathi, and English
ACTION_KEYWORDS: Dict[str, list] = {
    "spray": [
        "spray", "pesticide", "mandu", "kottacha", "kottali", "kottavacha", "pichikari",
        "dawai", "dawa", "chhidkav", "chidak", "sprey", "favarni", "aushadh", "urea", "fertilizer",
        "మందు", "కొట్టొచ్చా", "కొట్టాలి", "పిచికారీ", "పురుగుమందు",
        "दवाई", "दवा", "छिड़काव", "स्प्रे", "फवारणी", "औषध",
    ],
    "irrigate": [
        "irrigate", "irrigation", "water", "watering", "neellu", "neeru", "paani", "pani",
        "pettabo", "pettacha", "sinchai", "bharna",
        "నీళ్ళు", "నీరు", "తడి", "पानी", "सिंचाई", "पाणी",
    ],
    "harvest": [
        "harvest", "harvesting", "kotha", "koyyacha", "koyali", "katayi", "kaat",
        "kadhani", "kapni", "picking", "pluck",
        "కోత", "కోయొచ్చా", "कटाई", "कापणी", "काढणी",
    ],
    "rain_check": [
        "rain", "raining", "weather", "forecast", "varsham", "padutunda", "vastunda",
        "barish", "barsat", "mausam", "paus", "padel", "havaman",
        "వర్షం", "వాతావరణం", "పడుతుందా", "వస్తుందా",
        "बारिश", "मौसम", "पाऊस", "हवामान",
    ],
}

# Well-known Indian agricultural towns/villages for fast matching
KNOWN_VILLAGES: Dict[str, str] = {
    "guntur": "Guntur", "గుంటూరు": "Guntur", "गुंटूर": "Guntur",
    "warangal": "Warangal", "వరంగల్": "Warangal", "वारंगल": "Warangal",
    "kurnool": "Kurnool", "కర్నూలు": "Kurnool",
    "vijayawada": "Vijayawada", "విజయవాడ": "Vijayawada",
    "khammam": "Khammam", "ఖమ్మం": "Khammam",
    "nizamabad": "Nizamabad", "నిజామాబాద్": "Nizamabad",
    "karimnagar": "Karimnagar", "కరీంనగర్": "Karimnagar",
    "nalgonda": "Nalgonda", "నల్గొండ": "Nalgonda",
    "anantapur": "Anantapur", "అనంతపురం": "Anantapur",
    "nellore": "Nellore", "నెల్లూరు": "Nellore",
    "ongole": "Ongole", "ఒంగోలు": "Ongole",
    "tenali": "Tenali", "తెనాలి": "Tenali",
    "nagpur": "Nagpur", "नागपुर": "Nagpur",
    "nashik": "Nashik", "नाशिक": "Nashik",
    "pune": "Pune", "पुणे": "Pune",
    "amravati": "Amravati", "अमरावती": "Amravati",
    "akola": "Akola", "अकोला": "Akola",
    "solapur": "Solapur", "सोलापूर": "Solapur",
    "indore": "Indore", "इंदौर": "Indore",
    "ujjain": "Ujjain", "उज्जैन": "Ujjain",
    "bhopal": "Bhopal", "भोपाल": "Bhopal",
    "jabalpur": "Jabalpur", "जबलपुर": "Jabalpur",
    "raipur": "Raipur", "रायपुर": "Raipur",
    "hyderabad": "Hyderabad", "హైదరాబాద్": "Hyderabad",
}


def extract_crop(text: str) -> Optional[str]:
    lower = text.lower()
    # Check multi-word synonyms first, then single words
    for key, canonical in sorted(CROP_SYNONYMS.items(), key=lambda x: -len(x[0])):
        if key in lower:
            return canonical
    return None


def extract_village(text: str) -> Optional[str]:
    lower = text.lower()
    for key, canonical in KNOWN_VILLAGES.items():
        if key in lower:
            return canonical

    # Pattern-based extraction for arbitrary village names:
    # e.g., "from Adilabad", "Nenu Tenali nundi", "Main Sehore se", "Mi Satara madhun"
    patterns = [
        r"(?:from|village|at|in)\s+([a-zA-Z]{3,20})",
        r"([a-zA-Z]{3,20})\s+(?:nundi|ninchi|lo|se|madhun|gaon)",
    ]
    stopwords = {"nenu", "main", "mi", "i", "am", "my", "crop", "mirchi", "thota", "village"}
    for pat in patterns:
        match = re.search(pat, text, flags=re.IGNORECASE)
        if match:
            candidate = match.group(1).strip()
            if candidate.lower() not in stopwords:
                return candidate.title()
    return None


def parse_onboarding(text: str) -> Dict[str, Any]:
    """Parse spoken onboarding such as 'Nenu Guntur nundi, mirchi pantanu'."""
    village = extract_village(text)
    crop = extract_crop(text)
    confidence = 0.0
    if village and crop:
        confidence = 0.95
    elif village or crop:
        confidence = 0.55
    return {
        "village": village,
        "crop": crop,
        "confidence": confidence,
        "complete": bool(village and crop),
    }


def parse_query(
    text: str,
    default_village: Optional[str] = None,
    default_crop: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Parse a farmer's spoken weather/crop query with confidence scoring.
    If confidence < 0.70 or action is ambiguous, marks needs_clarification=True.
    """
    lower = text.lower().strip()
    if not lower:
        return {
            "village": default_village,
            "crop": default_crop,
            "intent": None,
            "confidence": 0.0,
            "needs_clarification": True,
            "clarification_options": ["spray", "irrigate"],
        }

    village = extract_village(text) or default_village
    crop = extract_crop(text) or default_crop

    # Score each intent by keyword hits
    scores: Dict[str, int] = {k: 0 for k in ACTION_KEYWORDS}
    for intent, keywords in ACTION_KEYWORDS.items():
        for kw in keywords:
            if kw in lower:
                scores[intent] += 1

    # Prioritize specific crop actions (spray / irrigate / harvest) over generic rain_check
    specific_intents = ["spray", "irrigate", "harvest"]
    best_specific = max(specific_intents, key=lambda k: scores[k])

    if scores[best_specific] > 0:
        intent = best_specific
        confidence = 0.92 if (crop and village) else 0.78
    elif scores["rain_check"] > 0:
        # Farmer asked about rain, but didn't specify spray vs irrigate vs harvest
        intent = "rain_check"
        # If they explicitly only asked about rain/weather, give weather + high confidence
        # unless the text is super short/ambiguous
        confidence = 0.85 if len(lower.split()) >= 2 else 0.60
    else:
        intent = None
        confidence = 0.35

    needs_clarification = confidence < 0.70 or intent is None

    return {
        "village": village or "Guntur",
        "crop": crop or "Chili",
        "intent": intent or "spray",
        "confidence": round(confidence, 2),
        "needs_clarification": needs_clarification,
        "clarification_options": ["spray", "irrigate"],
    }
