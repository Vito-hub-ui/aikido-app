import { useMemo, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { ArrowLeft, ArrowRight, Check, RotateCcw, Send, X } from 'lucide-react'
import { api } from '../../api/client'
import { describeError } from '../../api/errors'
import { queryKeys } from '../../api/keys'
import type { AttemptResult, QuizDetail, QuizQuestion } from '../../api/types'
import { RadioChips } from '../../components/ui/RadioChips'
import { Alert } from '../../components/ui/Alert'
import { ErrorPanel, Loader, PageHeader } from '../../components/ui/StateBlocks'
import { useDocumentTitle } from '../../lib/useDocumentTitle'

export default function QuizPlayPage() {
  const { id = '' } = useParams()
  const queryClient = useQueryClient()

  const quizQuery = useQuery({
    queryKey: queryKeys.quiz(id),
    queryFn: ({ signal }) => api.get<QuizDetail>(`/quizzes/${encodeURIComponent(id)}`, signal),
    enabled: id !== '',
  })

  const quiz = quizQuery.data
  const questions = useMemo<QuizQuestion[]>(
    () => (Array.isArray(quiz?.questions) ? quiz.questions : []),
    [quiz?.questions],
  )

  useDocumentTitle(quiz?.title ? `${quiz.title} · Quiz · Aikidō no Michi` : 'Quiz · Aikidō no Michi')

  const [step, setStep] = useState(0)
  const [answers, setAnswers] = useState<Record<string, string>>({})
  const [attempt, setAttempt] = useState<AttemptResult | null>(null)
  const [formError, setFormError] = useState('')

  const question = questions[step]
  const answeredCount = questions.filter((q) => answers[q.id]).length
  const allAnswered = questions.length > 0 && answeredCount === questions.length
  const firstUnanswered = questions.findIndex((q) => !answers[q.id])
  const progress = questions.length > 0 ? Math.round((answeredCount / questions.length) * 100) : 0

  const submitMutation = useMutation({
    mutationFn: () =>
      api.post<AttemptResult>(`/quizzes/${encodeURIComponent(id)}/attempts`, {
        answers: questions
          .filter((q) => answers[q.id])
          .map((q) => ({ question_id: q.id, option_id: answers[q.id] })),
      }),
    onSuccess: (result) => {
      setAttempt(result)
      setFormError('')
      void queryClient.invalidateQueries({ queryKey: queryKeys.stats })
      window.scrollTo({ top: 0 })
    },
    onError: (error) => setFormError(describeError(error)),
  })

  function handleSend() {
    setFormError('')
    if (!allAnswered) {
      setFormError(
        firstUnanswered >= 0
          ? `Rispondi a tutte le domande prima di inviare. La prossima da completare è la numero ${firstUnanswered + 1}.`
          : 'Rispondi a tutte le domande prima di inviare.',
      )
      if (firstUnanswered >= 0) setStep(firstUnanswered)
      return
    }
    submitMutation.mutate()
  }

  function retry() {
    setAttempt(null)
    setAnswers({})
    setStep(0)
    setFormError('')
  }

  if (quizQuery.isPending) {
    return (
      <section className="view view-narrow">
        <PageHeader title="Quiz" />
        <Loader label="Mescoliamo le domande…" />
      </section>
    )
  }
  if (quizQuery.isError) {
    return (
      <section className="view view-narrow">
        <PageHeader title="Quiz" />
        <ErrorPanel error={quizQuery.error} retry={quizQuery.refetch} />
      </section>
    )
  }
  if (!quiz) return null

  const questionById = new Map(questions.map((q) => [q.id, q]))
  const optionText = (question: QuizQuestion | undefined, optionId?: string | null) => {
    if (!question || !optionId) return 'Nessuna risposta'
    return question.options?.find((option) => option.id === optionId)?.text ?? optionId
  }

  return (
    <section className="view view-narrow">
      <Link to="/app/quiz" className="back-link">
        <ArrowLeft size={16} aria-hidden="true" />
        Tutti i quiz
      </Link>

      {attempt ? (
        <article className="quiz-result">
          <PageHeader title={quiz.title} subtitle="Correzione del tentativo" />
          <div className="score-block">
            <p className="score-value">{attempt.score}%</p>
            <p className="score-label">
              {attempt.correct}/{attempt.total} risposte esatte
            </p>
            <div className="score-meter" aria-hidden="true">
              <span className="score-meter-fill" style={{ width: `${Math.min(100, Math.max(0, attempt.score))}%` }} />
            </div>
          </div>

          <ul className="corrections">
            {(Array.isArray(attempt.answers) ? attempt.answers : []).map((answer, index) => {
              const q = questionById.get(answer.question_id)
              return (
                <li key={`${answer.question_id}-${index}`} className="correction-card">
                  <div className="correction-head">
                    <span className={`verdict ${answer.is_correct ? 'verdict-ok' : 'verdict-ko'}`}>
                      {answer.is_correct ? (
                        <Check size={14} aria-hidden="true" />
                      ) : (
                        <X size={14} aria-hidden="true" />
                      )}
                      {answer.is_correct ? 'Corretta' : 'Da rivedere'}
                    </span>
                    <h3>
                      Domanda {index + 1}
                      {q ? ` — ${q.prompt}` : ''}
                    </h3>
                  </div>
                  {!answer.is_correct ? (
                    <p className="correction-lines">
                      <span className="correction-given">
                        La tua risposta: <strong>{optionText(q, answer.selected_option_id)}</strong>
                      </span>
                      <span className="correction-right">
                        Risposta esatta: <strong>{optionText(q, answer.correct_option_id)}</strong>
                      </span>
                    </p>
                  ) : null}
                  {answer.explanation ? <p className="correction-explanation">{answer.explanation}</p> : null}
                </li>
              )
            })}
          </ul>

          <div className="form-actions">
            <button type="button" className="btn btn-primary" onClick={retry}>
              <RotateCcw size={16} aria-hidden="true" />
              Riprova il quiz
            </button>
            <Link to="/app/quiz" className="btn btn-outline">
              Altri quiz
            </Link>
          </div>
        </article>
      ) : questions.length === 0 ? (
        <Alert tone="info">Questo quiz non contiene domande disponibili.</Alert>
      ) : (
        <div className="quiz-play">
          <PageHeader title={quiz.title} subtitle={quiz.description} />

          <div className="quiz-progress">
            <p className="quiz-step-label" id={`step-${step}`} aria-live="polite">
              Domanda {step + 1} di {questions.length} · {answeredCount} risposte date
            </p>
            <div
              className="progress-track"
              role="progressbar"
              aria-valuemin={0}
              aria-valuemax={100}
              aria-valuenow={progress}
              aria-label="Avanzamento del quiz"
            >
              <span className="progress-fill" style={{ width: `${progress}%` }} />
            </div>
          </div>

          <div aria-live="assertive">{formError ? <Alert>{formError}</Alert> : null}</div>

          {question ? (
            <div className="question-panel">
              <p className="question-prompt" id={`question-${question.id}`}>
                {question.prompt}
              </p>
              <RadioChips
                name={`domanda-${question.id}`}
                legend={`Risposta alla domanda ${step + 1}`}
                legendHidden
                labelledBy={`question-${question.id}`}
                variant="list"
                value={answers[question.id] ?? ''}
                options={(question.options ?? []).map((option) => ({ value: option.id, label: option.text }))}
                onChange={(optionId) => {
                  setAnswers((prev) => ({ ...prev, [question.id]: optionId }))
                  setFormError('')
                }}
              />
            </div>
          ) : null}

          <div className="quiz-nav">
            <button
              type="button"
              className="btn btn-outline"
              onClick={() => setStep((s) => Math.max(0, s - 1))}
              disabled={step === 0}
            >
              <ArrowLeft size={16} aria-hidden="true" />
              Indietro
            </button>
            {step < questions.length - 1 ? (
              <button
                type="button"
                className="btn btn-primary"
                onClick={() => setStep((s) => Math.min(questions.length - 1, s + 1))}
              >
                Avanti
                <ArrowRight size={16} aria-hidden="true" />
              </button>
            ) : (
              <button
                type="button"
                className="btn btn-accent"
                onClick={handleSend}
                disabled={submitMutation.isPending}
              >
                <Send size={16} aria-hidden="true" />
                {submitMutation.isPending ? 'Invio…' : 'Invia risposte'}
              </button>
            )}
          </div>
        </div>
      )}
    </section>
  )
}
