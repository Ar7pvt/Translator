import "./StatusBar.css"

export default function StatusBar({ message }) {
  return (
    <div className="status-bar" role="status" aria-live="polite">
      <span>{message}</span>
    </div>
  )
}
