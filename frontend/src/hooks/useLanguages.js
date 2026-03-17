import { useState, useEffect } from "react"

export function useLanguages(apiBase) {
  const [languages, setLanguages] = useState([
    { code: "auto", name: "Detect language" },
    { code: "en", name: "English" },
    { code: "es", name: "Spanish" },
  ])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    async function fetchLanguages() {
      try {
        const response = await fetch(`${apiBase}/api/languages`)
        if (response.ok) {
          const data = await response.json()
          setLanguages(data)
        }
      } catch (error) {
        console.error("Failed to load languages:", error)
      } finally {
        setLoading(false)
      }
    }
    fetchLanguages()
  }, [apiBase])

  return { languages, loading }
}
