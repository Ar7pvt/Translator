import { useState } from "react"
import "./TextInput.css"

export default function TextInput({ onTranslate, disabled }) {
  const [text, setText] = useState("")

  const handleSubmit = (e) => {
    e.preventDefault()
    if (text.trim()) {
      onTranslate(text.trim())
      setText("")
    }
  }

  return (
    <form className="text-input-form" onSubmit={handleSubmit}>
      <label htmlFor="manual-text-input" className="input-label">
        Or type text to translate:
      </label>
      <div className="input-row">
        <input
          id="manual-text-input"
          type="text"
          className="text-input"
          placeholder="Enter text here..."
          value={text}
          onChange={(e) => setText(e.target.value)}
          disabled={disabled}
        />
        <button type="submit" className="submit-button" disabled={disabled || !text.trim()}>
          Translate
        </button>
      </div>
    </form>
  )
}
