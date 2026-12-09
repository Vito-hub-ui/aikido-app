import { useState, type FormEvent } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { api } from '../api/client'
import { ApiError, firstFieldMessages } from '../api/errors'
import { queryKeys } from '../api/keys'
import type { Belt } from '../api/types'
import { resolveBelts } from '../lib/belts'
import { useAuth } from '../auth/AuthContext'
import { BrandLockup } from '../components/ui/Brand'
import { SelectField, TextField } from '../components/ui/TextField'
import { Alert } from '../components/ui/Alert'
import { Loader } from '../components/ui/StateBlocks'
import { useDocumentTitle } from '../lib/useDocumentTitle'

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

export default function RegisterPage() {
  useDocumentTitle('Crea account · Aikidō no Michi')
  const { user, booting, register } = useAuth()
  const navigate = useNavigate()

  const beltsQuery = useQuery({
    queryKey: queryKeys.belts,
    queryFn: ({ signal }) => api.get<Belt[]>('/belts', signal),
    staleTime: Infinity,
  })
  const belts = resolveBelts(Array.isArray(beltsQuery.data) ? beltsQuery.data : undefined)
  const beltOptions = belts.map((belt) => ({
    value: belt.id,
    label: `${belt.name} · ${belt.color}`,
  }))

  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')
  const [belt, setBelt] = useState('6kyu')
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
    const trimmedName = name.trim()
    const next: Record<string, string> = {}
    if (trimmedName.length < 2 || trimmedName.length > 80) {
      next.name = 'Inserisci un nome tra 2 e 80 caratteri.'
    }
    if (!EMAIL_RE.test(email.trim())) next.email = 'Inserisci un indirizzo email valido.'
    if (password.length < 8 || password.length > 128) {
      next.password = 'La password deve avere tra 8 e 128 caratteri.'
    }
    if (password !== confirm) next.confirm = 'Le due password non coincidono.'
    setErrors(next)
    if (Object.keys(next).length > 0) {
      setFormError('Controlla i campi evidenziati.')
      return
    }
    setFormError('')
    setBusy(true)
    try {
      await register({ name: trimmedName, email: email.trim(), password, belt_level: belt })
      navigate('/app')
    } catch (error) {
      if (error instanceof ApiError) {
        const fieldMessages = firstFieldMessages(error.fields)
        if (fieldMessages.belt_level) fieldMessages.belt = fieldMessages.belt_level
        delete fieldMessages.belt_level
        setErrors(fieldMessages)
        setFormError(error.message)
      } else {
        setFormError('Registrazione non riuscita. Riprova tra qualche istante.')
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
        <h1>Crea il tuo account</h1>
        <p className="auth-sub">
          Il grado iniziale è una tua scelta: potrai cambiarlo dal profilo in qualsiasi momento.
        </p>

        {formError ? <Alert>{formError}</Alert> : null}

        <form onSubmit={handleSubmit} noValidate>
          <TextField
            id="name"
            label="Nome"
            autoComplete="name"
            maxLength={80}
            value={name}
            onChange={(e) => setName(e.target.value)}
            error={errors.name}
            required
          />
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
            autoComplete="new-password"
            hint="Almeno 8 caratteri."
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            error={errors.password}
            required
          />
          <TextField
            id="confirm"
            type="password"
            label="Conferma password"
            autoComplete="new-password"
            value={confirm}
            onChange={(e) => setConfirm(e.target.value)}
            error={errors.confirm}
            required
          />
          <SelectField
            id="belt"
            label="Grado attuale"
            value={belt}
            onChange={(e) => setBelt(e.target.value)}
            error={errors.belt}
          >
            {beltOptions.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </SelectField>
          <button type="submit" className="btn btn-primary btn-block" disabled={busy}>
            {busy ? 'Attendere…' : 'Inizia il percorso'}
          </button>
        </form>

        <p className="auth-switch">
          Hai già un account?{' '}
          <Link to="/accesso" className="link-accent">
            Accedi
          </Link>
        </p>
      </main>
    </div>
  )
}
