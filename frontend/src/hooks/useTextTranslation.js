import { useState } from "react"

export function useTextTranslation(apiBase) {
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)

  const translateText = async (text, sourceLanguage, targetLanguage, generateAudio = false) => {
    setIsLoading(true)
    setError(null)

    try {
      const response = await fetch(`${apiBase}/api/translate_text`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text,
          source_language: sourceLanguage,
          target_language: targetLanguage,
          generate_audio: generateAudio,
        }),
      })

      if (response.ok) {
        const data = await response.json()
        const result = {
          translatedText: data.translated_text,
          audioBlob: data.audio_base64
            ? base64ToBlob(data.audio_base64, "audio/mpeg")
            : null,
        }
        setIsLoading(false)
        return result
      } else {
        throw new Error("Translation failed")
      }
    } catch (err) {
      setError(err.message)
      setIsLoading(false)
      return null
    }
  }

  return { translateText, isLoading, error }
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
