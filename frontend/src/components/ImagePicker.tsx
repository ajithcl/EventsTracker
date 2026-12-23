import { ImagePlus, X } from 'lucide-react'
import { useEffect, useMemo, useRef, useState } from 'react'
import { IMAGE_ACCEPT, validateImageFile } from '@/lib/images'
import { cn } from '@/lib/utils'

interface Props {
  files: File[]
  onChange: (files: File[]) => void
  multiple?: boolean
  max?: number
  label?: string
}

/** Drag-and-drop (or click) image chooser with previews. */
export function ImagePicker({ files, onChange, multiple, max = 10, label }: Props) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [over, setOver] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const urls = useMemo(() => files.map((f) => URL.createObjectURL(f)), [files])
  useEffect(() => () => urls.forEach((u) => URL.revokeObjectURL(u)), [urls])

  const add = (incoming: FileList | File[]) => {
    const accepted: File[] = []
    let problem: string | null = null
    for (const file of Array.from(incoming)) {
      const err = validateImageFile(file)
      if (err) problem = err
      else accepted.push(file)
    }
    setError(problem)
    if (!accepted.length) return
    onChange(multiple ? [...files, ...accepted].slice(0, max) : [accepted[0]])
  }

  return (
    <div>
      <div
        role="button"
        tabIndex={0}
        aria-label={label ?? 'Choose images'}
        onClick={() => inputRef.current?.click()}
        onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && inputRef.current?.click()}
        onDragOver={(e) => {
          e.preventDefault()
          setOver(true)
        }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => {
          e.preventDefault()
          setOver(false)
          add(e.dataTransfer.files)
        }}
        className={cn(
          'flex cursor-pointer flex-col items-center justify-center gap-1 rounded-xl border-2 border-dashed border-border bg-surface-2/50 px-4 py-6 text-center text-sm text-muted transition-colors hover:border-brand hover:text-brand',
          over && 'border-brand bg-brand-soft text-brand',
        )}
      >
        <ImagePlus className="h-6 w-6" />
        <span>
          <span className="font-medium text-foreground">
            Drop {multiple ? 'images' : 'an image'}
          </span>{' '}
          or click to browse
        </span>
        <span className="text-xs">JPG, PNG, GIF or WEBP, up to 5 MB</span>
        <input
          ref={inputRef}
          type="file"
          hidden
          accept={IMAGE_ACCEPT}
          multiple={multiple}
          data-testid="image-input"
          onChange={(e) => {
            if (e.target.files) add(e.target.files)
            e.target.value = ''
          }}
        />
      </div>
      {error && (
        <p role="alert" className="mt-2 text-xs text-danger">
          {error}
        </p>
      )}
      {files.length > 0 && (
        <ul className="mt-3 flex flex-wrap gap-2">
          {files.map((file, i) => (
            <li key={`${file.name}-${i}`} className="relative">
              <img src={urls[i]} alt={file.name} className="h-16 w-16 rounded-lg object-cover" />
              <button
                type="button"
                aria-label={`Remove ${file.name}`}
                onClick={() => onChange(files.filter((_, j) => j !== i))}
                className="absolute -right-1.5 -top-1.5 flex h-5 w-5 cursor-pointer items-center justify-center rounded-full bg-foreground text-background"
              >
                <X className="h-3 w-3" />
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
