import { afterEach, describe, expect, it, vi } from 'vitest'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AuthProvider } from './AuthContext'
import { RequireAuth } from './RequireAuth'
import { AppShell } from '../components/layout/AppShell'
import { queryKeys } from '../api/keys'
import type { User } from '../api/types'

const USER: User = {
  id: 'u-1',
  name: 'Kaoru Tanaka',
  email: 'kaoru@example.it',
  belt_level: '4kyu',
  created_at: '2026-01-10T08:00:00Z',
}

// Riproduce il difetto emerso nel collaudo: POST /auth/logout → 204, ma la UI
// restava bloccata su "Chiusura della sessione…" e /app non reindirizzava,
// perché lo stato dipendeva solo da queryClient.clear() sull'observer di ['me'].
function setupApp(options: { meAfterLogout: 'unauthorized' | 'hang' }) {
  let loggedOut = false
  const meCallsAfterLogout: string[] = []

  const fetchMock = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = String(input)
    const method = (init?.method ?? 'GET').toUpperCase()

    if (method === 'POST' && url.endsWith('/auth/logout')) {
      loggedOut = true
      return new Response(null, { status: 204 })
    }
    if (url.endsWith('/belts')) {
      return jsonResponse(200, [])
    }
    if (url.endsWith('/auth/me')) {
      if (loggedOut) {
        meCallsAfterLogout.push(url)
        if (options.meAfterLogout === 'hang') return new Promise<Response>(() => undefined)
        return jsonResponse(401, {
          error: { code: 'UNAUTHORIZED', message: 'Sessione non valida o scaduta. Accedi di nuovo.' },
        })
      }
      return jsonResponse(200, USER)
    }
    return jsonResponse(404, { error: { code: 'NOT_FOUND', message: 'Risorsa non trovata.' } })
  })

  vi.stubGlobal('fetch', fetchMock)

  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  })

  render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={['/app']}>
        <AuthProvider>
          <Routes>
            <Route path="/accesso" element={<h1>Accesso</h1>} />
            <Route
              path="/app"
              element={
                <RequireAuth>
                  <AppShell />
                </RequireAuth>
              }
            >
              <Route index element={<p>bacheca protetta</p>} />
            </Route>
          </Routes>
        </AuthProvider>
      </MemoryRouter>
    </QueryClientProvider>,
  )

  return { queryClient, meCallsAfterLogout, fetchMock }
}

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('logout end-to-end (shell protetta → redirect)', () => {
  it('con 204 dal server: utente nullo, cache vuota, redirect a /accesso', async () => {
    const user = userEvent.setup()
    const { queryClient, fetchMock } = setupApp({ meAfterLogout: 'unauthorized' })

    // La shell è montata e mostra la dashboard protetta.
    expect(await screen.findByText('bacheca protetta')).toBeInTheDocument()
    expect(fetchMock).toHaveBeenCalledWith(
      '/api/v1/auth/me',
      expect.objectContaining({ method: 'GET' }),
    )

    await user.click(within(screen.getByRole('banner')).getByRole('button', { name: 'Esci' }))

    // Redirect effettivo alla pagina di accesso, senza loader bloccati.
    expect(await screen.findByRole('heading', { level: 1, name: 'Accesso' })).toBeInTheDocument()
    expect(screen.queryByText('Chiusura della sessione…')).not.toBeInTheDocument()
    expect(screen.queryByText('Verifico la tua sessione…')).not.toBeInTheDocument()

    // Stato utente e cache azzerati.
    expect(queryClient.getQueryData<User[]>(queryKeys.me)).toBeUndefined()
    const stillAuthenticated = queryClient
      .getQueryCache()
      .getAll()
      .some((entry) => (entry.state.data as User | null)?.id === USER.id)
    expect(stillAuthenticated).toBe(false)
  })

  it('non dipende da re-fetch di /auth/me: redirect anche se la richiesta resterebbe in ballo', async () => {
    // Regressione del bug: con clear() l'observer di ['me'] poteva restare
    // pending sul re-fetch; il fix rende l'anonimato esplicito e immediato.
    const user = userEvent.setup()
    const { queryClient, meCallsAfterLogout } = setupApp({ meAfterLogout: 'hang' })

    expect(await screen.findByText('bacheca protetta')).toBeInTheDocument()
    await user.click(within(screen.getByRole('banner')).getByRole('button', { name: 'Esci' }))

    expect(await screen.findByRole('heading', { level: 1, name: 'Accesso' })).toBeInTheDocument()
    // Il logout non riinterroga affatto /auth/me: nessuna dipendenza dai suoi tempi.
    expect(meCallsAfterLogout).toHaveLength(0)
    expect(queryClient.getQueryData(queryKeys.me)).toBeUndefined()
  })
})
