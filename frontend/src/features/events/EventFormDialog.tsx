import { zodResolver } from '@hookform/resolvers/zod'
import { Trash2 } from 'lucide-react'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { toast } from 'sonner'
import { z } from 'zod'
import { ImagePicker } from '@/components/ImagePicker'
import { TagInput } from '@/components/TagInput'
import { Button } from '@/components/ui/button'
import { Dialog } from '@/components/ui/dialog'
import { Field, Input, Textarea } from '@/components/ui/input'
import { ApiError } from '@/lib/api'
import {
  deleteEventImage,
  uploadEventImage,
  useRefreshData,
  useSaveEvent,
  useTags,
} from '@/lib/queries'
import type { EventItem } from '@/lib/types'

const schema = z.object({
  name: z.string().trim().min(1, 'Give this moment a name').max(25, 'At most 25 characters'),
  date: z.string().min(1, 'Pick a date'),
  comments: z.string().max(500, 'At most 500 characters'),
})
type Values = z.infer<typeof schema>

const today = () => new Date().toLocaleDateString('en-CA') // YYYY-MM-DD in local time
const MAX_IMAGES = 10

export function EventFormDialog({
  open,
  onOpenChange,
  entityId,
  event,
}: {
  open: boolean
  onOpenChange: (open: boolean) => void
  entityId: string
  event?: EventItem
}) {
  const [busy, setBusy] = useState(false)
  return (
    <Dialog
      open={open}
      onOpenChange={(o) => !busy && onOpenChange(o)}
      title={event ? 'Edit moment' : 'Add a moment'}
      description="Capture what happened and attach a few photos."
      wide
    >
      {/* Mounted only while open, so each opening starts with fresh form state. */}
      <EventForm
        entityId={entityId}
        event={event}
        busy={busy}
        setBusy={setBusy}
        onDone={() => onOpenChange(false)}
      />
    </Dialog>
  )
}

function EventForm({
  entityId,
  event,
  busy,
  setBusy,
  onDone,
}: {
  entityId: string
  event?: EventItem
  busy: boolean
  setBusy: (b: boolean) => void
  onDone: () => void
}) {
  const save = useSaveEvent(event?.id)
  const refresh = useRefreshData()
  const { data: tagList = [] } = useTags()
  const [tags, setTags] = useState<string[]>(event?.tag_list.map((t) => t.name) ?? [])
  const [newFiles, setNewFiles] = useState<File[]>([])
  const [removedImages, setRemovedImages] = useState<string[]>([])
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors },
  } = useForm<Values>({
    resolver: zodResolver(schema),
    defaultValues: {
      name: event?.name ?? '',
      date: event?.date ?? today(),
      comments: event?.comments ?? '',
    },
  })

  const keptImages = (event?.images ?? []).filter((i) => !removedImages.includes(i.id))
  const room = MAX_IMAGES - keptImages.length

  const onSubmit = handleSubmit(async (values) => {
    setBusy(true)
    try {
      const saved = await save.mutateAsync({
        ...values,
        tags,
        ...(event ? {} : { entity: entityId }),
      })
      let failed = 0
      for (const id of removedImages) await deleteEventImage(saved.id, id).catch(() => failed++)
      for (const file of newFiles) await uploadEventImage(saved.id, file).catch(() => failed++)
      await refresh()
      if (failed)
        toast.warning(`Moment saved, but ${failed} image change${failed > 1 ? 's' : ''} failed`)
      else toast.success(event ? 'Moment updated' : 'Moment added')
      onDone()
    } catch (e) {
      if (e instanceof ApiError) {
        const f = e.fieldErrors
        if (f.name) setError('name', { message: f.name })
        else if (f.date) setError('date', { message: f.date })
        else if (f.comments) setError('comments', { message: f.comments })
        else toast.error(e.message)
      } else toast.error('Something went wrong. Please try again.')
    } finally {
      setBusy(false)
    }
  })

  return (
    <form onSubmit={onSubmit} className="space-y-4" noValidate>
      <div className="grid gap-4 sm:grid-cols-[1fr_11rem]">
        <Field label="What happened?" htmlFor="event-name" error={errors.name?.message}>
          <Input id="event-name" autoFocus maxLength={25} {...register('name')} />
        </Field>
        <Field label="Date" htmlFor="event-date" error={errors.date?.message}>
          <Input id="event-date" type="date" {...register('date')} />
        </Field>
      </div>
      <Field label="Details" htmlFor="event-comments" error={errors.comments?.message}>
        <Textarea id="event-comments" maxLength={500} {...register('comments')} />
      </Field>
      <div className="space-y-1.5">
        <p className="text-sm font-medium">Tags</p>
        <TagInput value={tags} onChange={setTags} suggestions={tagList.map((t) => t.name)} />
      </div>
      <div className="space-y-2">
        <p className="text-sm font-medium">Photos</p>
        {keptImages.length > 0 && (
          <ul className="flex flex-wrap gap-2">
            {keptImages.map((img) => (
              <li key={img.id} className="relative">
                <img src={img.thumbnail_url} alt="" className="h-16 w-16 rounded-lg object-cover" />
                <button
                  type="button"
                  aria-label="Remove photo"
                  onClick={() => setRemovedImages((r) => [...r, img.id])}
                  className="absolute -right-1.5 -top-1.5 flex h-6 w-6 cursor-pointer items-center justify-center rounded-full bg-danger text-white"
                >
                  <Trash2 className="h-3 w-3" />
                </button>
              </li>
            ))}
          </ul>
        )}
        {room > 0 ? (
          <ImagePicker
            multiple
            max={room}
            files={newFiles}
            onChange={setNewFiles}
            label="Choose photos"
          />
        ) : (
          <p className="text-xs text-muted">This moment has the maximum of {MAX_IMAGES} photos.</p>
        )}
      </div>
      <div className="flex justify-end gap-2 pt-2">
        <Button type="button" variant="outline" disabled={busy} onClick={onDone}>
          Cancel
        </Button>
        <Button type="submit" loading={busy}>
          {event ? 'Save changes' : 'Add moment'}
        </Button>
      </div>
    </form>
  )
}
