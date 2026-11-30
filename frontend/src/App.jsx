import React, { useState, useEffect, useRef } from 'react'
import {
  Mic,
  MicOff,
  Volume2,
  Bell,
  BellRing,
  MapPin,
  Sprout,
  CloudRain,
  Sun,
  CloudSun,
  Wind,
  Droplets,
  AlertTriangle,
  CheckCircle2,
  XCircle,
  RotateCcw,
} from 'lucide-react'
import { speakText, stopSpeaking, checkAmbientNoise, startSpeechRecognition } from './voice'

const LANGUAGES = [
  { code: 'te', label: 'తెలుగు', short: 'TE' },
  { code: 'hi', label: 'हिंदी', short: 'HI' },
  { code: 'mr', label: 'मराठी', short: 'MR' },
  { code: 'en', label: 'English', short: 'EN' },
]

const ONBOARDING_PROMPT = {
  te: 'నమస్కారం! మీ ఊరి పేరు మరియు ప్రధాన పంట పేరు చెప్పండి.',
  hi: 'नमस्कार! शुरू करने के लिए अपने गाँव का नाम और मुख्य फसल बताएं।',
  mr: 'नमस्कार! सुरू करण्यासाठी तुमच्या गावाचे नाव आणि मुख्य पीक सांगा.',
  en: 'Namaskaram! Say your village name and main crop to begin.',
}

const ONBOARDING_SAMPLE = {
  te: 'Nenu Guntur nundi, mirchi pantanu',
  hi: 'Main Nagpur se hoon, kapas ugata hoon',
  mr: 'Mi Nashik madhun aahe, kanda lavto',
  en: 'I am from Guntur, I grow chili',
}

const NOISE_PROMPT = {
  te: 'ఇక్కడ గాలి లేదా శబ్దం ఎక్కువగా ఉంది — దయచేసి మైక్ దగ్గరగా వచ్చి మళ్ళీ చెప్పండి.',
  hi: 'यहाँ हवा या शोर ज़्यादा है — कृपया माइक के पास आकर दोबारा बोलें।',
  mr: 'येथे वारा किंवा आवाज जास्त आहे — कृपया माइकजवळ येऊन पुन्हा बोला.',
  en: 'It is a bit windy or noisy here — please move closer to the mic and repeat.',
}

const SAMPLE_QUERIES = [
  {
    lang: 'te',
    label: 'తెలుగు: మిర్చి మందు కొట్టొచ్చా?',
    text: 'Repu varsham padutunda? Mirchi thota ki mandu kottacha?',
  },
  {
    lang: 'hi',
    label: 'हिंदी: दवाई छिड़क सकते हैं?',
    text: 'Kya kal barish hogi? Kapas par dawai chhidak sakte hain?',
  },
  {
    lang: 'mr',
    label: 'मराठी: फवारणी करू का?',
    text: 'Udya paus padel ka? Kanda var favarni karu ka?',
  },
  {
    lang: 'en',
    label: 'EN: Safe to harvest?',
    text: 'Will it rain tomorrow? Can I harvest my chili crop?',
  },
]

const QUICK_ASK_BUTTONS = {
  te: [
    { id: 'rain_check', label: 'ఈరోజు వర్షం?', text: 'Repu varsham padutunda?', icon: CloudRain },
    { id: 'spray', label: 'మందు కొట్టొచ్చా?', text: 'Mirchi thota ki mandu kottacha?', icon: Droplets },
    { id: 'harvest', label: 'కోత కోయొచ్చా?', text: 'Mirchi kotha koyyacha?', icon: Sprout },
  ],
  hi: [
    { id: 'rain_check', label: 'आज बारिश?', text: 'Kya aaj barish hogi?', icon: CloudRain },
    { id: 'spray', label: 'दवाई छिड़कें?', text: 'Kya dawai chhidak sakte hain?', icon: Droplets },
    { id: 'harvest', label: 'कटाई करें?', text: 'Kya fasal ki katayi kar sakte hain?', icon: Sprout },
  ],
  mr: [
    { id: 'rain_check', label: 'आज पाऊस?', text: 'Aaj paus padel ka?', icon: CloudRain },
    { id: 'spray', label: 'फवारणी करावी?', text: 'Favarni karu ka?', icon: Droplets },
    { id: 'harvest', label: 'कापणी करावी?', text: 'Kadhani karu ka?', icon: Sprout },
  ],
  en: [
    { id: 'rain_check', label: 'Rain Today?', text: 'Will it rain today?', icon: CloudRain },
    { id: 'spray', label: 'Safe to Spray?', text: 'Can I spray pesticide today?', icon: Droplets },
    { id: 'harvest', label: 'Harvest Alert?', text: 'Is it safe to harvest today?', icon: Sprout },
  ],
}

