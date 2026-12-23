import { X } from 'lucide-react'
import { useState } from 'react'
import { Badge } from '@/components/ui/misc'
import { Input } from '@/components/ui/input'

interface Props {
  value: string[]
  onChange: (tags: string[]) => void
  suggestions?: string[]
  max?: number
}

/** Type a tag and press Enter or comma to add it. */
export function TagInput({ value, onChange, suggestions = [], max = 10 }: Props) {
  const [draft, setDraft] = useState('')

  const add = (raw: string) => {
    const name = raw.trim().slice(0, 30)
    if (!name || value.length >= max) return
    if (value.some((t) => t.toLowerCase() === name.toLowerCase())) return
    onChange([...value, name])
  }

  return (
    <div>
      {value.length > 0 && (
        <ul className="mb-2 flex flex-wrap gap-1.5">
          {value.map((tag) => (
            <li key={tag}>
              <Badge>
                {tag}
                <button
                  type="button"
                  aria-label={`Remove tag ${tag}`}
                  className="cursor-pointer rounded-full hover:text-danger"
                  onClick={() => onChange(value.filter((t) => t !== tag))}
                >
                  <X className="h-3 w-3" />
                </button>
              </Badge>
            </li>
          ))}
        </ul>
      )}
      <Input
        aria-label="Add tag"
        placeholder={value.length >= max ? 'Tag limit reached' : 'Type a tag, press Enter'}
        list="tag-suggestions"
        value={draft}
        disabled={value.length >= max}
        onChange={(e) => {
          const v = e.target.value
          if (v.endsWith(',')) {
            add(v.slice(0, -1))
            setDraft('')
          } else setDraft(v)
        }}
        onKeyDown={(e) => {
          if (e.key === 'Enter') {
            e.preventDefault()
            add(draft)
            setDraft('')
          } else if (e.key === 'Backspace' && !draft && value.length) onChange(value.slice(0, -1))
        }}
        onBlur={() => {
          add(draft)
          setDraft('')
        }}
      />
      <datalist id="tag-suggestions">
        {suggestions.map((s) => (
          <option key={s} value={s} />
        ))}
      </datalist>
    </div>
  )
}
