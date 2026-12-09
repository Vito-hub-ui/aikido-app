// Normalizzazione robusta degli errori, come richiesto da docs/API_FASE_1.md.
// Regola d'oro: non propagare mai oggetti grezzi o "[object Object]" alle UI.

export interface FieldErrors {
  [field: string]: string[]
}

const MAX_MESSAGE_LENGTH = 240
const SCOPE_KEYS = ['body', 'query', 'header', 'cookie', 'path', 'form']

export class ApiError extends Error {
  readonly code: string
  readonly status: number
  readonly fields: FieldErrors

  constructor(message: string, code = 'UNEXPECTED_RESPONSE', status = 0, fields: FieldErrors = {}) {
    super(message)
    this.name = 'ApiError'
    this.code = code
    this.status = status
    this.fields = fields
  }

  fieldError(field: string): string | undefined {
    return this.fields[field]?.[0]
  }

  static network(): ApiError {
    return new ApiError(
      'Impossibile contattare il server. Verifica che il backend sia in esecuzione.',
      'NETWORK_ERROR',
      0,
    )
  }
}

export const CODE_MESSAGES: Record<string, string> = {
  VALIDATION_ERROR: 'Controlla i dati inseriti.',
  UNAUTHORIZED: 'Sessione non valida o scaduta. Accedi di nuovo.',
  FORBIDDEN: 'Non hai i permessi per questa operazione.',
  NOT_FOUND: 'Risorsa non trovata.',
  CONFLICT: 'Valore già in uso o richiesta in conflitto.',
  RATE_LIMITED: 'Troppe richieste. Riprova tra qualche istante.',
  INTERNAL_ERROR: 'Il server ha restituito un errore. Riprova più tardi.',
  NETWORK_ERROR: 'Impossibile contattare il server. Verifica che il backend sia in esecuzione.',
}

export function messageForStatus(status: number): string {
  if (status === 401) return CODE_MESSAGES.UNAUTHORIZED
  if (status === 403) return CODE_MESSAGES.FORBIDDEN
  if (status === 404) return CODE_MESSAGES.NOT_FOUND
  if (status === 409) return CODE_MESSAGES.CONFLICT
  if (status === 400 || status === 422) return CODE_MESSAGES.VALIDATION_ERROR
  if (status === 429) return CODE_MESSAGES.RATE_LIMITED
  if (status >= 500) return CODE_MESSAGES.INTERNAL_ERROR
  return 'Si è verificato un errore imprevisto.'
}

