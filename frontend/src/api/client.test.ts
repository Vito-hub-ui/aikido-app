import { afterEach, describe, expect, it, vi } from 'vitest'
import { api } from './client'
import { ApiError } from './errors'

afterEach(() => {
  vi.unstubAllGlobals()
})

function mockFetch(init: { status: number; body?: string; headers?: Record<string, string> }) {
  const fn = vi.fn(async (_input: RequestInfo | URL, _options?: RequestInit) =>
    new Response(init.body ?? null, {
      status: init.status,
      headers: { 'Content-Type': 'application/json', ...init.headers },
    }),
  )
  vi.stubGlobal('fetch', fn)
  return fn
}

describe('api client', () => {
  it('GET usa il prefisso /api/v1 e invia i cookie di sessione', async () => {
    const fn = mockFetch({ status: 200, body: JSON.stringify({ id: 'u1' }) })
    const result = await api.get<{ id: string }>('/auth/me')
    expect(result).toEqual({ id: 'u1' })
    expect(fn).toHaveBeenCalledWith(
      '/api/v1/auth/me',
      expect.objectContaining({ method: 'GET', credentials: 'same-origin' }),
    )
  })

  it('POST serializza il JSON', async () => {
    const fn = mockFetch({ status: 200, body: JSON.stringify({ ok: true }) })
    await api.post('/auth/login', { email: 'a@b.it', password: 'x' })
    const options = fn.mock.calls[0][1] ?? {}
    expect(options.headers).toEqual({ 'Content-Type': 'application/json' })
    expect(JSON.parse(String(options.body))).toEqual({ email: 'a@b.it', password: 'x' })
  })

  it('204 restituisce undefined senza tentare il parse', async () => {
    mockFetch({ status: 204 })
    await expect(api.del<void>('/journal/x')).resolves.toBeUndefined()
  })

  it('errore 409 con contratto normalizza i campi', async () => {
    mockFetch({
      status: 409,
      body: JSON.stringify({
        error: {
          code: 'CONFLICT',
          message: 'Email già registrata.',
          fields: [{ loc: ['body', 'email'], message: 'Email già registrata.' }],
        },
      }),
    })
    const error = await api.post('/auth/register', {}).catch((e: unknown) => e)
    expect(error).toBeInstanceOf(ApiError)
    expect((error as ApiError).status).toBe(409)
    expect((error as ApiError).message).toBe('Email già registrata.')
    expect((error as ApiError).fieldError('email')).toBe('Email già registrata.')
  })

  it('corpo non JSON (HTML) su 500 non trapela mai grezzo', async () => {
    mockFetch({ status: 500, body: '<!doctype html><h1>Internal error</h1>' })
    const error = await api.get('/stats').catch((e: unknown) => e)
    expect((error as ApiError).message).toBe('Il server ha restituito un errore. Riprova più tardi.')
    expect((error as ApiError).message).not.toContain('<')
  })

  it('fallimento di rete diventa NETWORK_ERROR leggibile', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => {
        throw new TypeError('Failed to fetch')
      }),
    )
    const error = await api.get('/quizzes').catch((e: unknown) => e)
    expect(error).toBeInstanceOf(ApiError)
    expect((error as ApiError).code).toBe('NETWORK_ERROR')
    expect((error as ApiError).message).toContain('backend')
  })
})
