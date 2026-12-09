import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { BookMarked, CalendarPlus, Clock3, GraduationCap, NotebookPen, Sparkles } from 'lucide-react'
import { api } from '../../api/client'
import { queryKeys } from '../../api/keys'
import type { QuizListItem, Stats } from '../../api/types'
import { useAuth } from '../../auth/AuthContext'
import { EnsoDecor } from '../../components/ui/Enso'
import { ErrorPanel, Loader, PageHeader } from '../../components/ui/StateBlocks'
import { formatDate, formatDuration, plural } from '../../lib/format'
import { useDocumentTitle } from '../../lib/useDocumentTitle'

export default function DashboardPage() {
  useDocumentTitle('Bacheca · Aikidō no Michi')
  const { user } = useAuth()

  const statsQuery = useQuery({
    queryKey: queryKeys.stats,
    queryFn: ({ signal }) => api.get<Stats>('/stats', signal),
  })

  const quizzesQuery = useQuery({
    queryKey: queryKeys.quizzes,
    queryFn: ({ signal }) => api.get<QuizListItem[]>('/quizzes', signal),
    staleTime: 5 * 60 * 1000,
  })
  const quizTitles = new Map(
    (Array.isArray(quizzesQuery.data) ? quizzesQuery.data : []).map((quiz) => [quiz.id, quiz.title]),
  )

  const stats = statsQuery.data
  const recent = Array.isArray(stats?.recent_quizzes) ? stats.recent_quizzes : []
  const firstName = user?.name?.split(' ')[0] ?? ''

  return (
    <section className="view">
      <PageHeader
        title="La tua pratica"
        subtitle={
          firstName
            ? `Bentornato, ${firstName}. Il tatami ricorda ogni tuo respiro.`
            : 'Il tatami ricorda ogni tuo respiro.'
        }
      />

      {statsQuery.isPending ? <Loader label="Calcolo dei progressi…" /> : null}
      {statsQuery.isError ? <ErrorPanel error={statsQuery.error} retry={statsQuery.refetch} /> : null}

      {stats ? (
        <>
          <ul className="stats-grid">
            <li className="stat-card watermark" data-kanji="会">
              <span className="stat-icon" aria-hidden="true">
                <NotebookPen size={18} />
              </span>
              <p className="stat-value">{stats.sessions}</p>
              <p className="stat-label">{plural(stats.sessions, 'Sessione a diario', 'Sessioni a diario')}</p>
            </li>
            <li className="stat-card watermark" data-kanji="時">
              <span className="stat-icon" aria-hidden="true">
                <Clock3 size={18} />
              </span>
              <p className="stat-value">{formatDuration(stats.total_minutes)}</p>
              <p className="stat-label">Tempo sul tatami</p>
            </li>
            <li className="stat-card watermark" data-kanji="試">
              <span className="stat-icon" aria-hidden="true">
                <GraduationCap size={18} />
              </span>
              <p className="stat-value">{stats.quizzes_taken}</p>
              <p className="stat-label">{plural(stats.quizzes_taken, 'Quiz completato', 'Quiz completati')}</p>
            </li>
          </ul>

          <div className="dash-columns">
            <section className="panel" aria-labelledby="recent-title">
              <div className="panel-head">
                <h2 id="recent-title">Ultimi quiz</h2>
                <Link to="/app/quiz" className="link-accent">
                  Vai ai quiz
                </Link>
              </div>
              {recent.length === 0 ? (
                <p className="panel-empty">
                  Nessun tentativo ancora.{' '}
                  <Link to="/app/quiz" className="link-accent">
                    Inizia dal quiz di base
                  </Link>
                  .
                </p>
              ) : (
                <ul className="recent-list">
                  {recent.map((attempt) => (
                    <li key={attempt.id}>
                      <Link to={`/app/quiz/${attempt.quiz_id}`} className="recent-item">
                        <span className="recent-quiz">{quizTitles.get(attempt.quiz_id) ?? attempt.quiz_id}</span>
                        <span className={`score-pill ${attempt.score >= 60 ? 'score-good' : 'score-low'}`}>
                          {attempt.score}%
                        </span>
                        <span className="recent-date">{formatDate(attempt.created_at)}</span>
                      </Link>
                    </li>
                  ))}
                </ul>
              )}
            </section>

            <section className="panel sensei-panel" aria-labelledby="sensei-card-title">
              <div className="panel-head">
                <h2 id="sensei-card-title">Sensei</h2>
                <span className="badge badge-phase">Fase 2</span>
              </div>
              <div className="sensei-body">
                <span className="sensei-icon" aria-hidden="true">
                  <Sparkles size={20} />
                </span>
                <p>
                  Il mentore che rileggerà il tuo diario e suggerirà correzioni personalizzate
                  arriva nella fase successiva del progetto. Per ora osserva, pratica e registra.
                </p>
              </div>
              <EnsoDecor className="sensei-enso" />
            </section>
          </div>

          <div className="quick-actions">
            <Link to="/app/diario" className="btn btn-primary">
              <CalendarPlus size={17} aria-hidden="true" />
              Registra una sessione
            </Link>
            <Link to="/app/tecniche" className="btn btn-outline">
              <BookMarked size={17} aria-hidden="true" />
              Sfoglia le tecniche
            </Link>
          </div>
        </>
      ) : null}
    </section>
  )
}