function WeatherIcon({ icon, className = 'w-6 h-6' }) {
  if (icon === 'rain') return <CloudRain className={`${className} text-blue-700`} />
  if (icon === 'partly_cloudy') return <CloudSun className={`${className} text-amber-600`} />
  return <Sun className={`${className} text-amber-500`} />
}

export default function App() {
  const [lang, setLang] = useState('te')
  const [scenario, setScenario] = useState('live')
  const [onboarded, setOnboarded] = useState(false)
  const [village, setVillage] = useState('Guntur')
  const [crop, setCrop] = useState('Chili')

  const [isListening, setIsListening] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [transcript, setTranscript] = useState('')
  const [noiseWarning, setNoiseWarning] = useState(false)
  const [speechFailCount, setSpeechFailCount] = useState(0)

  const [clarification, setClarification] = useState(null)
  const [decision, setDecision] = useState(null)
  const [weather, setWeather] = useState(null)
  const [reminderSaved, setReminderSaved] = useState(false)

  const recognitionRef = useRef(null)

  // Fetch initial 3-day weather strip for header context
  useEffect(() => {
    fetch(`/api/weather?village=${encodeURIComponent(village)}&scenario=${scenario}`)
      .then((r) => r.json())
      .then((data) => setWeather(data))
      .catch(() => {})
  }, [village, scenario])

  const handleLanguageChange = (newLang) => {
    setLang(newLang)
    stopSpeaking()
  }

  const runOnboarding = async (spokenText) => {
    setIsLoading(true)
    setTranscript(spokenText)
    setNoiseWarning(false)
    try {
      const res = await fetch('/api/onboard', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: spokenText, lang }),
      })
      const data = await res.json()
      setVillage(data.village)
      setCrop(data.crop)
      setOnboarded(true)
      setSpeechFailCount(0)
      speakText(data.spoken_text, lang)
    } catch {
      setOnboarded(true)
    } finally {
      setIsLoading(false)
    }
  }

  const runQuery = async (spokenText, queryLang = lang, forcedIntent = null) => {
    setIsLoading(true)
    setTranscript(spokenText)
    setNoiseWarning(false)
    setClarification(null)
    setReminderSaved(false)

    try {
      const res = await fetch('/api/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          text: spokenText,
          lang: queryLang,
          village,
          crop,
          scenario,
          forced_intent: forcedIntent,
        }),
      })
      const data = await res.json()

      if (data.needs_clarification) {
        setClarification({
          spoken_text: data.spoken_text,
          options: data.clarification_options,
          original_text: spokenText,
        })
        setDecision(null)
        speakText(data.spoken_text, queryLang)
      } else {
        setDecision(data.decision)
        setWeather(data.weather)
        setSpeechFailCount(0)
        speakText(data.decision.spoken_text, queryLang)
      }
    } catch {
      setSpeechFailCount((c) => c + 1)
    } finally {
      setIsLoading(false)
    }
  }

  const handleMicPress = async () => {
    if (isListening) {
      recognitionRef.current?.stop()
      setIsListening(false)
      return
    }

    stopSpeaking()
    setNoiseWarning(false)

    // Step 1: Check ambient background noise before capturing speech
    const { noisy } = await checkAmbientNoise()
    if (noisy) {
      setNoiseWarning(true)
      speakText(NOISE_PROMPT[lang] || NOISE_PROMPT.en, lang)
      return
    }

    setIsListening(true)
    recognitionRef.current = startSpeechRecognition({
      lang,
      onResult: (text) => {
        setIsListening(false)
        if (!text.trim()) {
          setSpeechFailCount((c) => c + 1)
          return
        }
        if (!onboarded) {
          runOnboarding(text)
        } else {
          runQuery(text, lang)
        }
      },
      onError: () => {
        setIsListening(false)
        setSpeechFailCount((c) => c + 1)
      },
      onEnd: () => {
        setIsListening(false)
      },
    })
  }

  const handleSetReminder = async () => {
    setReminderSaved(true)
    if ('Notification' in window && Notification.permission === 'default') {
      await Notification.requestPermission().catch(() => {})
    }
  }

  const resetOnboarding = () => {
    stopSpeaking()
    setOnboarded(false)
    setDecision(null)
    setClarification(null)
    setTranscript('')
    setSpeechFailCount(0)
    speakText(ONBOARDING_PROMPT[lang], lang)
  }

  return (
    <div className="min-h-screen flex flex-col max-w-md mx-auto bg-[#F4F1EA] border-x border-[#E2DDD3] shadow-sm relative">
      {/* Top Bar: Brand + Language + Scenario */}
      <header className="bg-white border-b border-[#E2DDD3] px-4 pt-3 pb-2.5 sticky top-0 z-20">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-[#15803D] text-white flex items-center justify-center font-extrabold text-sm">
              MV
            </div>
            <div>
              <h1 className="text-base font-extrabold tracking-tight text-[#1C1917] leading-none">
                MausamVaani
              </h1>
              <p className="text-[11px] font-medium text-[#57534E] mt-0.5">
                Voice Crop &amp; Weather Advisor
              </p>
            </div>
          </div>

          {/* Language Switcher */}
          <div className="flex bg-[#F4F1EA] rounded-lg p-0.5 border border-[#E2DDD3]">
            {LANGUAGES.map((l) => (
              <button
                key={l.code}
                onClick={() => handleLanguageChange(l.code)}
                className={`px-2 py-1 text-xs font-bold rounded-md transition-colors ${
                  lang === l.code
                    ? 'bg-[#1C1917] text-white'
                    : 'text-[#57534E] hover:text-[#1C1917]'
                }`}
              >
                {l.short}
              </button>
            ))}
          </div>
        </div>

        {/* Village & Crop Chips + Demo Weather Mode */}
        <div className="mt-2.5 flex items-center justify-between gap-2">
          <div className="flex items-center gap-1.5 flex-wrap">
            <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-[#EFECE4] text-[#1C1917] text-xs font-bold border border-[#DFD9CC]">
              <MapPin className="w-3.5 h-3.5 text-[#15803D]" />
              {village}
            </span>
            <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-[#EFECE4] text-[#1C1917] text-xs font-bold border border-[#DFD9CC]">
              <Sprout className="w-3.5 h-3.5 text-[#15803D]" />
              {crop}
            </span>
            {onboarded && (
              <button
                onClick={resetOnboarding}
                title="Change village or crop"
                className="p-1 text-[#78716C] hover:text-[#1C1917]"
              >
                <RotateCcw className="w-3.5 h-3.5" />
              </button>
            )}
          </div>

          <select
            aria-label="Weather mode"
            value={scenario}
            onChange={(e) => setScenario(e.target.value)}
            className="text-[11px] font-semibold bg-white border border-[#D6D0C4] rounded-md px-2 py-1 text-[#44403C]"
          >
            <option value="live">Live Weather</option>
            <option value="rain_risk">Demo: Rain Risk</option>
            <option value="clear_window">Demo: Clear Sky</option>
          </select>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 px-4 pt-3 space-y-3">
        {/* Background Noise Banner */}
        {noiseWarning && (
          <div className="bg-[#FEF3C7] border-2 border-[#D97706] rounded-xl p-3 flex items-start gap-2.5">
            <AlertTriangle className="w-5 h-5 text-[#B45309] shrink-0 mt-0.5" />
            <div className="text-sm font-semibold text-[#78350F]">
              {NOISE_PROMPT[lang] || NOISE_PROMPT.en}
            </div>
          </div>
        )}

        {/* Transcript Pill */}
        {transcript && (
          <div className="bg-white border border-[#E2DDD3] rounded-xl px-3.5 py-2 text-xs text-[#44403C]">
            <span className="font-bold text-[#78716C] uppercase tracking-wider mr-1.5">You said:</span>
            <span className="font-semibold text-[#1C1917]">“{transcript}”</span>
          </div>
        )}

        {/* ONBOARDING CARD */}
        {!onboarded && (
          <section className="bg-white border-2 border-[#D6D0C4] rounded-2xl p-5 text-center space-y-4 shadow-sm">
            <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#DCFCE7] text-[#166534] text-xs font-bold">
              Step 1 · Voice Setup
            </div>
            <h2 className="text-lg font-extrabold text-[#1C1917] leading-snug">
              {ONBOARDING_PROMPT[lang]}
            </h2>
            <p className="text-xs text-[#57534E]">
              Tap the green mic below and say your village &amp; crop, or try the sample:
            </p>
            <div className="flex flex-col gap-2">
              <button
                onClick={() => speakText(ONBOARDING_PROMPT[lang], lang)}
                className="w-full py-2.5 px-3 rounded-xl border border-[#D6D0C4] bg-[#FAF8F4] text-xs font-bold text-[#1C1917] flex items-center justify-center gap-1.5"
              >
                <Volume2 className="w-4 h-4 text-[#15803D]" />
                Hear Greeting ({LANGUAGES.find((l) => l.code === lang)?.label})
              </button>
              <button
                onClick={() => runOnboarding(ONBOARDING_SAMPLE[lang])}
                className="w-full py-2.5 px-3 rounded-xl bg-[#15803D] text-white text-xs font-bold"
              >
                Try Sample: “{ONBOARDING_SAMPLE[lang]}”
              </button>
            </div>
          </section>
        )}

        {/* CLARIFICATION CARD (<70% confidence) */}
        {onboarded && clarification && (
          <section className="bg-[#FEF3C7] border-2 border-[#D97706] rounded-2xl p-5 space-y-3 shadow-sm">
            <div className="flex items-center gap-2 text-[#92400E] font-extrabold text-sm">
              <AlertTriangle className="w-5 h-5" />
              Quick Check
            </div>
            <p className="text-base font-bold text-[#1C1917] leading-snug">
              {clarification.spoken_text}
            </p>
            <div className="grid grid-cols-2 gap-2.5 pt-1">
              {clarification.options.map((opt) => (
                <button
                  key={opt.id}
                  onClick={() => runQuery(clarification.original_text, lang, opt.id)}
                  className="py-3 px-3 rounded-xl bg-white border-2 border-[#D97706] text-[#1C1917] font-extrabold text-sm hover:bg-[#FFFBEB]"
                >
                  {opt.label}
                </button>
              ))}
            </div>
          </section>
        )}

        {/* MAIN HIGH-CONTRAST DECISION CARD */}
        {onboarded && decision && (
          <section
            className={`rounded-2xl p-5 border-2 shadow-sm space-y-3.5 ${
              decision.color === 'red'
                ? 'bg-[#FEF2F2] border-[#B91C1C]'
                : 'bg-[#F0FDF4] border-[#15803D]'
            }`}
          >
            <div className="flex items-center justify-between">
              <span
                className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-extrabold tracking-wide uppercase text-white ${
                  decision.color === 'red' ? 'bg-[#B91C1C]' : 'bg-[#15803D]'
                }`}
              >
                {decision.color === 'red' ? (
                  <XCircle className="w-4 h-4" />
                ) : (
                  <CheckCircle2 className="w-4 h-4" />
                )}
                {decision.status}
              </span>
              <span className="text-xs font-bold text-[#57534E]">
                {weather?.source === 'open-meteo-live' ? 'Live 12h Forecast' : 'Demo Forecast'}
              </span>
            </div>

            <h2
              className={`text-xl font-extrabold leading-tight ${
                decision.color === 'red' ? 'text-[#991B1B]' : 'text-[#14532D]'
              }`}
            >
              {decision.headline}
            </h2>

            <p className="text-sm font-semibold text-[#1C1917] leading-relaxed">
              {decision.spoken_text}
            </p>

            {/* 12h Weather Metrics */}
            {weather && (
              <div className="grid grid-cols-3 gap-2 pt-1">
                <div className="bg-white/90 rounded-xl p-2 text-center border border-black/10">
                  <div className="text-[11px] font-bold text-[#57534E]">Rain (12h)</div>
                  <div className="text-base font-extrabold text-[#1C1917]">{weather.rain_prob_12h}%</div>
                </div>
                <div className="bg-white/90 rounded-xl p-2 text-center border border-black/10">
                  <div className="text-[11px] font-bold text-[#57534E] flex items-center justify-center gap-0.5">
                    <Wind className="w-3 h-3" /> Wind
                  </div>
                  <div className="text-base font-extrabold text-[#1C1917]">{weather.wind_speed_kmh} km/h</div>
                </div>
                <div className="bg-white/90 rounded-xl p-2 text-center border border-black/10">
                  <div className="text-[11px] font-bold text-[#57534E]">Humidity</div>
                  <div className="text-base font-extrabold text-[#1C1917]">{weather.humidity_pct}%</div>
                </div>
              </div>
            )}

            {/* Replay Audio + 1-Day Reminder */}
            <div className="grid grid-cols-2 gap-2.5 pt-1">
              <button
                onClick={() => speakText(decision.spoken_text, lang)}
                className="py-2.5 px-3 rounded-xl bg-white border border-[#D6D0C4] font-bold text-xs text-[#1C1917] flex items-center justify-center gap-1.5"
              >
                <Volume2 className="w-4 h-4 text-[#15803D]" />
                Replay Audio
              </button>
              <button
                onClick={handleSetReminder}
                className={`py-2.5 px-3 rounded-xl font-bold text-xs flex items-center justify-center gap-1.5 border ${
                  reminderSaved
                    ? 'bg-[#1C1917] text-white border-[#1C1917]'
                    : 'bg-white text-[#1C1917] border-[#D6D0C4]'
                }`}
              >
                {reminderSaved ? <BellRing className="w-4 h-4" /> : <Bell className="w-4 h-4" />}
                {reminderSaved ? 'Reminder Set' : '1-Day Reminder'}
              </button>
            </div>
          </section>
        )}

        {/* READY PROMPT (after onboarding, before first query) */}
        {onboarded && !decision && !clarification && (
          <section className="bg-white border border-[#E2DDD3] rounded-2xl p-5 text-center space-y-2">
            <h2 className="text-base font-extrabold text-[#1C1917]">
              Tap the mic and ask in your language
            </h2>
            <p className="text-xs text-[#57534E]">
              Ask about rain, pesticide spraying, watering, or harvesting for your{' '}
              <span className="font-bold text-[#1C1917]">{crop}</span> crop in{' '}
              <span className="font-bold text-[#1C1917]">{village}</span>.
            </p>
          </section>
        )}

        {/* 2-FAILURE FALLBACK: 3 Large Icon Quick-Ask Buttons */}
        {onboarded && speechFailCount >= 2 && (
          <section className="bg-white border-2 border-[#D6D0C4] rounded-2xl p-3.5 space-y-2">
            <div className="text-xs font-extrabold text-[#57534E] uppercase tracking-wider">
              Quick Tap Questions
            </div>
            <div className="grid grid-cols-3 gap-2">
              {(QUICK_ASK_BUTTONS[lang] || QUICK_ASK_BUTTONS.en).map((btn) => {
                const Icon = btn.icon
                return (
                  <button
                    key={btn.id}
                    onClick={() => runQuery(btn.text, lang, btn.id)}
                    className="flex flex-col items-center justify-center gap-1.5 p-3 rounded-xl bg-[#FAF8F4] border border-[#D6D0C4] hover:border-[#15803D] text-center"
                  >
                    <Icon className="w-6 h-6 text-[#15803D]" />
                    <span className="text-[11px] font-bold text-[#1C1917] leading-tight">
                      {btn.label}
                    </span>
                  </button>
                )
              })}
            </div>
          </section>
        )}

        {/* 3-DAY WEATHER STRIP */}
        {weather?.forecast_3day && (
          <section className="bg-white border border-[#E2DDD3] rounded-2xl p-3">
            <div className="text-[11px] font-extrabold text-[#78716C] uppercase tracking-wider mb-2">
              3-Day Outlook · {weather.village}
            </div>
            <div className="grid grid-cols-3 gap-2">
              {weather.forecast_3day.map((d) => (
                <div
                  key={d.day}
                  className="bg-[#FAF8F4] rounded-xl p-2 flex flex-col items-center text-center border border-[#EAE5DC]"
                >
                  <span className="text-[11px] font-bold text-[#57534E]">{d.day}</span>
                  <div className="my-1">
                    <WeatherIcon icon={d.icon} className="w-6 h-6" />
                  </div>
                  <span className="text-xs font-extrabold text-[#1C1917]">
                    {d.temp_max}° / {d.temp_min}°
                  </span>
                  <span className="text-[10px] font-semibold text-blue-700">
                    {d.rain_prob}% rain
                  </span>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* SAMPLE VOICE TRIGGER CHIPS (for quick evaluation & demo) */}
        {onboarded && (
          <section className="space-y-1.5 pt-1">
            <div className="text-[11px] font-bold text-[#78716C] uppercase tracking-wider">
              Sample Voice Queries (1-Tap Test)
            </div>
            <div className="flex flex-wrap gap-1.5">
              {SAMPLE_QUERIES.map((s) => (
                <button
                  key={s.lang}
                  onClick={() => {
                    setLang(s.lang)
                    runQuery(s.text, s.lang)
                  }}
                  className="px-2.5 py-1.5 rounded-lg bg-white border border-[#D6D0C4] text-xs font-semibold text-[#1C1917] hover:border-[#15803D]"
                >
                  {s.label}
                </button>
              ))}
            </div>
          </section>
        )}
      </main>

      {/* STICKY 80px BOTTOM MICROPHONE BAR */}
      <div className="sticky bottom-0 w-full bg-gradient-to-t from-[#F4F1EA] via-[#F4F1EA] to-transparent pt-3 pb-3 px-4 flex flex-col items-center z-30 pointer-events-none">
        <button
          onClick={handleMicPress}
          disabled={isLoading}
          aria-label="Speak to MausamVaani"
          className={`pointer-events-auto w-[80px] h-[80px] rounded-full flex items-center justify-center shadow-lg border-4 border-white transition-transform active:scale-95 ${
            isListening
              ? 'bg-[#B91C1C] text-white animate-pulse'
              : 'bg-[#15803D] text-white mic-pulse'
          }`}
        >
          {isListening ? <MicOff className="w-8 h-8" /> : <Mic className="w-8 h-8" />}
        </button>
        <span className="text-[11px] font-bold text-[#44403C] mt-1">
          {isLoading ? 'Checking weather...' : isListening ? 'Listening... tap to stop' : 'Tap & Speak'}
        </span>
      </div>
    </div>
  )
}
