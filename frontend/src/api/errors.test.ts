import { describe, expect, it } from 'vitest'
import { ApiError, describeError, firstFieldMessages, normalizeErrorPayload } from './errors'

describe('normalizeErrorPayload — formato contratto API_FASE_1.md', () => {
  it('usa message e mappa i fields da loc ultimo segmento', () => {
    const error = normalizeErrorPayload(
      {
        error: {
          code: 'VALIDATION_ERROR',
          message: 'Controlla i dati inseriti.',
          fields: [{ loc: ['body', 'email'], message: 'Inserisci un indirizzo email valido.' }],
        },
      },
      422,
    )
    expect(error).toBeInstanceOf(ApiError)
    expect(error.message).toBe('Controlla i dati inseriti.')
    expect(error.code).toBe('VALIDATION_ERROR')
    expect(error.status).toBe(422)
    expect(error.fieldError('email')).toBe('Inserisci un indirizzo email valido.')
  })

  it('traduce il codice contratto in messaggio leggibile quando message manca', () => {
    const error = normalizeErrorPayload(
      { error: { code: 'CONFLICT', fields: [{ loc: ['body', 'email'], message: 'Email già registrata.' }] } },
      409,
    )
    expect(error.message).toBe('Valore già in uso o richiesta in conflitto.')
    expect(error.code).toBe('CONFLICT')
    expect(error.fieldError('email')).toBe('Email già registrata.')
  })

  it('gestisce error come stringa semplice', () => {
    const error = normalizeErrorPayload({ error: 'Credenziali non valide.' }, 401)
    expect(error.message).toBe('Credenziali non valide.')
    expect(error.code).toBe('UNAUTHORIZED')
  })

  it('gestisce error come array di stringhe senza far esplodere il render', () => {
    const error = normalizeErrorPayload({ error: ['Campodata mancante', 'Durata non valida'] }, 400)
    expect(error.message).toBe('Campodata mancante · Durata non valida')
  })

  it('gestisce error come array di oggetti con loc/message', () => {
    const error = normalizeErrorPayload(
      {
        error: [
          { loc: ['body', 'name'], message: 'Nome troppo corto.' },
          { loc: ['body', 'belt_level', 0], message: 'Grado sconosciuto.' },
        ],
      },
      422,
    )
    expect(error.fieldError('name')).toBe('Nome troppo corto.')
    expect(error.fieldError('belt_level')).toBe('Grado sconosciuto.')
    expect(error.message).toBe('Controlla i dati inseriti.')
  })

  it('accetta fields anche come record { campo: messaggio | messaggio[] }', () => {
    const error = normalizeErrorPayload(
      {
        error: {
          code: 'VALIDATION_ERROR',
          fields: {
            notes: 'Massimo 5000 caratteri.',
            technique_ids: ['Massimo 20 tecniche.', 'ID duplicato.'],
          },
        },
      },
      422,
    )
    expect(error.fieldError('notes')).toBe('Massimo 5000 caratteri.')
    expect(error.fields.technique_ids).toEqual(['Massimo 20 tecniche.', 'ID duplicato.'])
    expect(error.message).toBe('Controlla i dati inseriti.')
  })
})

describe('normalizeErrorPayload — formati legacy o inattesi', () => {
  it('interpreta il dettaglio FastAPI (detail array con msg)', () => {
    const error = normalizeErrorPayload(
      {
        detail: [
          { type: 'value_error', loc: ['body', 'duration_minutes'], msg: 'Input should be greater than or equal to 1', url: 'http://x' },
        ],
      },
      422,
    )
    expect(error.fieldError('duration_minutes')).toBe('Input should be greater than or equal to 1')
    expect(error.message).toBe('Controlla i dati inseriti.')
  })

  it('interpreta detail come stringa', () => {
    const error = normalizeErrorPayload({ detail: 'Quiz non trovato.' }, 404)
    expect(error.message).toBe('Quiz non trovato.')
    expect(error.code).toBe('NOT_FOUND')
  })

  it('con payload vuoto usa messaggi amichevoli basati sullo stato', () => {
    expect(normalizeErrorPayload(undefined, 401).message).toBe('Sessione non valida o scaduta. Accedi di nuovo.')
    expect(normalizeErrorPayload(undefined, 404).message).toBe('Risorsa non trovata.')
    expect(normalizeErrorPayload(null, 500).message).toBe('Il server ha restituito un errore. Riprova più tardi.')
  })

  it('non renderizza mai oggetti grezzi o [object Object]', () => {
    const casi: unknown[] = [
      { oops: { deep: [{ huh: 1 }] } },
      { error: {} },
      { error: { fields: 'non-una-lista' } },
      ['inatteso', { nid: [1, 2] }],
      'plain-text-sconosciuto',
    ]
    for (const payload of casi) {
      const error = normalizeErrorPayload(payload, 500)
      expect(error.message.length).toBeGreaterThan(0)
      expect(error.message).not.toContain('[object Object]')
      expect(error.message).not.toContain('plain-text')
    }
  })

  it('scarta stringhe HTML dal payload (pagine di errore del proxy)', () => {
    const error = normalizeErrorPayload('<html><body>502 Bad Gateway</body></html>', 502)
    expect(error.message).toBe('Il server ha restituito un errore. Riprova più tardi.')
  })

  it('tronca messaggi lunghissimi', () => {
    const error = normalizeErrorPayload({ error: 'x'.repeat(600) }, 500)
    expect(error.message.length).toBeLessThanOrEqual(240)
  })
})

describe('describeError', () => {
  it('gestisce ApiError, Error generici e valori sconosciuti', () => {
    expect(describeError(new ApiError('Esploso', 'INTERNAL_ERROR', 500))).toBe('Esploso')
    expect(describeError(new TypeError('Failed to fetch'))).toBe(
      'Impossibile contattare il server. Verifica che il backend sia in esecuzione.',
    )
    expect(describeError({ strano: true })).toBe('Si è verificato un errore imprevisto.')
  })
})

describe('firstFieldMessages', () => {
  it('appiattisce al primo messaggio per campo', () => {
    expect(firstFieldMessages({ email: ['A', 'B'], name: ['C'] })).toEqual({ email: 'A', name: 'C' })
  })
})
