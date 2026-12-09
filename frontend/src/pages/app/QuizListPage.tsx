import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { ChevronRight, GraduationCap } from 'lucide-react'
import { api } from '../../api/client'
import { queryKeys } from '../../api/keys'
import type { QuizListItem } from '../../api/types'
import { ErrorPanel, Loader, PageHeader } from '../../components/ui/StateBlocks'
import { plural } from '../../lib/format'
import { useDocumentTitle } from '../../lib/useDocumentTitle'

export default function QuizListPage() {
  useDocumentTitle('Quiz · Aikidō no Michi')
  const quizzesQuery = useQuery({
    queryKey: queryKeys.quizzes,
    queryFn: ({ signal }) => api.get<QuizListItem[]>('/quizzes', signal),
  })
  const quizzes = Array.isArray(quizzesQuery.data) ? quizzesQuery.data : []

  return (
    <section className="view">
      <PageHeader
        title="Quiz"
        subtitle="Metti alla prova lo studio: le risposte si scoprono solo dopo l’invio, come un esame di grado."
      />

      {quizzesQuery.isPending ? <Loader label="Prepariamo le domande…" /> : null}
      {quizzesQuery.isError ? (
        <ErrorPanel error={quizzesQuery.error} retry={quizzesQuery.refetch} />
      ) : null}

      {quizzes.length > 0 ? (
        <ul className="quiz-list">
          {quizzes.map((quiz) => (
            <li key={quiz.id}>
              <Link to={`/app/quiz/${quiz.id}`} className="quiz-card">
                <span className="quiz-icon" aria-hidden="true">
                  <GraduationCap size={20} />
                </span>
                <span className="quiz-info">
                  <span className="quiz-title">{quiz.title}</span>
                  {quiz.description ? <span className="quiz-desc">{quiz.description}</span> : null}
                  <span className="quiz-meta">
                    {quiz.level ? <span className="badge badge-cat">{quiz.level}</span> : null}
                    {typeof quiz.question_count === 'number'
                      ? `${quiz.question_count} ${plural(quiz.question_count, 'domanda', 'domande')}`
                      : 'a risposta multipla'}
                  </span>
                </span>
                <ChevronRight size={18} aria-hidden="true" className="quiz-arrow" />
              </Link>
            </li>
          ))}
        </ul>
      ) : null}
    </section>
  )
}
