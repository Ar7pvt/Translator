import { useState, useRef } from "react"

const WS_URL = import.meta.env.VITE_WS_URL || "ws://localhost:8000/ws/stream"

export function useStreamingRecorder({
  apiBase,
  sourceLanguage,
  targetLanguage,
  mode,
  localOnly,
  onSourceTranscript,
  onTargetTranscript,
  onTargetAudio,
  onStatus,
}) {
  const [isRecording, setIsRecording] = useState(false)
  const [isProcessing, setIsProcessing] = useState(false)
  const [error, setError] = useState(null)

  const mediaRecorderRef = useRef(null)
  const audioContextRef = useRef(null)
  const websocketRef = useRef(null)
  const streamRef = useRef(null)
  const recognitionRef = useRef(null)

  const startRecording = async () => {
    setError(null)
    setIsProcessing(true)
    onStatus("Requesting microphone access...")

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      streamRef.current = stream

      if (localOnly) {
        startLocalRecognition(stream)
      } else if (mode === "stream") {
        await startStreamingToBackend(stream)
      } else {
        startBatchRecording(stream)
      }

      setIsRecording(true)
      setIsProcessing(false)
      onStatus("Recording...")
    } catch (err) {
      setError(err.message || "Microphone access denied")
      setIsProcessing(false)
      onStatus("Error")
    }
  }

  const stopRecording = () => {
    setIsRecording(false)
    onStatus("Processing...")

    if (recognitionRef.current) {
      recognitionRef.current.stop()
      recognitionRef.current = null
    }

    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
      mediaRecorderRef.current.stop()
    }

    if (websocketRef.current) {
      websocketRef.current.close()
      websocketRef.current = null
    }

    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop())
      streamRef.current = null
    }

    if (audioContextRef.current) {
      audioContextRef.current.close()
      audioContextRef.current = null
    }

    onStatus("Stopped")
  }

  // Local-only using Web Speech API
  const startLocalRecognition = (stream) => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SpeechRecognition) {
      setError("Web Speech API not supported in this browser")
      stopRecording()
      return
    }

    const recognition = new SpeechRecognition()
    recognition.continuous = true
    recognition.interimResults = true
    recognition.lang = sourceLanguage === "auto" ? "en-US" : sourceLanguage

    recognition.onresult = (event) => {
      let interimTranscript = ""
      let finalTranscript = ""

      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcript = event.results[i][0].transcript
        if (event.results[i].isFinal) {
          finalTranscript += transcript + " "
        } else {
          interimTranscript += transcript
        }
      }

      if (finalTranscript) {
        onSourceTranscript(finalTranscript)
        translateLocalText(finalTranscript)
      }
    }

    recognition.onerror = (event) => {
      setError(`Recognition error: ${event.error}`)
    }

    recognition.start()
    recognitionRef.current = recognition
  }

  const translateLocalText = async (text) => {
    try {
      const response = await fetch(`${apiBase}/api/translate_text`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text,
          source_language: sourceLanguage,
          target_language: targetLanguage,
          generate_audio: true,
        }),
      })
      if (response.ok) {
        const data = await response.json()
        onTargetTranscript(data.translated_text)
        if (data.audio_base64) {
          const audioBlob = base64ToBlob(data.audio_base64, "audio/mpeg")
          onTargetAudio(audioBlob)
        }
      }
    } catch (err) {
      console.error("Translation failed:", err)
    }
  }

  // Streaming to backend via WebSocket
  const startStreamingToBackend = async (stream) => {
    const ws = new WebSocket(WS_URL)
    websocketRef.current = ws

    ws.onopen = () => {
      onStatus("Connected, streaming audio...")
      ws.send(
        JSON.stringify({
          type: "config",
          source_language: sourceLanguage,
          target_language: targetLanguage,
        })
      )

      setupAudioStreaming(stream, ws)
    }

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data)
      if (message.type === "source_transcript") {
        onSourceTranscript(message.text)
      } else if (message.type === "target_transcript") {
        onTargetTranscript(message.text)
      } else if (message.type === "target_audio") {
        const audioBlob = base64ToBlob(message.audio_base64, "audio/mpeg")
        onTargetAudio(audioBlob)
      } else if (message.type === "error") {
        setError(message.message)
      }
    }

    ws.onerror = () => {
      setError("WebSocket error")
    }

    ws.onclose = () => {
      onStatus("Disconnected")
    }
  }

  const setupAudioStreaming = (stream, ws) => {
    const audioContext = new AudioContext({ sampleRate: 16000 })
    audioContextRef.current = audioContext
    const source = audioContext.createMediaStreamSource(stream)
    const processor = audioContext.createScriptProcessor(4096, 1, 1)

    source.connect(processor)
    processor.connect(audioContext.destination)

    processor.onaudioprocess = (e) => {
      if (ws.readyState === WebSocket.OPEN) {
        const inputData = e.inputBuffer.getChannelData(0)
        const pcmData = convertFloat32ToInt16(inputData)
        ws.send(pcmData.buffer)
      }
    }
  }

  // Batch recording
  const startBatchRecording = (stream) => {
    const mediaRecorder = new MediaRecorder(stream)
    mediaRecorderRef.current = mediaRecorder
    const chunks = []

    mediaRecorder.ondataavailable = (e) => {
      chunks.push(e.data)
    }

    mediaRecorder.onstop = async () => {
      const audioBlob = new Blob(chunks, { type: "audio/webm" })
      await sendBatchAudio(audioBlob)
      onStatus("Processing complete")
    }

    mediaRecorder.start()
  }

  const sendBatchAudio = async (audioBlob) => {
    onStatus("Uploading audio for transcription...")
    const formData = new FormData()
    formData.append("audio", audioBlob)
    formData.append("source_language", sourceLanguage)
    formData.append("target_language", targetLanguage)

    try {
      const response = await fetch(`${apiBase}/api/batch_transcribe`, {
        method: "POST",
        body: formData,
      })
      if (response.ok) {
        const data = await response.json()
        onSourceTranscript(data.source_transcript)
        onTargetTranscript(data.target_transcript)
        if (data.audio_base64) {
          const ttsBlob = base64ToBlob(data.audio_base64, "audio/mpeg")
          onTargetAudio(ttsBlob)
        }
      } else {
        setError("Batch transcription failed")
      }
    } catch (err) {
      setError(err.message)
    }
  }

  return { isRecording, isProcessing, error, startRecording, stopRecording }
}

// Helper functions
function convertFloat32ToInt16(buffer) {
  const l = buffer.length
  const int16Array = new Int16Array(l)
  for (let i = 0; i < l; i++) {
    int16Array[i] = Math.max(-1, Math.min(1, buffer[i])) * 0x7fff
  }
  return int16Array
}

function base64ToBlob(base64, mimeType) {
  const byteCharacters = atob(base64)
  const byteNumbers = new Array(byteCharacters.length)
  for (let i = 0; i < byteCharacters.length; i++) {
    byteNumbers[i] = byteCharacters.charCodeAt(i)
  }
  const byteArray = new Uint8Array(byteNumbers)
  return new Blob([byteArray], { type: mimeType })
}
