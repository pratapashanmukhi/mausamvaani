from typing import Dict, Any, Tuple
import httpx

# Pre-seeded coordinates for major Indian agricultural towns (instant lookup, works offline too)
VILLAGE_COORDS: Dict[str, Tuple[float, float]] = {
    "Guntur": (16.3067, 80.4365),
    "Warangal": (17.9689, 79.5941),
    "Kurnool": (15.8281, 78.0373),
    "Vijayawada": (16.5062, 80.6480),
    "Khammam": (17.2473, 80.1514),
    "Nizamabad": (18.6725, 78.0941),
    "Karimnagar": (18.4386, 79.1288),
    "Nalgonda": (17.0575, 79.2684),
    "Anantapur": (14.6819, 77.6006),
    "Nellore": (14.4426, 79.9865),
    "Ongole": (15.5057, 80.0499),
    "Tenali": (16.2428, 80.6433),
    "Nagpur": (21.1458, 79.0882),
    "Nashik": (19.9975, 73.7898),
    "Pune": (18.5204, 73.8567),
    "Amravati": (20.9374, 77.7796),
    "Akola": (20.7002, 77.0082),
    "Solapur": (17.6599, 75.9064),
    "Indore": (22.7196, 75.8577),
    "Ujjain": (23.1765, 75.7885),
    "Bhopal": (23.2599, 77.4126),
    "Jabalpur": (23.1815, 79.9864),
    "Raipur": (21.2514, 81.6296),
    "Hyderabad": (17.3850, 78.4867),
}


async def geocode_village(village: str) -> Tuple[float, float, str]:
    """Resolve village name to (lat, lon, resolved_name) without any API key."""
    clean = village.strip().title()
    if clean in VILLAGE_COORDS:
        lat, lon = VILLAGE_COORDS[clean]
        return lat, lon, clean

    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            resp = await client.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": clean, "count": 1, "language": "en", "format": "json"},
            )
            data = resp.json()
            results = data.get("results") or []
            if results:
                top = results[0]
                return float(top["latitude"]), float(top["longitude"]), top.get("name", clean)
    except Exception:
        pass

    # Safe fallback to Guntur if offline or unknown
    return 16.3067, 80.4365, clean


def _demo_weather(village: str, scenario: str) -> Dict[str, Any]:
    """Deterministic weather profiles for demo recording & offline fallback."""
    if scenario == "rain_risk":
        return {
            "source": "demo_rain_risk",
            "village": village,
            "rain_prob_12h": 72,
            "wind_speed_kmh": 18,
            "humidity_pct": 84,
            "temp_c": 27,
            "condition": "Heavy Rain Expected Tonight",
            "forecast_3day": [
                {"day": "Today", "icon": "rain", "rain_prob": 72, "temp_max": 29, "temp_min": 22},
                {"day": "Tomorrow", "icon": "partly_cloudy", "rain_prob": 35, "temp_max": 31, "temp_min": 23},
                {"day": "Day 3", "icon": "sun", "rain_prob": 10, "temp_max": 33, "temp_min": 23},
            ],
        }
    return {
        "source": "demo_clear_window",
        "village": village,
        "rain_prob_12h": 10,
        "wind_speed_kmh": 8,
        "humidity_pct": 52,
        "temp_c": 31,
        "condition": "Clear & Calm Window",
        "forecast_3day": [
            {"day": "Today", "icon": "sun", "rain_prob": 10, "temp_max": 32, "temp_min": 21},
            {"day": "Tomorrow", "icon": "sun", "rain_prob": 15, "temp_max": 33, "temp_min": 22},
            {"day": "Day 3", "icon": "partly_cloudy", "rain_prob": 20, "temp_max": 32, "temp_min": 22},
        ],
    }


def _wmo_to_icon(code: int, rain_prob: int) -> str:
    if rain_prob >= 50 or code >= 51:
        return "rain"
    if code in (1, 2, 3) or rain_prob >= 25:
        return "partly_cloudy"
    return "sun"


async def get_hyperlocal_weather(village: str, scenario: str = "live") -> Dict[str, Any]:
    """
    Fetch real-time 12-hour hyperlocal weather from Open-Meteo (zero API keys).
    Supports scenario='live' | 'rain_risk' | 'clear_window'.
    """
    if scenario in ("rain_risk", "clear_window"):
        return _demo_weather(village, scenario)

    lat, lon, resolved_name = await geocode_village(village)

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "hourly": "precipitation_probability,wind_speed_10m,relative_humidity_2m,temperature_2m",
                    "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                    "forecast_days": 3,
                    "timezone": "Asia/Kolkata",
                },
            )
            data = resp.json()

        hourly = data.get("hourly", {})
        rain_probs = hourly.get("precipitation_probability", [15])[:12]
        winds = hourly.get("wind_speed_10m", [8])[:12]
        humidities = hourly.get("relative_humidity_2m", [55])[:12]
        temps = hourly.get("temperature_2m", [30])[:12]

        max_rain = int(max(rain_probs) if rain_probs else 15)
        max_wind = int(round(max(winds) if winds else 8))
        avg_humidity = int(round(sum(humidities) / len(humidities))) if humidities else 55
        current_temp = int(round(temps[0])) if temps else 30

        daily = data.get("daily", {})
        d_codes = daily.get("weather_code", [0, 0, 0])
        d_max = daily.get("temperature_2m_max", [32, 32, 32])
        d_min = daily.get("temperature_2m_min", [22, 22, 22])
        d_rain = daily.get("precipitation_probability_max", [10, 15, 20])
        day_labels = ["Today", "Tomorrow", "Day 3"]

        forecast_3day = []
        for i in range(min(3, len(day_labels))):
            r_p = int(d_rain[i]) if i < len(d_rain) and d_rain[i] is not None else 15
            w_c = int(d_codes[i]) if i < len(d_codes) and d_codes[i] is not None else 0
            forecast_3day.append({
                "day": day_labels[i],
                "icon": _wmo_to_icon(w_c, r_p),
                "rain_prob": r_p,
                "temp_max": int(round(d_max[i])) if i < len(d_max) else 32,
                "temp_min": int(round(d_min[i])) if i < len(d_min) else 22,
            })

        condition = (
            "Rain Likely in Next 12h"
            if max_rain > 40
            else ("High Wind Alert" if max_wind > 15 else "Clear & Calm Window")
        )

        return {
            "source": "open-meteo-live",
            "village": resolved_name,
            "rain_prob_12h": max_rain,
            "wind_speed_kmh": max_wind,
            "humidity_pct": avg_humidity,
            "temp_c": current_temp,
            "condition": condition,
            "forecast_3day": forecast_3day,
        }
    except Exception:
        # Graceful offline fallback
        fallback = _demo_weather(resolved_name, "clear_window")
        fallback["source"] = "offline_fallback"
        return fallback
