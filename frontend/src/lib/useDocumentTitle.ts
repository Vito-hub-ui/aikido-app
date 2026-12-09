import { useEffect } from 'react'

export const BRAND = 'Aikidō no Michi'

export function setAppTitle(title: string): void {
  document.title = title
}

// Ogni vista passa il proprio titolo completo (es. "Diario · Aikidō no Michi").
export function useDocumentTitle(title: string): void {
  useEffect(() => {
    setAppTitle(title)
  }, [title])
}
