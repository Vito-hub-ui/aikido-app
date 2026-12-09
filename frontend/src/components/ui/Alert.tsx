import type { ReactNode } from 'react'
import { CircleAlert, CircleCheck, Info } from 'lucide-react'

interface AlertProps {
  children: ReactNode
  tone?: 'error' | 'success' | 'info'
}

export function Alert({ children, tone = 'error' }: AlertProps) {
  if (!children) return null
  const Icon = tone === 'error' ? CircleAlert : tone === 'success' ? CircleCheck : Info
  return (
    <div className={`alert alert-${tone}`} role={tone === 'error' ? 'alert' : 'status'}>
      <Icon size={18} aria-hidden="true" />
      <p>{children}</p>
    </div>
  )
}
