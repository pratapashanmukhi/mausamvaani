export const SPEECH_LANG_MAP = {
  te: 'te-IN',
  hi: 'hi-IN',
  mr: 'mr-IN',
  en: 'en-IN',
}

let currentAudio = null

export function stopSpeaking() {
  if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
    window.speechSynthesis.cancel()
  }
  if (currentAudio) {
    currentAudio.pause()
    currentAudio = null
  }
}

/**
 * Speak text in the selected Indian language.
 * Uses browser speechSynthesis when a matching voice is installed,
 * and falls back to /api/tts (gTTS) so Telugu/Hindi/Marathi always play clearly.
 */
export async function speakText(text, lang = 'te') {
  if (!text) return
  stopSpeaking()

  const bcp47 = SPEECH_LANG_MAP[lang] || 'en-IN'
  const synth = typeof window !== 'undefined' ? window.speechSynthesis : null

  if (synth) {
    const voices = synth.getVoices()
    const hasNativeVoice = voices.some(
      (v) => v.lang.toLowerCase().startsWith(lang) || v.lang.toLowerCase() === bcp47.toLowerCase()
    )

    if (hasNativeVoice || lang === 'en') {
      return new Promise((resolve) => {
        const utter = new SpeechSynthesisUtterance(text)
        utter.lang = bcp47
        utter.rate = 0.96
        const matched = voices.find((v) => v.lang.toLowerCase().startsWith(lang))
        if (matched) utter.voice = matched
        utter.onend = () => resolve()
        utter.onerror = () => resolve()
        synth.speak(utter)
      })
    }
  }

  // Fallback to backend gTTS audio stream
  try {
    const res = await fetch('/api/tts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, lang }),
    })
    if (!res.ok) return
    const blob = await res.blob()
    const url = URL.createObjectURL(blob)
    currentAudio = new Audio(url)
    await currentAudio.play()
  } catch {
    // Silent fallback if audio playback is blocked by browser autoplay policy
  }
}

/**
 * Sample ambient mic level briefly using Web Audio API with noiseSuppression enabled.
 * Flags excessive background noise (wind / tractor / crowd) so the user can move closer.
 */
export async function checkAmbientNoise() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    return { noisy: false, rms: 0 }
  }
  let stream
  let ctx
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      audio: { noiseSuppression: true, echoCancellation: true, autoGainControl: true },
    })
    const AudioCtx = window.AudioContext || window.webkitAudioContext
    ctx = new AudioCtx()
    const source = ctx.createMediaStreamSource(stream)
    const analyser = ctx.createAnalyser()
    analyser.fftSize = 512
    source.connect(analyser)

    const buffer = new Uint8Array(analyser.frequencyBinCount)
    await new Promise((r) => setTimeout(r, 250))
    analyser.getByteTimeDomainData(buffer)

    let sumSq = 0
    for (let i = 0; i < buffer.length; i++) {
      const normalized = (buffer[i] - 128) / 128
      sumSq += normalized * normalized
    }
    const rms = Math.sqrt(sumSq / buffer.length)
    return { noisy: rms > 0.28, rms }
  } catch {
    return { noisy: false, rms: 0 }
  } finally {
    if (stream) stream.getTracks().forEach((t) => t.stop())
    if (ctx && ctx.state !== 'closed') ctx.close().catch(() => {})
  }
}

/**
 * Start Web Speech API recognition in the selected language.
 */
export function startSpeechRecognition({ lang = 'te', onResult, onError, onEnd }) {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
  if (!SpeechRecognition) {
    onError?.('unsupported')
    return null
  }

  const recognition = new SpeechRecognition()
  recognition.lang = SPEECH_LANG_MAP[lang] || 'te-IN'
  recognition.interimResults = false
  recognition.maxAlternatives = 1

  recognition.onresult = (event) => {
    const transcript = event.results?.[0]?.[0]?.transcript || ''
    onResult?.(transcript)
  }
  recognition.onerror = (event) => {
    onError?.(event.error || 'recognition_error')
  }
  recognition.onend = () => {
    onEnd?.()
  }

  recognition.start()
  return recognition
}
