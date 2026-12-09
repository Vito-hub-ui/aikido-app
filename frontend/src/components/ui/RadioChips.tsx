import { useId } from 'react'

export interface RadioOption {
  value: string
  label: string
}

interface RadioChipsProps {
  name: string
  legend: string
  value: string
  options: RadioOption[]
  onChange: (value: string) => void
  /** Il testo del legend viene mascherato visualmente (resta l'accessible name del gruppo). */
  legendHidden?: boolean
  labelledBy?: string
  error?: string
  /** "chips" per selezione compatta, "list" per opzioni estese (quiz). */
  variant?: 'chips' | 'list'
}

// Radiogroup nativo: frecce della tastiera, un solo selezionato, name condiviso.
export function RadioChips({
  name,
  legend,
  value,
  options,
  onChange,
  legendHidden = false,
  labelledBy,
  error,
  variant = 'chips',
}: RadioChipsProps) {
  const legendId = useId()
  const errorId = `${legendId}-error`
  const labelId = labelledBy ?? legendId

  return (
    <div className="radio-chips">
      {!labelledBy ? (
        <span id={legendId} className={legendHidden ? 'sr-only' : 'radio-legend'}>
          {legend}
        </span>
      ) : null}
      <div
        role="radiogroup"
        aria-labelledby={labelId}
        aria-describedby={error ? errorId : undefined}
        className={`chips-row chips-${variant}`}
      >
        {options.map((option) => (
          <label className="chip-radio" key={option.value}>
            <input
              type="radio"
              name={name}
              value={option.value}
              checked={value === option.value}
              onChange={() => onChange(option.value)}
            />
            <span className="chip-text">{option.label}</span>
          </label>
        ))}
      </div>
      {error ? (
        <p className="field-error" id={errorId} role="alert">
          {error}
        </p>
      ) : null}
    </div>
  )
}
