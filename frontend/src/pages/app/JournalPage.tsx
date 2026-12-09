import { useMemo, useState, type FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { CalendarDays, Clock3, NotebookPen, Pencil, Plus, Trash2, X } from 'lucide-react'
import { api } from '../../api/client'
import { ApiError, describeError, firstFieldMessages, type FieldErrors } from '../../api/errors'
import { queryKeys } from '../../api/keys'
import type { Feeling, JournalEntry, JournalEntryInput, TechniqueSummary } from '../../api/types'
import { FEELINGS, feelingMeta, formatDate, formatDuration, todayISO } from '../../lib/format'
import { RadioChips } from '../../components/ui/RadioChips'
import { TextAreaField, TextField } from '../../components/ui/TextField'
import { ToggleChips } from '../../components/ui/ToggleChips'
import { Alert } from '../../components/ui/Alert'
import { EmptyState, ErrorPanel, Loader, PageHeader } from '../../components/ui/StateBlocks'
import { useDocumentTitle } from '../../lib/useDocumentTitle'

interface FormValues {
  date: string
  duration_minutes: string
  feeling: string
  technique_ids: string[]
  notes: string
}

function emptyValues(): FormValues {
  return { date: todayISO(), duration_minutes: '', feeling: '', technique_ids: [], notes: '' }
}

function valuesFromEntry(entry: JournalEntry): FormValues {
  return {
    date: entry.date,
    duration_minutes: String(entry.duration_minutes ?? ''),
    feeling: entry.feeling ?? '',
    technique_ids: Array.isArray(entry.technique_ids) ? [...entry.technique_ids] : [],
    notes: entry.notes ?? '',
  }
}

function validate(values: FormValues): FieldErrors {
  const errors: FieldErrors = {}
  if (!values.date) {
    errors.date = ['Indica la data della sessione.']
  } else if (values.date > todayISO()) {
    errors.date = ['La data non può essere nel futuro.']
  }
  const duration = Number(values.duration_minutes)
  if (!values.duration_minutes.trim()) {
    errors.duration_minutes = ['Indica la durata in minuti.']
  } else if (!Number.isInteger(duration) || duration < 1 || duration > 1440) {
    errors.duration_minutes = ['La durata deve essere un numero tra 1 e 1440 minuti.']
  }
  if (!values.feeling) {
    errors.feeling = ['Seleziona come ti sei sentito sul tatami.']
  }
  if (values.technique_ids.length > 20) {
    errors.technique_ids = ['Puoi indicare al massimo 20 tecniche.']
  }
  if (values.notes.length > 5000) {
    errors.notes = ['Le note possono contenere al massimo 5000 caratteri.']
  }
  return errors
}

export default function JournalPage() {
  useDocumentTitle('Diario · Aikidō no Michi')
  const queryClient = useQueryClient()

  const journalQuery = useQuery({
    queryKey: queryKeys.journal,
    queryFn: ({ signal }) => api.get<JournalEntry[]>('/journal', signal),
  })
  const entries = useMemo(
    () => (Array.isArray(journalQuery.data) ? journalQuery.data : []),
    [journalQuery.data],
  )

  const techniquesQuery = useQuery({
    queryKey: queryKeys.techniques('', ''),
    queryFn: ({ signal }) => api.get<TechniqueSummary[]>('/techniques', signal),
    staleTime: 5 * 60 * 1000,
  })
  const techniqueOptions = useMemo(() => {
    const list = Array.isArray(techniquesQuery.data) ? techniquesQuery.data : []
    return list.map((t) => ({ value: t.id, label: t.name }))
  }, [techniquesQuery.data])
  const techniqueNames = useMemo(() => {
    const map = new Map<string, string>()
    for (const option of techniqueOptions) map.set(option.value, option.label)
    return map
  }, [techniqueOptions])

  const [formOpen, setFormOpen] = useState(false)
  const [editing, setEditing] = useState<JournalEntry | null>(null)
  const [values, setValues] = useState<FormValues>(emptyValues)
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [formError, setFormError] = useState('')
  const [notice, setNotice] = useState('')
  const [confirmDeleteId, setConfirmDeleteId] = useState<string | null>(null)

  const saveMutation = useMutation({
    mutationFn: (payload: { entry: JournalEntry | null; input: JournalEntryInput }) =>
      payload.entry
        ? api.patch<JournalEntry>(`/journal/${encodeURIComponent(payload.entry.id)}`, payload.input)
        : api.post<JournalEntry>('/journal', payload.input),
    onSuccess: (_result, payload) => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.journal })
      void queryClient.invalidateQueries({ queryKey: queryKeys.stats })
      closeForm()
      setNotice(payload.entry ? 'Sessione aggiornata.' : 'Sessione registrata nel diario.')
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

  const deleteMutation = useMutation({
    mutationFn: (entryId: string) => api.del<void>(`/journal/${encodeURIComponent(entryId)}`),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: queryKeys.journal })
      void queryClient.invalidateQueries({ queryKey: queryKeys.stats })
      setNotice('Sessione eliminata dal diario.')
      setConfirmDeleteId(null)
      setFormError('')
    },
    onError: (error) => {
      setFormError(describeError(error))
      setConfirmDeleteId(null)
    },
  })

  function openCreate() {
    setEditing(null)
    setValues(emptyValues())
    setErrors({})
    setFormError('')
    setNotice('')
    setFormOpen(true)
  }

  function openEdit(entry: JournalEntry) {
    setEditing(entry)
    setValues(valuesFromEntry(entry))
    setErrors({})
    setFormError('')
    setNotice('')
    setFormOpen(true)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  function closeForm() {
    setFormOpen(false)
    setEditing(null)
    setValues(emptyValues())
    setErrors({})
    setFormError('')
  }

  function toggleTechnique(id: string) {
    setValues((prev) =>
      prev.technique_ids.includes(id)
        ? { ...prev, technique_ids: prev.technique_ids.filter((x) => x !== id) }
        : prev.technique_ids.length >= 20
          ? prev
          : { ...prev, technique_ids: [...prev.technique_ids, id] },
    )
  }

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setNotice('')
    const nextErrors = validate(values)
    if (Object.keys(nextErrors).length > 0) {
      const flat: Record<string, string> = {}
      for (const [field, messages] of Object.entries(nextErrors)) flat[field] = messages[0] ?? ''
      setErrors(flat)
      setFormError('Controlla i campi evidenziati.')
      return
    }
    setErrors({})
    setFormError('')
    saveMutation.mutate({
      entry: editing,
      input: {
        date: values.date,
        duration_minutes: Number(values.duration_minutes),
        feeling: values.feeling as Feeling,
        technique_ids: values.technique_ids,
        notes: values.notes.trim() ? values.notes.trim() : null,
      },
    })
  }

  return (
    <section className="view">
      <PageHeader
        title="Diario di pratica"
        subtitle="Ogni sessione contata è un gradino in più. Registra, correggi, conserva."
        actions={
          !formOpen ? (
            <button type="button" className="btn btn-primary" onClick={openCreate}>
              <Plus size={17} aria-hidden="true" />
              Nuova sessione
            </button>
          ) : undefined
        }
      />

      <div aria-live="polite">
        {notice ? <Alert tone="success">{notice}</Alert> : null}
      </div>

      {formOpen ? (
        <section className="panel journal-form" aria-labelledby="journal-form-title">
          <div className="panel-head">
            <h2 id="journal-form-title">{editing ? 'Modifica la sessione' : 'Registra una sessione'}</h2>
            <button type="button" className="btn btn-ghost btn-sm" onClick={closeForm}>
              <X size={16} aria-hidden="true" />
              Chiudi
            </button>
          </div>

          {formError ? <Alert>{formError}</Alert> : null}

          <form onSubmit={handleSubmit} noValidate>
            <div className="form-row">
              <TextField
                id="entry-date"
                type="date"
                label="Data"
                max={todayISO()}
                value={values.date}
                onChange={(e) => setValues((p) => ({ ...p, date: e.target.value }))}
                error={errors.date}
                required
              />
              <TextField
                id="entry-duration"
                type="number"
                inputMode="numeric"
                label="Durata (minuti)"
                min={1}
                max={1440}
                placeholder="60"
                value={values.duration_minutes}
                onChange={(e) => setValues((p) => ({ ...p, duration_minutes: e.target.value }))}
                error={errors.duration_minutes}
                required
              />
            </div>

            <RadioChips
              name="entry-feeling"
              legend="Come ti sei sentito"
              options={FEELINGS.map((f) => ({ value: f.value, label: f.label }))}
              value={values.feeling}
              onChange={(value) => setValues((p) => ({ ...p, feeling: value }))}
              error={errors.feeling}
            />

            {techniqueOptions.length > 0 ? (
              <div className="field">
                <span className="radio-legend">Tecniche lavorate</span>
                <ToggleChips
                  legend="Tecniche lavorate durante la sessione"
                  options={techniqueOptions}
                  selected={values.technique_ids}
                  onToggle={toggleTechnique}
                  hint={`Scelte libere, fino a 20 tecniche. Selezionate: ${values.technique_ids.length}.`}
                />
                {errors.technique_ids ? (
                  <p className="field-error" role="alert">
                    {errors.technique_ids}
                  </p>
                ) : null}
              </div>
            ) : techniquesQuery.isError ? (
              <p className="field-hint">
                Catalogo tecniche non raggiungibile: puoi registrare la sessione senza tecniche.
              </p>
            ) : null}

            <TextAreaField
              id="entry-notes"
              label="Note"
              rows={4}
              maxLength={5000}
              placeholder="Cosa ha funzionato, cosa cercare la prossima volta…"
              hint={`${values.notes.length}/5000 caratteri.`}
              value={values.notes}
              onChange={(e) => setValues((p) => ({ ...p, notes: e.target.value }))}
              error={errors.notes}
            />

            <div className="form-actions">
              <button type="submit" className="btn btn-primary" disabled={saveMutation.isPending}>
                {saveMutation.isPending ? 'Salvataggio…' : editing ? 'Salva modifiche' : 'Registra sessione'}
              </button>
              <button type="button" className="btn btn-ghost" onClick={closeForm}>
                Annulla
              </button>
            </div>
          </form>
        </section>
      ) : null}

      {journalQuery.isPending ? <Loader label="Sfogliamo il diario…" /> : null}
      {journalQuery.isError ? (
        <ErrorPanel error={journalQuery.error} retry={journalQuery.refetch} />
      ) : null}

      {journalQuery.isSuccess && entries.length === 0 && !formOpen ? (
        <EmptyState
          icon={<NotebookPen size={26} />}
          title="Il diario è ancora vuoto"
          text="La prima riga la scrive il tuo allenamento: registra la sessione di oggi."
          action={
            <button type="button" className="btn btn-primary" onClick={openCreate}>
              <Plus size={17} aria-hidden="true" />
              Registra la prima sessione
            </button>
          }
        />
      ) : null}

      {entries.length > 0 ? (
        <ul className="journal-list">
          {entries.map((entry) => {
            const feeling = feelingMeta(entry.feeling)
            const ids = Array.isArray(entry.technique_ids) ? entry.technique_ids : []
            return (
              <li key={entry.id} className="journal-card">
                <div className="journal-meta">
                  <span className="journal-date">
                    <CalendarDays size={15} aria-hidden="true" />
                    {formatDate(entry.date)}
                  </span>
                  <span className="journal-duration">
                    <Clock3 size={15} aria-hidden="true" />
                    {formatDuration(entry.duration_minutes)}
                  </span>
                  <span className="journal-feeling">
                    <span className="feeling-dot" style={{ backgroundColor: feeling.dot }} aria-hidden="true" />
                    {feeling.label}
                  </span>
                </div>
                {ids.length > 0 ? (
                  <p className="journal-techniques">
                    {ids.slice(0, 6).map((id) => techniqueNames.get(id) ?? id).join(' · ')}
                    {ids.length > 6 ? ` +${ids.length - 6} altre` : ''}
                  </p>
                ) : null}
                {entry.notes ? <p className="journal-notes">{entry.notes}</p> : null}
                <div className="journal-actions" role="group" aria-label={`Azioni sulla sessione del ${formatDate(entry.date)}`}>
                  {confirmDeleteId === entry.id ? (
                    <>
                      <span className="confirm-label">Eliminare definitivamente?</span>
                      <button
                        type="button"
                        className="btn btn-danger btn-sm"
                        onClick={() => deleteMutation.mutate(entry.id)}
                        disabled={deleteMutation.isPending}
                      >
                        Sì, elimina
                      </button>
                      <button
                        type="button"
                        className="btn btn-outline btn-sm"
                        onClick={() => setConfirmDeleteId(null)}
                      >
                        Annulla
                      </button>
                    </>
                  ) : (
                    <>
                      <button type="button" className="btn btn-outline btn-sm" onClick={() => openEdit(entry)}>
                        <Pencil size={14} aria-hidden="true" />
                        Modifica
                      </button>
                      <button
                        type="button"
                        className="btn btn-ghost btn-sm btn-danger-text"
                        onClick={() => setConfirmDeleteId(entry.id)}
                        disabled={deleteMutation.isPending}
                      >
                        <Trash2 size={14} aria-hidden="true" />
                        Elimina
                      </button>
                    </>
                  )}
                </div>
              </li>
            )
          })}
        </ul>
      ) : null}
    </section>
  )
}
