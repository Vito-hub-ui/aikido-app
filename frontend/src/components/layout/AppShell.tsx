import { Suspense, useState } from 'react'
import { NavLink, Outlet } from 'react-router-dom'
import {
  BookMarked,
  CircleUser,
  GraduationCap,
  LayoutDashboard,
  LogOut,
  NotebookPen,
  Languages,
} from 'lucide-react'
import { useAuth } from '../../auth/AuthContext'
import { useQuery } from '@tanstack/react-query'
import { api } from '../../api/client'
import { queryKeys } from '../../api/keys'
import type { Belt } from '../../api/types'
import { beltByLevel, resolveBelts } from '../../lib/belts'
import { BrandLockup } from '../ui/Brand'
import { Loader } from '../ui/StateBlocks'

const NAV_ITEMS = [
  { to: '/app', label: 'Bacheca', short: 'Bacheca', icon: LayoutDashboard, end: true },
  { to: '/app/tecniche', label: 'Tecniche', short: 'Tecniche', icon: BookMarked, end: false },
  { to: '/app/glossario', label: 'Glossario', short: 'Glossario', icon: Languages, end: false },
  { to: '/app/diario', label: 'Diario', short: 'Diario', icon: NotebookPen, end: false },
  { to: '/app/quiz', label: 'Quiz', short: 'Quiz', icon: GraduationCap, end: false },
  { to: '/app/profilo', label: 'Profilo', short: 'Profilo', icon: CircleUser, end: false },
]

export function AppShell() {
  const { user, logout } = useAuth()
  const [busyLogout, setBusyLogout] = useState(false)

  async function handleLogout() {
    if (busyLogout) return
    setBusyLogout(true)
    try {
      await logout()
    } finally {
      // Se il logout riesce, RequireAuth smonta la shell e questo setState
      // diventa ininfluente; se fallisce, il pulsante si sblocca e si può riprovare.
      setBusyLogout(false)
    }
  }

  const beltsQuery = useQuery({
    queryKey: queryKeys.belts,
    queryFn: ({ signal }) => api.get<Belt[]>('/belts', signal),
    staleTime: Infinity,
  })
  const belts = resolveBelts(Array.isArray(beltsQuery.data) ? beltsQuery.data : undefined)
  const belt = beltByLevel(user?.belt_level, belts)

  const firstName = user?.name?.split(' ')[0] ?? ''

  return (
    <div className="app-shell">
      <a className="skip-link" href="#contenuto">
        Salta al contenuto principale
      </a>

      <header className="topbar">
        <div className="topbar-inner">
          <NavLink to="/app" className="brand" aria-label="Aikidō no Michi, vai alla bacheca">
            <BrandLockup markSize={30} />
          </NavLink>

          <nav className="topnav" aria-label="Navigazione principale">
            <ul>
              {NAV_ITEMS.map((item) => (
                <li key={item.to}>
                  <NavLink
                    to={item.to}
                    end={item.end}
                    className={({ isActive }) => `nav-link ${isActive ? 'nav-link-active' : ''}`}
                  >
                    <item.icon size={17} aria-hidden="true" />
                    {item.label}
                  </NavLink>
                </li>
              ))}
            </ul>
          </nav>

          <div className="topbar-user">
            <span className="user-chip">
              <span
                className="belt-dot"
                style={{ backgroundColor: belt?.hex ?? '#8A8577' }}
                aria-hidden="true"
              />
              <span className="user-chip-name">{firstName}</span>
              <span className="user-chip-belt">{belt?.name ?? ''}</span>
            </span>
            <button
              type="button"
              className="btn btn-outline btn-sm logout-desktop"
              onClick={handleLogout}
              disabled={busyLogout}
            >
              <LogOut size={15} aria-hidden="true" />
              {busyLogout ? 'Uscita…' : 'Esci'}
            </button>
            <button
              type="button"
              className="btn btn-ghost btn-sm logout-mobile"
              onClick={handleLogout}
              disabled={busyLogout}
              aria-label={busyLogout ? 'Chiusura della sessione in corso' : 'Esci dalla sessione'}
            >
              <LogOut size={18} aria-hidden="true" />
            </button>
          </div>
        </div>
      </header>

      <main id="contenuto" className="app-main" tabIndex={-1}>
        <div className="page-container">
          {/* Suspense locale: mentre una pagina dell'area /app è in caricamento
              la shell (header, nav, bottom nav) resta montata e visibile. */}
          <Suspense fallback={<Loader label="Caricamento della pagina…" />}>
            <Outlet />
          </Suspense>
        </div>
      </main>

      <nav className="bottomnav" aria-label="Navigazione principale (mobile)">
        <ul>
          {NAV_ITEMS.map((item) => (
            <li key={item.to}>
              <NavLink
                to={item.to}
                end={item.end}
                className={({ isActive }) => `bottomnav-link ${isActive ? 'bottomnav-link-active' : ''}`}
              >
                <item.icon size={20} aria-hidden="true" />
                <span>{item.short}</span>
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
    </div>
  )
}
