import { useState, type FormEvent } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { ApiError, firstFieldMessages } from '../api/errors'
import { useAuth } from '../auth/AuthContext'
import { BrandLockup } from '../components/ui/Brand'
import { TextField } from '../components/ui/TextField'
import { Alert } from '../components/ui/Alert'
import { Loader } from '../components/ui/StateBlocks'
import { useDocumentTitle } from '../lib/useDocumentTitle'

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

export default function LoginPage() {
  useDocumentTitle('Accedi · Aikidō no Michi')
  const { user, booting, login } = useAuth()
  const navigate = useNavigate()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [formError, setFormError] = useState('')
  const [busy, setBusy] = useState(false)

  if (booting) {
    return (
      <main className="center-screen">
        <Loader label="Caricamento…" />
      </main>
    )
  }
  if (user) return <Navigate to="/app" replace />

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    const next: Record<string, string> = {}
    if (!EMAIL_RE.test(email.trim())) next.email = 'Inserisci un indirizzo email valido.'
    if (!password) next.password = 'Inserisci la password.'
    setErrors(next)
    if (Object.keys(next).length > 0) {
      setFormError('Controlla i campi evidenziati.')
      return
    }
    setFormError('')
    setBusy(true)
    try {
      await login(email.trim(), password)
      navigate('/app')
    } catch (error) {
      if (error instanceof ApiError) {
        setErrors(firstFieldMessages(error.fields))
        setFormError(error.message)
      } else {
        setFormError('Accesso non riuscito. Riprova tra qualche istante.')
      }
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="auth-page">
      <main className="auth-card">
        <Link to="/" className="brand auth-brand" aria-label="Aikidō no Michi, torna alla presentazione">
          <BrandLockup markSize={34} />
        </Link>
        <h1>Accedi al tuo dojo</h1>
        <p className="auth-sub">Le credenziali restano sul server: nessun token nel browser.</p>

        {formError ? <Alert>{formError}</Alert> : null}

        <form onSubmit={handleSubmit} noValidate>
          <TextField
            id="email"
            type="email"
            label="Email"
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            error={errors.email}
            required
          />
          <TextField
            id="password"
            type="password"
            label="Password"
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            error={errors.password}
            required
          />
          <button type="submit" className="btn btn-primary btn-block" disabled={busy}>
            {busy ? 'Attendere…' : 'Entra'}
          </button>
        </form>

        <p className="auth-switch">
          Non hai ancora un account?{' '}
          <Link to="/registrati" className="link-accent">
            Registrati
          </Link>
        </p>
      </main>
    </div>
  )
}
