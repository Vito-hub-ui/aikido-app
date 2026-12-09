import type { Feeling } from '../api/types'

export const FEELINGS: Array<{ value: Feeling; label: string; dot: string }> = [
  { value: 'energico', label: 'Energico', dot: '#E3C150' },
  { value: 'buono', label: 'Buono', dot: '#5F8F5A' },
  { value: 'stanco', label: 'Stanco', dot: '#8A8577' },
  { value: 'concentrato', label: 'Concentrato', dot: '#3E5F8A' },
]

export const CATEGORIES: Array<{ value: string; label: string; badge: string }> = [
  { value: 'immobilizzazione', label: 'Immobilizzazioni', badge: 'Immobilizzazione' },
  { value: 'proiezione', label: 'Proiezioni', badge: 'Proiezione' },
  { value: 'armi', label: 'Armi', badge: 'Armi' },
  { value: 'ukemi', label: 'Ukemi', badge: 'Ukemi' },
]

export function categoryLabel(value: string | undefined): string {
  if (!value) return 'Generale'
  const found = CATEGORIES.find((category) => category.value === value)
  return found ? found.badge : value
}

export function feelingMeta(value: string | undefined) {
  const found = FEELINGS.find((feeling) => feeling.value === value)
  return found ?? { value: value ?? '', label: value ?? '—', dot: '#8A8577' }
}

export function formatDate(value: string | undefined | null): string {
  if (!value) return '—'
  const iso = value.length === 10 ? `${value}T12:00:00` : value
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) return 'data non valida'
  return new Intl.DateTimeFormat('it-IT', { day: 'numeric', month: 'long', year: 'numeric' }).format(date)
}

export function formatDuration(minutes: number | undefined): string {
  const total = Number.isFinite(minutes) ? Math.round(Number(minutes)) : 0
  if (total <= 0) return '0 min'
  const hours = Math.floor(total / 60)
  const rest = total % 60
  if (hours === 0) return `${rest} min`
  if (rest === 0) return `${hours} h`
  return `${hours} h ${rest} min`
}

export function todayISO(): string {
  const now = new Date()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')
  return `${now.getFullYear()}-${month}-${day}`
}

// Concordanza di numero in italiano per le etichette statistiche.
export function plural(count: number, singular: string, pluralForm: string): string {
  return count === 1 ? singular : pluralForm
}
