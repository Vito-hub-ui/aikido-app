import { type ReactNode } from 'react'
import { RotateCcw } from 'lucide-react'
import { describeError } from '../../api/errors'

export function Loader({ label = 'Caricamento…' }: { label?: string }) {
  return (
    <div className="loader" role="status">
      <span className="loader-ring" aria-hidden="true" />
      <p>{label}</p>
    </div>
  )
}

export function PageHeader({
  title,
  subtitle,
  actions,
}: {
  title: string
  subtitle?: ReactNode
  actions?: ReactNode
}) {
  return (
    <div className="page-header">
      <div className="page-header-text">
        <h1>{title}</h1>
        {subtitle ? <p className="page-subtitle">{subtitle}</p> : null}
      </div>
      {actions ? <div className="page-header-actions">{actions}</div> : null}
    </div>
  )
}

export function ErrorPanel({ error, retry }: { error: unknown; retry?: () => void }) {
  return (
    <div className="panel-error" role="alert">
      <p className="panel-error-title">Qualcosa non ha risposto</p>
      <p>{describeError(error)}</p>
      {retry ? (
        <button type="button" className="btn btn-outline" onClick={retry}>
          <RotateCcw size={16} aria-hidden="true" />
          Riprova
        </button>
      ) : null}
    </div>
  )
}

export function EmptyState({
  icon,
  title,
  text,
  action,
}: {
  icon?: ReactNode
  title: string
  text?: string
  action?: ReactNode
}) {
  return (
    <div className="empty-state">
      {icon ? <span className="empty-icon" aria-hidden="true">{icon}</span> : null}
      <p className="empty-title">{title}</p>
      {text ? <p className="empty-text">{text}</p> : null}
      {action}
    </div>
  )
}
