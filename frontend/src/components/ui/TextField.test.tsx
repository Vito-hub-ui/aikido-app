import { describe, expect, it, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { TextField } from './TextField'

describe('TextField accessibile', () => {
  it('associa label, hint ed errore al campo', () => {
    render(
      <TextField
        id="email"
        label="Email"
        type="email"
        hint="Useremo l’email solo per l’accesso."
        error="Inserisci un indirizzo email valido."
        value=""
        onChange={() => undefined}
      />,
    )

    const input = screen.getByLabelText('Email')
    expect(input).toHaveAttribute('id', 'email')
    expect(input).toHaveAttribute('type', 'email')
    expect(input).toHaveAttribute('aria-invalid', 'true')

    const describedBy = input.getAttribute('aria-describedby')?.split(' ') ?? []
    expect(describedBy).toHaveLength(2)
    for (const id of describedBy) {
      expect(document.getElementById(id)).toBeInTheDocument()
    }

    const errorNode = screen.getByRole('alert')
    expect(errorNode).toHaveTextContent('Inserisci un indirizzo email valido.')
    expect(describedBy).toContain(errorNode.id)
  })

  it('senza errore non espone aria-invalid né role=alert', () => {
    render(<TextField id="name" label="Nome" value="" onChange={() => undefined} />)
    const input = screen.getByLabelText('Nome')
    expect(input).not.toHaveAttribute('aria-invalid')
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })

  it('consente la digitazione mantenendo il controllo label→input', async () => {
    const user = userEvent.setup()
    const onChange = vi.fn()
    render(<TextField id="n" label="Nome" value="" onChange={onChange} />)
    await user.type(screen.getByLabelText('Nome'), 'a')
    expect(onChange).toHaveBeenCalledTimes(1)
  })
})
