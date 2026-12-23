import { render, screen, fireEvent } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { ImagePicker } from './ImagePicker'
import { TagInput } from './TagInput'

function Tags({ initial = [] as string[] }) {
  const [tags, setTags] = useState(initial)
  return <TagInput value={tags} onChange={setTags} max={3} />
}

describe('TagInput', () => {
  it('adds on Enter, ignores duplicates, removes on click', async () => {
    const user = userEvent.setup()
    render(<Tags />)
    const input = screen.getByLabelText('Add tag')
    await user.type(input, 'Family{Enter}')
    await user.type(input, 'family{Enter}')
    await user.type(input, 'Trip,')
    expect(screen.getAllByRole('listitem')).toHaveLength(2)
    await user.click(screen.getByLabelText('Remove tag Family'))
    expect(screen.getAllByRole('listitem')).toHaveLength(1)
  })

  it('stops at the maximum', async () => {
    const user = userEvent.setup()
    render(<Tags initial={['a', 'b', 'c']} />)
    expect(screen.getByLabelText('Add tag')).toBeDisabled()
    expect(user).toBeDefined()
  })
})

describe('ImagePicker', () => {
  beforeEach(() => {
    URL.createObjectURL = vi.fn(() => 'blob:x')
    URL.revokeObjectURL = vi.fn()
  })

  it('accepts valid images and shows an error for others', () => {
    const onChange = vi.fn()
    render(<ImagePicker multiple files={[]} onChange={onChange} />)
    const input = screen.getByTestId('image-input')
    fireEvent.change(input, {
      target: { files: [new File(['x'], 'ok.png'), new File(['x'], 'bad.exe')] },
    })
    expect(onChange).toHaveBeenCalledWith([expect.objectContaining({ name: 'ok.png' })])
    expect(screen.getByRole('alert')).toHaveTextContent('bad.exe')
  })
})
