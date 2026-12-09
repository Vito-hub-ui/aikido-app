import type { Belt } from '../api/types'

// Fallback locale dei 7 gradi previsti dal contratto; i dati live da GET /belts
// hanno priorità quando il backend è raggiungibile.
export const BELT_FALLBACK: Belt[] = [
  { id: '6kyu', name: '6° kyu', color: 'Bianca', hex: '#EFEAE0', description: 'Il primo passo sul tatami: postura, saluto, ukemi di base.' },
  { id: '5kyu', name: '5° kyu', color: 'Gialla', hex: '#E3C150', description: 'Rotolamenti e immobilizzazioni fondamentali.' },
  { id: '4kyu', name: '4° kyu', color: 'Arancione', hex: '#DE8A33', description: 'Prime proiezioni lateralizzate e lavoro in coppia.' },
  { id: '3kyu', name: '3° kyu', color: 'Verde', hex: '#5F8F5A', description: 'Kokyu-ho e transizioni fluide tra le tecniche.' },
  { id: '2kyu', name: '2° kyu', color: 'Blu', hex: '#3E5F8A', description: 'Tecniche da attacchi multipli e primi contatti con le armi.' },
  { id: '1kyu', name: '1° kyu', color: 'Marrone', hex: '#6E4B33', description: 'Affinamento, irimi-tenkan e jo/base ken.' },
  { id: 'shodan', name: 'Shodan', hex: '#1D1F24', color: 'Nera', description: 'Primo grado dan: responsabilità di studio e di trasmissione.' },
]

export const BELT_OPTIONS = BELT_FALLBACK.map((belt) => ({
  value: belt.id,
  label: `${belt.name} · ${belt.color}`,
}))

export function resolveBelts(fromApi: Belt[] | undefined): Belt[] {
  return Array.isArray(fromApi) && fromApi.length > 0 ? fromApi : BELT_FALLBACK
}

export function beltByLevel(level: string | undefined, belts: Belt[]): Belt | undefined {
  if (!level) return undefined
  return belts.find((belt) => belt.id === level)
}

export function beltLabel(level: string | undefined, belts: Belt[]): string {
  const belt = beltByLevel(level, belts)
  return belt?.name ?? level ?? 'Non indicata'
}