export function codeForStatus(status: number): string {
  if (status === 401) return 'UNAUTHORIZED'
  if (status === 403) return 'FORBIDDEN'
  if (status === 404) return 'NOT_FOUND'
  if (status === 409) return 'CONFLICT'
  if (status === 400 || status === 422) return 'VALIDATION_ERROR'
  if (status === 429) return 'RATE_LIMITED'
  if (status >= 500) return 'INTERNAL_ERROR'
  return 'UNEXPECTED_RESPONSE'
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

// Accetta solo stringhe leggibili; scarta HTML, "[object Object]", vuoti.
function usableText(value: unknown): string {
  if (typeof value !== 'string') return ''
  const trimmed = value.trim()
  if (!trimmed) return ''
  if (trimmed === '[object Object]') return ''
  if (trimmed.startsWith('<')) return ''
  return trimmed.length > MAX_MESSAGE_LENGTH ? `${trimmed.slice(0, MAX_MESSAGE_LENGTH - 1)}…` : trimmed
}

function collectStrings(value: unknown, out: string[], depth = 0): void {
  if (depth > 3) return
  if (typeof value === 'string') {
    const text = usableText(value)
    if (!text || out.includes(text)) return
    // I segmenti dei loc e i codici enum non sono messaggi per l'utente.
    if (SCOPE_KEYS.includes(text.toLowerCase())) return
    if (/^[A-Z][A-Z_]{2,}$/.test(text)) return
    out.push(text)
    return
  }
  if (Array.isArray(value)) {
    for (const item of value) collectStrings(item, out, depth + 1)
    return
  }
  if (isRecord(value)) {
    for (const inner of Object.values(value)) collectStrings(inner, out, depth + 1)
  }
}

function stringsFrom(value: unknown): string[] {
  const out: string[] = []
  collectStrings(value, out)
  return out.slice(0, 4)
}

// ["body", "email"] -> "email"; ["body", "tags", 0] -> "tags"
function locToField(loc: unknown): string {
  const parts = Array.isArray(loc) ? loc : [loc]
  for (let i = parts.length - 1; i >= 0; i -= 1) {
    const part = parts[i]
    if (typeof part !== 'string') continue
    const clean = part.trim()
    if (!clean) continue
    if (/^\d+$/.test(clean)) continue
    if (SCOPE_KEYS.includes(clean.toLowerCase())) continue
    return clean
  }
  return ''
}

export function pushField(fields: FieldErrors, field: string, message: string): void {
  if (!field || !message) return
  if (!fields[field]) fields[field] = []
  if (!fields[field].includes(message)) fields[field].push(message)
}

// Interpreta fields/error.fields come array di {loc,message|msg} (contratto e stile
// FastAPI) oppure come record { campo: "msg" | ["msg", ...] }.
export function readFields(source: unknown): FieldErrors {
  const fields: FieldErrors = {}
  if (Array.isArray(source)) {
    for (const item of source) {
      if (isRecord(item)) {
        const field = locToField(item.loc ?? item.field ?? item.name)
        const message = usableText(item.message) || usableText(item.msg)
        if (message) pushField(fields, field || 'general', message)
      } else {
        const message = usableText(item)
        if (message) pushField(fields, 'general', message)
      }
    }
    return fields
  }
  if (isRecord(source)) {
    for (const [key, value] of Object.entries(source)) {
      const field = locToField(key)
      if (!field) continue
      if (typeof value === 'string' || typeof value === 'number') {
        const message = usableText(String(value))
        if (message) pushField(fields, field, message)
      } else if (Array.isArray(value)) {
        for (const message of stringsFrom(value)) pushField(fields, field, message)
      } else if (isRecord(value)) {
        const message =
          usableText(value.message) || usableText(value.msg) || stringsFrom(value)[0] || ''
        if (message) pushField(fields, field, message)
      }
    }
  }
  return fields
}

export function normalizeErrorPayload(payload: unknown, status: number): ApiError {
  let message = ''
  let code = ''
  let fields: FieldErrors = {}

  const record = isRecord(payload) ? payload : undefined
  const errorNode = record?.error

  if (typeof errorNode === 'string') {
    message = usableText(errorNode)
  } else if (Array.isArray(errorNode)) {
    // Array di problemi di validazione o di messaggi: se hanno campi nominali
    // sono errori di campo, altrimenti sono messaggi leggibili concatenabili.
    fields = readFields(errorNode)
    const namedFields = Object.keys(fields).filter((key) => key !== 'general')
    if (namedFields.length === 0) {
      message = stringsFrom(errorNode).join(' · ')
      fields = {}
    }
  } else if (isRecord(errorNode)) {
    message = usableText(errorNode.message)
    code = usableText(errorNode.code).toUpperCase()
    fields = readFields(errorNode.fields)
    if (!message && code && CODE_MESSAGES[code]) message = CODE_MESSAGES[code]
  }

  if (record && !message && Object.keys(fields).length === 0) {
    if (typeof record.detail === 'string') {
      message = usableText(record.detail)
    } else if (Array.isArray(record.detail)) {
      fields = readFields(record.detail)
    } else if (typeof record.message === 'string') {
      message = usableText(record.message)
    } else if (typeof record.error === 'number') {
      message = ''
    }
  }

  if (Array.isArray(payload) && Object.keys(fields).length === 0 && !message) {
    fields = readFields(payload)
  }

  if (!message) {
    message =
      Object.keys(fields).length > 0
        ? CODE_MESSAGES.VALIDATION_ERROR
        : messageForStatus(status)
  }

  if (!code) code = codeForStatus(status)

  return new ApiError(message, code, status, fields)
}

// Estrae un messaggio sicuro da qualsiasi errore (non solo ApiError).
export function describeError(error: unknown): string {
  if (error instanceof ApiError) return error.message
  if (error instanceof TypeError) {
    return CODE_MESSAGES.NETWORK_ERROR
  }
  if (error instanceof Error) {
    return usableText(error.message) || 'Si è verificato un errore imprevisto.'
  }
  const texts = stringsFrom(error)
  return texts[0] ?? 'Si è verificato un errore imprevisto.'
}

// Converte FieldErrors (più messaggi) in mappa campo -> primo messaggio, per i form.
export function firstFieldMessages(fields: FieldErrors): Record<string, string> {
  const out: Record<string, string> = {}
  for (const [field, messages] of Object.entries(fields)) {
    const message = messages[0]
    if (message) out[field] = message
  }
  return out
}
