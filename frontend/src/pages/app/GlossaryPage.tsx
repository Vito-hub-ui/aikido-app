import { useState, type FormEvent } from 'react'
import { Languages, Search } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { api } from '../../api/client'
import { queryKeys } from '../../api/keys'
import type { GlossaryTerm } from '../../api/types'
import { categoryLabel } from '../../lib/format'
import { EmptyState, ErrorPanel, Loader, PageHeader } from '../../components/ui/StateBlocks'
import { useDocumentTitle } from '../../lib/useDocumentTitle'

export default function GlossaryPage() {
  useDocumentTitle('Glossario · Aikidō no Michi')
  const [query, setQuery] = useState('')
  const [search, setSearch] = useState('')

  const termsQuery = useQuery({
    queryKey: queryKeys.glossary(search),
    queryFn: ({ signal }) => {
      const params = new URLSearchParams()
      if (search) params.set('search', search)
      const qs = params.toString()
      return api.get<GlossaryTerm[]>(`/glossary${qs ? `?${qs}` : ''}`, signal)
    },
  })

  const terms = Array.isArray(termsQuery.data) ? termsQuery.data : []

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setSearch(query.trim())
  }

  function clear() {
    setQuery('')
    setSearch('')
  }

  return (
    <section className="view">
      <PageHeader
        title="Glossario"
        subtitle="Kanji, pronunce e significati dell’aikidō. Cerca per termine, traduzione o categoria."
      />

      <form className="search-bar" onSubmit={handleSubmit} role="search">
        <div className="field search-field">
          <label htmlFor="glossary-search">Cerca un termine</label>
          <div className="search-wrap">
            <Search size={16} aria-hidden="true" className="search-icon" />
            <input
              id="glossary-search"
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="es. ikkyo, ukemi, kaeshi…"
              autoComplete="off"
            />
          </div>
        </div>
        <button type="submit" className="btn btn-primary">
          Cerca
        </button>
        {search ? (
          <button type="button" className="btn btn-ghost" onClick={clear}>
            Azzera
          </button>
        ) : null}
      </form>

      {termsQuery.isPending ? <Loader label="Consultiamo il glossario…" /> : null}
      {termsQuery.isError ? <ErrorPanel error={termsQuery.error} retry={termsQuery.refetch} /> : null}

      {termsQuery.isSuccess && terms.length === 0 ? (
        <EmptyState
          icon={<Languages size={26} />}
          title={search ? `Nessun termine per «${search}»` : 'Il glossario è vuoto'}
          text={
            search
              ? 'Prova con un kanji, una pronuncia diversa o azzera la ricerca per vedere tutti i termini.'
              : 'Quando il seed del catalogo sarà caricato, i termini compariranno qui.'
          }
          action={
            search ? (
              <button type="button" className="btn btn-outline" onClick={clear}>
                Azzera la ricerca
              </button>
            ) : undefined
          }
        />
      ) : null}

      {terms.length > 0 ? (
        <>
          <p className="result-count">
            {terms.length} {terms.length === 1 ? 'termine' : 'termini'}
            {search ? (
              <>
                {' '}
                per «<strong>{search}</strong>»
              </>
            ) : null}
          </p>
          <ul className="glossary-grid">
            {terms.map((term) => (
              <li key={term.id} className="glossary-card">
                <div className="glossary-head">
                  <h3>{term.term}</h3>
                  {term.kanji ? (
                    <span className="glossary-kanji" lang="ja">
                      {term.kanji}
                    </span>
                  ) : null}
                </div>
                {term.pronunciation ? <p className="glossary-pron">/{term.pronunciation}/</p> : null}
                {term.translation ? <p className="glossary-translation">{term.translation}</p> : null}
                {term.category ? <span className="badge badge-cat">{categoryLabel(term.category)}</span> : null}
              </li>
            ))}
          </ul>
        </>
      ) : null}
    </section>
  )
}
