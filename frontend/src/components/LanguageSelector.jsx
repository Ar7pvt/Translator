import "./LanguageSelector.css"

export default function LanguageSelector({ label, languages, value, onChange, disabled }) {
  return (
    <div className="language-selector">
      <label htmlFor={`select-${label}`} className="selector-label">
        {label}
      </label>
      <select
        id={`select-${label}`}
        className="selector-select"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        disabled={disabled}
        aria-label={label}
      >
        {languages.map((lang) => (
          <option key={lang.code} value={lang.code}>
            {lang.name}
          </option>
        ))}
      </select>
    </div>
  )
}
