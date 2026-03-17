import { useState, useRef, useEffect } from "react"
import Header from "./components/Header"
import LanguageSelector from "./components/LanguageSelector"
import RecordButton from "./components/RecordButton"
import TranscriptPanel from "./components/TranscriptPanel"
import Controls from "./components/Controls"
import TextInput from "./components/TextInput"
import StatusBar from "./components/StatusBar"
import { useLanguages } from "./hooks/useLanguages"
import { useStreamingRecorder } from "./hooks/useStreamingRecorder"
import { useTextTranslation } from "./hooks/useTextTranslation"
import "./App.css"

const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000"

function App() {
  const [sourceLanguage, setSourceLanguage] = useState("auto")
  const [targetLanguage, setTargetLanguage] = useState("es")
  const [mode, setMode] = useState("stream") // stream or batch
  const [localOnly, setLocalOnly] = useState(true)
  const [autoPlay, setAutoPlay] = useState(true)
  const [sourceTranscript, setSourceTranscript] = useState("")
  const [targetTranscript, setTargetTranscript] = useState("")
  const [history, setHistory] = useState([])
  const [statusMessage, setStatusMessage] = useState("Ready")

  const audioRef = useRef(null)

  const { languages, loading: langLoading } = useLanguages(API_BASE)

  const {
    isRecording,
    isProcessing,
    error: recorderError,
    startRecording,
    stopRecording,
  } = useStreamingRecorder({
    apiBase: API_BASE,
    sourceLanguage,
    targetLanguage,
    mode,
    localOnly,
    onSourceTranscript: (text) => {
      setSourceTranscript((prev) => prev + " " + text)
    },
    onTargetTranscript: (text) => {
      setTargetTranscript((prev) => prev + " " + text)
    },
    onTargetAudio: (audioBlob) => {
      if (autoPlay && audioRef.current) {
        const url = URL.createObjectURL(audioBlob)
        audioRef.current.src = url
        audioRef.current.play()
      }
    },
    onStatus: setStatusMessage,
  })

  const {
    translateText,
    isLoading: translatingText,
    error: translateError,
  } = useTextTranslation(API_BASE)

  const handleRecord = () => {
    if (isRecording) {
      stopRecording()
    } else {
      clearTranscripts()
      startRecording()
    }
  }

  const handleTextTranslate = async (text) => {
    setStatusMessage("Translating text...")
    const result = await translateText(text, sourceLanguage, targetLanguage, autoPlay)
    if (result) {
      setSourceTranscript(text)
      setTargetTranscript(result.translatedText)
      if (result.audioBlob && autoPlay && audioRef.current) {
        const url = URL.createObjectURL(result.audioBlob)
        audioRef.current.src = url
        audioRef.current.play()
      }
      setStatusMessage("Text translated")
    } else {
      setStatusMessage("Translation failed")
    }
  }

  const clearTranscripts = () => {
    setSourceTranscript("")
    setTargetTranscript("")
  }

  const saveToHistory = () => {
    if (sourceTranscript.trim() || targetTranscript.trim()) {
      setHistory((prev) => [
        ...prev,
        {
          timestamp: new Date().toLocaleTimeString(),
          source: sourceTranscript.trim(),
          target: targetTranscript.trim(),
        },
      ])
      clearTranscripts()
    }
  }

  const exportTranscripts = () => {
    const data = history
      .map(
        (item) =>
          `[${item.timestamp}]\nSource: ${item.source}\nTarget: ${item.target}\n`
      )
      .join("\n")
    const blob = new Blob([data], { type: "text/plain" })
    const url = URL.createObjectURL(blob)
    const a = document.createElement("a")
    a.href = url
    a.download = "translation_history.txt"
    a.click()
    URL.revokeObjectURL(url)
  }

  useEffect(() => {
    if (recorderError) {
      setStatusMessage(`Error: ${recorderError}`)
    }
    if (translateError) {
      setStatusMessage(`Error: ${translateError}`)
    }
  }, [recorderError, translateError])

  return (
    <div className="app">
      <Header />
      <main className="main">
        <section className="config-section">
          <LanguageSelector
            label="Source language"
            languages={languages}
            value={sourceLanguage}
            onChange={setSourceLanguage}
            disabled={isRecording || langLoading}
          />
          <RecordButton
            isRecording={isRecording}
            isProcessing={isProcessing}
            onClick={handleRecord}
            disabled={langLoading}
          />
          <LanguageSelector
            label="Target language"
            languages={languages}
            value={targetLanguage}
            onChange={setTargetLanguage}
            disabled={isRecording || langLoading}
          />
        </section>

        <section className="transcript-section">
          <TranscriptPanel
            title="Source Transcript"
            transcript={sourceTranscript}
            lang={sourceLanguage}
          />
          <TranscriptPanel
            title="Translated Transcript"
            transcript={targetTranscript}
            lang={targetLanguage}
          />
        </section>

        <section className="text-input-section">
          <TextInput
            onTranslate={handleTextTranslate}
            disabled={isRecording || translatingText}
          />
        </section>

        <Controls
          mode={mode}
          setMode={setMode}
          localOnly={localOnly}
          setLocalOnly={setLocalOnly}
          autoPlay={autoPlay}
          setAutoPlay={setAutoPlay}
          onClear={clearTranscripts}
          onSave={saveToHistory}
          onExport={exportTranscripts}
          disabled={isRecording}
        />

        <StatusBar message={statusMessage} />
      </main>

      <audio ref={audioRef} hidden />
    </div>
  )
}

export default App
