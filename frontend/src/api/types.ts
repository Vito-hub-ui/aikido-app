// Tipi allineati al contratto docs/API_FASE_1.md

export type BeltLevel = '6kyu' | '5kyu' | '4kyu' | '3kyu' | '2kyu' | '1kyu' | 'shodan'

export type TechniqueCategory = 'immobilizzazione' | 'proiezione' | 'armi' | 'ukemi'

export type Feeling = 'energico' | 'buono' | 'stanco' | 'concentrato'

export interface User {
  id: string
  name: string
  email: string
  belt_level: string
  created_at: string
}

export interface Belt {
  id: string
  name: string
  color: string
  description?: string
  hex?: string
}

export interface TechniqueSummary {
  id: string
  name: string
  kanji?: string
  category: string
  subtitle?: string
  description?: string
  belt_levels?: string[]
}

export interface Technique extends TechniqueSummary {
  steps?: string[]
  tip?: string
}

export interface GlossaryTerm {
  id: string
  term: string
  kanji?: string
  pronunciation?: string
  translation?: string
  category?: string
}

export interface QuizListItem {
  id: string
  title: string
  level?: string
  description?: string
  question_count?: number
}

export interface QuizOption {
  id: string
  text: string
}

export interface QuizQuestion {
  id: string
  prompt: string
  options?: QuizOption[]
}

export interface QuizDetail {
  id: string
  title: string
  level?: string
  description?: string
  questions?: QuizQuestion[]
}

export interface AttemptAnswerInput {
  question_id: string
  option_id: string
}

export interface AttemptAnswerResult {
  question_id: string
  selected_option_id?: string | null
  correct_option_id?: string | null
  is_correct: boolean
  explanation?: string
}

export interface AttemptResult {
  id: string
  quiz_id: string
  score: number
  correct: number
  total: number
  answers?: AttemptAnswerResult[]
  created_at: string
}

export interface JournalEntryInput {
  date: string
  duration_minutes: number
  feeling: Feeling
  technique_ids: string[]
  notes?: string | null
}

export interface JournalEntry extends JournalEntryInput {
  id: string
  created_at: string
  updated_at: string
}

export interface RecentQuizResult {
  id: string
  quiz_id: string
  score: number
  correct?: number
  total?: number
  created_at: string
}

export interface Stats {
  sessions: number
  total_minutes: number
  quizzes_taken: number
  recent_quizzes?: RecentQuizResult[]
}
