import "./Controls.css"

export default function Controls({
  mode,
  setMode,
  localOnly,
  setLocalOnly,
  autoPlay,
  setAutoPlay,
  onClear,
  onSave,
  onExport,
  disabled,
}) {
  return (
    <div className="controls">
      <div className="control-group">
        <label className="control-label">
          <input
            type="radio"
            name="mode"
            value="stream"
            checked={mode === "stream"}
            onChange={(e) => setMode(e.target.value)}
            disabled={disabled}
          />
          <span>Real-time streaming</span>
        </label>
        <label className="control-label">
          <input
            type="radio"
            name="mode"
            value="batch"
            checked={mode === "batch"}
            onChange={(e) => setMode(e.target.value)}
            disabled={disabled}
          />
          <span>Batch mode</span>
        </label>
      </div>

      <div className="control-group">
        <label className="control-label">
          <input
            type="checkbox"
            checked={localOnly}
            onChange={(e) => setLocalOnly(e.target.checked)}
            disabled={disabled}
          />
          <span>Local-only mode (browser API)</span>
        </label>
        <label className="control-label">
          <input
            type="checkbox"
            checked={autoPlay}
            onChange={(e) => setAutoPlay(e.target.checked)}
            disabled={disabled}
          />
          <span>Auto-play translated audio</span>
        </label>
      </div>

      <div className="button-group">
        <button onClick={onClear} disabled={disabled} className="control-button">
          Clear
        </button>
        <button onClick={onSave} disabled={disabled} className="control-button">
          Save to history
        </button>
        <button onClick={onExport} disabled={disabled} className="control-button">
          Export history
        </button>
      </div>
    </div>
  )
}
