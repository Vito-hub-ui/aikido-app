import { describe, expect, it, vi } from 'vitest'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { RadioChips } from './RadioChips'

const OPTIONS = [
  { value: 'all', label: 'Tutte' },
  { value: 'proiezione', label: 'Proiezioni' },
  { value: 'armi', label: 'Armi' },
]

describe('RadioChips (filtro a selezione singola)', () => {
  it('espone un radiogroup con nome accessibile e una radio per opzione', () => {
    render(<RadioChips name="cat" legend="Categoria" value="all" options={OPTIONS} onChange={() => undefined} />)
    const group = screen.getByRole('radiogroup', { name: 'Categoria' })
    expect(within(group).getAllByRole('radio')).toHaveLength(3)
    expect(within(group).getByRole('radio', { name: 'Proiezioni' })).not.toBeChecked()
    expect(within(group).getByRole('radio', { name: 'Tutte' })).toBeChecked()
  })

  it('al click segnala il valore scelto al parent', async () => {
    const user = userEvent.setup()
    const onChange = vi.fn()
    render(<RadioChips name="cat" legend="Categoria" value="" options={OPTIONS} onChange={onChange} />)
    await user.click(screen.getByRole('radio', { name: 'Armi' }))
    expect(onChange).toHaveBeenCalledWith('armi')
  })

  it('mantiene una sola selezione controllata dal valore', async () => {
    const user = userEvent.setup()
    const seen: string[] = []
    const { rerender } = render(
      <RadioChips
        name="cat"
        legend="Categoria"
        value="all"
        options={OPTIONS}
        onChange={(v) => seen.push(v)}
      />,
    )
    await user.click(screen.getByRole('radio', { name: 'Proiezioni' }))
    rerender(
      <RadioChips
        name="cat"
        legend="Categoria"
        value="proiezione"
        options={OPTIONS}
        onChange={(v) => seen.push(v)}
      />,
    )
    expect(screen.getByRole('radio', { name: 'Proiezioni' })).toBeChecked()
    expect(screen.getByRole('radio', { name: 'Tutte' })).not.toBeChecked()
    expect(seen).toEqual(['proiezione'])
  })

  it('annuncia l’errore e collega il radiogroup via aria-describedby', () => {
    render(
      <RadioChips
        name="f"
        legend="Grado"
        value=""
        options={OPTIONS}
        onChange={() => undefined}
        error="Seleziona un grado."
      />,
    )
    expect(screen.getByRole('alert')).toHaveTextContent('Seleziona un grado.')
    expect(screen.getByRole('radiogroup', { name: 'Grado' })).toHaveAttribute('aria-describedby')
  })
})
