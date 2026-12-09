import { describe, expect, it } from 'vitest'
import { formatDuration, plural } from './format'

describe('plural (concordanze italiane)', () => {
  it('singolare solo per 1', () => {
    expect(plural(0, 'Sessione a diario', 'Sessioni a diario')).toBe('Sessioni a diario')
    expect(plural(1, 'Sessione a diario', 'Sessioni a diario')).toBe('Sessione a diario')
    expect(plural(2, 'Sessione a diario', 'Sessioni a diario')).toBe('Sessioni a diario')
    expect(plural(1, 'Quiz completato', 'Quiz completati')).toBe('Quiz completato')
    expect(plural(5, 'Quiz completato', 'Quiz completati')).toBe('Quiz completati')
    expect(plural(1, 'domanda', 'domande')).toBe('domanda')
    expect(plural(4, 'domanda', 'domande')).toBe('domande')
  })
})

describe('formatDuration', () => {
  it('forma compatta ore/minuti', () => {
    expect(formatDuration(45)).toBe('45 min')
    expect(formatDuration(60)).toBe('1 h')
    expect(formatDuration(95)).toBe('1 h 35 min')
    expect(formatDuration(0)).toBe('0 min')
  })
})
