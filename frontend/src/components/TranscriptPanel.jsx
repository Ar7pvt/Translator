import "./TranscriptPanel.css"

export default function TranscriptPanel({ title, transcript, lang }) {
  return (
    <div className="transcript-panel">
      <h2 className="panel-title">{title}</h2>
      <div className="transcript-box" lang={lang} role="log" aria-live="polite">
        {transcript || <span className="placeholder">Transcript will appear here...</span>}
      </div>
    </div>
  )
}
