import { useId } from 'react'

export interface ToggleOption {
  value: string
  label: string
}

interface ToggleChipsProps {
  legend: string
  options: ToggleOption[]
  selected: string[]
  onToggle: (value: string) => void
  hint?: string
}

// Selezione multipla: bottoni con aria-pressed (non radio, non submit).
export function ToggleChips({ legend, options, selected, onToggle, hint }: ToggleChipsProps) {
  const legendId = useId()
  const hintId = hint ? `${legendId}-hint` : undefined

  return (
    <div className="toggle-chips">
      <span id={legendId} className="radio-legend sr-only">
        {legend}
      </span>
      <div className="chips-row" role="group" aria-labelledby={legendId} aria-describedby={hintId}>
        {options.map((option) => {
          const pressed = selected.includes(option.value)
          return (
            <button
              key={option.value}
              type="button"
              className="chip-toggle"
              aria-pressed={pressed}
              onClick={() => onToggle(option.value)}
            >
              {option.label}
            </button>
          )
        })}
      </div>
      {hint ? (
        <p className="field-hint" id={hintId}>
          {hint}
        </p>
      ) : null}
    </div>
  )
}
