import { type ReactNode } from 'react'
import { Navigate, useLocation } from 'react-router-dom'
import { useAuth } from './AuthContext'
import { Loader } from '../components/ui/StateBlocks'

export function RequireAuth({ children }: { children: ReactNode }) {
  const { user, booting } = useAuth()
  const location = useLocation()

  if (booting) {
    return (
      <main className="center-screen">
        <Loader label="Verifico la tua sessione…" />
      </main>
    )
  }

  if (!user) {
    return <Navigate to="/accesso" replace state={{ from: location.pathname }} />
  }

  return <>{children}</>
}
