import { Link, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, Lightbulb } from 'lucide-react'
import { api } from '../../api/client'
import { queryKeys } from '../../api/keys'
import type { Belt, Technique } from '../../api/types'
import { resolveBelts } from '../../lib/belts'
import { categoryLabel } from '../../lib/format'
import { ErrorPanel, Loader } from '../../components/ui/StateBlocks'
import { useDocumentTitle } from '../../lib/useDocumentTitle'

export default function TechniqueDetailPage() {
  const { id = '' } = useParams()
  const detailQuery = useQuery({
    queryKey: queryKeys.technique(id),
    queryFn: ({ signal }) => api.get<Technique>(`/techniques/${encodeURIComponent(id)}`, signal),
    enabled: id !== '',
  })
  const technique = detailQuery.data
  useDocumentTitle(technique?.name ? `${technique.name} · Tecniche · Aikidō no Michi` : 'Tecnica · Aikidō no Michi')

  const beltsQuery = useQuery({
    queryKey: queryKeys.belts,
    queryFn: ({ signal }) => api.get<Belt[]>('/belts', signal),
    staleTime: Infinity,
  })
  const belts = resolveBelts(Array.isArray(beltsQuery.data) ? beltsQuery.data : undefined)

  return (
    <section className="view view-narrow">
      <Link to="/app/tecniche" className="back-link">
        <ArrowLeft size={16} aria-hidden="true" />
        Tutte le tecniche
      </Link>

      {detailQuery.isPending ? <Loader label="Srotoliamo la pergamena…" /> : null}
      {detailQuery.isError ? (
        <ErrorPanel error={detailQuery.error} retry={detailQuery.refetch} />
      ) : null}

      {technique ? (
        <article className="tech-detail watermark-lg" data-kanji={technique.kanji ?? '技'}>
          <header className="tech-detail-head">
            <span className="badge badge-cat">{categoryLabel(technique.category)}</span>
            <h1>{technique.name}</h1>
            {technique.kanji ? (
              <p className="tech-kanji" lang="ja">
                {technique.kanji}
              </p>
            ) : null}
            {technique.subtitle ? <p className="tech-sub">{technique.subtitle}</p> : null}
            {Array.isArray(technique.belt_levels) && technique.belt_levels.length > 0 ? (
              <ul className="belt-tags" aria-label="Gradi in cui si studia">
                {technique.belt_levels.map((level) => (
                  <li key={level} className="belt-tag">
                    {belts.find((b) => b.id === level)?.name ?? level}
                  </li>
                ))}
              </ul>
            ) : null}
          </header>

          {technique.description ? <p className="tech-description">{technique.description}</p> : null}

          {Array.isArray(technique.steps) && technique.steps.length > 0 ? (
            <section aria-labelledby="steps-title" className="tech-section">
              <h2 id="steps-title">Esecuzione</h2>
              <ol className="step-list">
                {technique.steps.map((step, index) => (
                  <li key={index}>{step}</li>
                ))}
              </ol>
            </section>
          ) : null}

          {technique.tip ? (
            <aside className="tip-box">
              <span className="tip-icon" aria-hidden="true">
                <Lightbulb size={17} />
              </span>
              <div>
                <h2 className="tip-title">Consiglio del dojo</h2>
                <p>{technique.tip}</p>
              </div>
            </aside>
          ) : null}
        </article>
      ) : null}
    </section>
  )
}
