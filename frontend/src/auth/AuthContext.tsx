import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../api/client'
import { ApiError } from '../api/errors'
import { queryKeys } from '../api/keys'
import type { User } from '../api/types'

export interface RegisterInput {
  name: string
  email: string
  password: string
  belt_level: string
}

interface AuthContextValue {
  user: User | null
  booting: boolean
  login: (email: string, password: string) => Promise<User>
  register: (input: RegisterInput) => Promise<User>
  logout: () => Promise<void>
  setUser: (user: User) => void
}

const AuthContext = createContext<AuthContextValue | null>(null)

async function fetchMe(signal?: AbortSignal): Promise<User | null> {
  try {
    return await api.get<User>('/auth/me', signal)
  } catch (error) {
    // 401 atteso per utenti anonimi: non è una condizione d'errore per l'app.
    if (error instanceof ApiError && error.status === 401) return null
    throw error
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient()

  // Stato esplicito di logout: dopo `logout()` l'utente è anonimo da subito,
  // in modo deterministico, senza dipendere dai tempi di queryClient.clear()
  // né da una re-fetch di /auth/me (che con cookie revocato resterebbe in ballo).
  const [signedOut, setSignedOut] = useState(false)

  // Se una query autenticata riceve 401 (sessione scaduta a metà lavoro),
  // rivalidiamo /auth/me: il redirect a /accesso è gestito da RequireAuth.
  useEffect(() => {
    const unsubscribe = queryClient.getQueryCache().subscribe((event) => {
      const error = event?.query?.state?.error
      if (event?.type === 'updated' && error instanceof ApiError && error.status === 401) {
        void queryClient.invalidateQueries({ queryKey: queryKeys.me })
      }
    })
    return unsubscribe
  }, [queryClient])

  const meQuery = useQuery({
    queryKey: queryKeys.me,
    queryFn: ({ signal }) => fetchMe(signal),
    enabled: !signedOut,
    retry: false,
    staleTime: 5 * 60 * 1000,
  })

  const login = useCallback(
    async (email: string, password: string) => {
      const user = await api.post<User>('/auth/login', { email, password })
      setSignedOut(false)
      queryClient.setQueryData(queryKeys.me, user)
      // I dati privati appartengono alla nuova sessione: aggiorna tutto.
      void queryClient.invalidateQueries()
      return user
    },
    [queryClient],
  )

  const register = useCallback(
    async (input: RegisterInput) => {
      const user = await api.post<User>('/auth/register', input)
      setSignedOut(false)
      queryClient.setQueryData(queryKeys.me, user)
      void queryClient.invalidateQueries()
      return user
    },
    [queryClient],
  )

  const logout = useCallback(async () => {
    try {
      await api.post<void>('/auth/logout')
    } catch {
      // Logout idempotente: anche con server irraggiungibile il client si disconnette.
    }
    setSignedOut(true)
    queryClient.clear()
  }, [queryClient])

  const setUser = useCallback(
    (user: User) => {
      queryClient.setQueryData(queryKeys.me, user)
    },
    [queryClient],
  )

  const value = useMemo<AuthContextValue>(
    () => ({
      user: signedOut ? null : meQuery.data ?? null,
      booting: !signedOut && meQuery.isPending,
      login,
      register,
      logout,
      setUser,
    }),
    [signedOut, meQuery.data, meQuery.isPending, login, register, logout, setUser],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth deve essere usato dentro AuthProvider')
  return context
}
