import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { SearchX } from 'lucide-react'
import { api } from '../../api/client'
import { queryKeys } from '../../api/keys'
import type { Belt, TechniqueSummary } from '../../api/types'
import { resolveBelts } from '../../lib/belts'
import { CATEGORIES, categoryLabel } from '../../lib/format'
import { RadioChips } from '../../components/ui/RadioChips'
import { SelectField } from '../../components/ui/TextField'
import { EmptyState, ErrorPanel, Loader, PageHeader } from '../../components/ui/StateBlocks'
import { useDocumentTitle } from '../../lib/useDocumentTitle'

export default function TechniquesPage() {
  useDocumentTitle('Tecniche · Aikidō no Michi')
  const [category, setCategory] = useState('')
  const [beltLevel, setBeltLevel] = useState('')

  const beltsQuery = useQuery({
    queryKey: queryKeys.belts,
    queryFn: ({ signal }) => api.get<Belt[]>('/belts', signal),
    staleTime: Infinity,
  })
  const belts = resolveBelts(Array.isArray(beltsQuery.data) ? beltsQuery.data : undefined)

  const techniquesQuery = useQuery({
    queryKey: queryKeys.techniques(category, beltLevel),
    queryFn: ({ signal }) => {
      const params = new URLSearchParams()
      if (category) params.set('category', category)
      if (beltLevel) params.set('belt_level', beltLevel)
      const qs = params.toString()
      return api.get<TechniqueSummary[]>(`/techniques${qs ? `?${qs}` : ''}`, signal)
    },
  })

  const techniques = Array.isArray(techniquesQuery.data) ? techniquesQuery.data : []
  const hasFilters = category !== '' || beltLevel !== ''

  return (
    <section className="view">
      <PageHeader
        title="Tecniche"
        subtitle="Il catalogo del dojo: filtra per categoria o per il tuo grado e apri la scheda completa."
      />

      <div className="filter-bar">
        <RadioChips
          name="filter-category"
          legend="Categoria"
          value={category || 'all'}
          options={[{ value: 'all', label: 'Tutte' }, ...CATEGORIES.map((c) => ({ value: c.value, label: c.label }))]}
          onChange={(value) => setCategory(value === 'all' ? '' : value)}
        />
        <SelectField
          id="filter-belt"
          label="Grado"
          value={beltLevel}
          onChange={(e) => setBeltLevel(e.target.value)}
          className="filter-belt"
        >
          <option value="">Tutti i gradi</option>
          {belts.map((belt) => (
            <option key={belt.id} value={belt.id}>
              {belt.name}
            </option>
          ))}
        </SelectField>
      </div>

      {techniquesQuery.isPending ? <Loader label="Apriamo il catalogo…" /> : null}
      {techniquesQuery.isError ? <ErrorPanel error={techniquesQuery.error} retry={techniquesQuery.refetch} /> : null}

      {techniquesQuery.isSuccess && techniques.length === 0 ? (
        <EmptyState
          icon={<SearchX size={26} />}
          title="Nessuna tecnica con questi filtri"
          text="Allarga la ricerca: prova un’altra categoria o scegli «Tutti i gradi»."
          action={
            hasFilters ? (
              <button
                type="button"
                className="btn btn-outline"
                onClick={() => {
                  setCategory('')
                  setBeltLevel('')
                }}
              >
                Azzera i filtri
              </button>
            ) : undefined
          }
        />
      ) : null}

      {techniques.length > 0 ? (
        <ul className="card-grid">
          {techniques.map((technique) => (
            <li key={technique.id}>
              <Link to={`/app/tecniche/${technique.id}`} className="tech-card watermark" data-kanji={technique.kanji?.charAt(0) ?? '技'}>
                <span className="badge badge-cat">{categoryLabel(technique.category)}</span>
                <h3 className="tech-name">{technique.name}</h3>
                {technique.kanji ? (
                  <p className="tech-kanji" lang="ja">
                    {technique.kanji}
                  </p>
                ) : null}
                {technique.subtitle ? <p className="tech-sub">{technique.subtitle}</p> : null}
                {Array.isArray(technique.belt_levels) && technique.belt_levels.length > 0 ? (
                  <p className="tech-belts">{technique.belt_levels.map((level) => belts.find((b) => b.id === level)?.name ?? level).join(' · ')}</p>
                ) : null}
              </Link>
            </li>
          ))}
        </ul>
      ) : null}
    </section>
  )
}
