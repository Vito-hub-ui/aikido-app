import { useState, type FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { LogOut, UserRoundPen } from 'lucide-react'
import { api } from '../../api/client'
import { ApiError, describeError, firstFieldMessages } from '../../api/errors'
import { queryKeys } from '../../api/keys'
import type { Belt } from '../../api/types'
import { useAuth } from '../../auth/AuthContext'
import { resolveBelts } from '../../lib/belts'
import { formatDate } from '../../lib/format'
import { RadioChips } from '../../components/ui/RadioChips'
import { TextField } from '../../components/ui/TextField'
import { Alert } from '../../components/ui/Alert'
import { PageHeader } from '../../components/ui/StateBlocks'
import { useDocumentTitle } from '../../lib/useDocumentTitle'

export default function ProfilePage() {
  useDocumentTitle('Profilo · Aikidō no Michi')
  const { user, logout } = useAuth()
  const queryClient = useQueryClient()

  const beltsQuery = useQuery({
    queryKey: queryKeys.belts,
    queryFn: ({ signal }) => api.get<Belt[]>('/belts', signal),
    staleTime: Infinity,
  })
  const belts = resolveBelts(Array.isArray(beltsQuery.data) ? beltsQuery.data : undefined)

  const [name, setName] = useState(user?.name ?? '')
  const [belt, setBelt] = useState(user?.belt_level ?? '6kyu')
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [formError, setFormError] = useState('')
  const [notice, setNotice] = useState('')

  const profileMutation = useMutation({
    mutationFn: () => api.patch<NonNullable<typeof user>>('/users/me', { name: name.trim(), belt_level: belt }),
    onSuccess: (updated) => {
      queryClient.setQueryData(queryKeys.me, updated)
      setName(updated.name)
      setBelt(updated.belt_level)
      setNotice('Profilo aggiornato.')
      setFormError('')
      setErrors({})
    },
    onError: (error) => {
      if (error instanceof ApiError) {
        setErrors(firstFieldMessages(error.fields))
        setFormError(error.message)
      } else {
        setFormError(describeError(error))
      }
    },
  })

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    const trimmed = name.trim()
    const flat: Record<string, string> = {}
    if (trimmed.length < 2 || trimmed.length > 80) {
      flat.name = 'Inserisci un nome tra 2 e 80 caratteri.'
    }
    if (!belt) flat.belt = 'Seleziona il tuo grado.'
    setErrors(flat)
    if (Object.keys(flat).length > 0) {
      setFormError('Controlla i campi evidenziati.')
      return
    }
    setNotice('')
    setFormError('')
    profileMutation.mutate()
  }

  return (
    <section className="view view-narrow">
      <PageHeader
        title="Profilo"
        subtitle="Nome e grado: sono le due informazioni che il dojo usa per accompagnare il tuo studio."
      />

      <div aria-live="polite">{notice ? <Alert tone="success">{notice}</Alert> : null}</div>
      {formError ? <Alert>{formError}</Alert> : null}

      <form className="panel" onSubmit={handleSubmit} noValidate aria-labelledby="profile-form-title">
        <h2 id="profile-form-title" className="panel-title">
          I tuoi dati
        </h2>

        <TextField
          id="profile-name"
          label="Nome"
          autoComplete="name"
          maxLength={80}
          value={name}
          onChange={(e) => setName(e.target.value)}
          error={errors.name}
          required
        />

        <TextField
          id="profile-email"
          type="email"
          label="Email"
          value={user?.email ?? ''}
          readOnly
          disabled
          hint="L’email di registrazione non è modificabile nella fase 1."
        />

        <RadioChips
          name="profile-belt"
          legend="Grado attuale"
          value={belt}
          options={belts.map((b) => ({ value: b.id, label: b.name }))}
          onChange={setBelt}
          error={errors.belt}
        />

        <div className="form-actions">
          <button type="submit" className="btn btn-primary" disabled={profileMutation.isPending}>
            <UserRoundPen size={16} aria-hidden="true" />
            {profileMutation.isPending ? 'Salvataggio…' : 'Salva profilo'}
          </button>
        </div>
      </form>

      <div className="panel logout-panel">
        <div>
          <h2 className="panel-title">Sessione</h2>
          <p className="panel-help">
            {user?.created_at ? `Pratica su Aikidō no Michi dal ${formatDate(user.created_at)}. ` : ''}
            Il logout revoca la sessione anche sul server.
          </p>
        </div>
        <button type="button" className="btn btn-outline btn-danger-text" onClick={() => void logout()}>
          <LogOut size={16} aria-hidden="true" />
          Esci
        </button>
      </div>
    </section>
  )
}
