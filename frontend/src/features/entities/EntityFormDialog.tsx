import { zodResolver } from '@hookform/resolvers/zod'
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { toast } from 'sonner'
import { z } from 'zod'
import { ImagePicker } from '@/components/ImagePicker'
import { Button } from '@/components/ui/button'
import { Dialog } from '@/components/ui/dialog'
import { Field, Input, Textarea } from '@/components/ui/input'
import { ApiError } from '@/lib/api'
import { useCategories, useSaveEntity } from '@/lib/queries'
import type { Entity } from '@/lib/types'

const schema = z.object({
  name: z.string().trim().min(1, 'Give it a name').max(20, 'At most 20 characters'),
  category: z.string().max(30, 'At most 30 characters'),
  comments: z.string().max(1000, 'At most 1000 characters'),
})
type Values = z.infer<typeof schema>

export function EntityFormDialog({
  open,
  onOpenChange,
  entity,
}: {
  open: boolean
  onOpenChange: (open: boolean) => void
  entity?: Entity
}) {
  return (
    <Dialog
      open={open}
      onOpenChange={onOpenChange}
      title={entity ? 'Edit collection' : 'New collection'}
      description="A person, pet, place or thing whose moments you want to keep."
    >
      {/* Mounted only while open, so each opening starts with fresh form state. */}
      <EntityForm entity={entity} onDone={() => onOpenChange(false)} />
    </Dialog>
  )
}

function EntityForm({ entity, onDone }: { entity?: Entity; onDone: () => void }) {
  const save = useSaveEntity(entity?.id)
  const { data: categories = [] } = useCategories()
  const [cover, setCover] = useState<File[]>([])
  const [removeCover, setRemoveCover] = useState(false)
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors },
  } = useForm<Values>({
    resolver: zodResolver(schema),
    defaultValues: {
      name: entity?.name ?? '',
      category: entity?.category ?? '',
      comments: entity?.comments ?? '',
    },
  })

  const onSubmit = handleSubmit(async (values) => {
    try {
      await save.mutateAsync({ ...values, cover: cover[0] ?? null, removeCover })
      toast.success(entity ? 'Collection updated' : 'Collection created')
      onDone()
    } catch (e) {
      if (e instanceof ApiError) {
        const fields = e.fieldErrors
        const map: Record<string, keyof Values | 'root'> = {
          name: 'name',
          category: 'category',
          comments: 'comments',
        }
        let handled = false
        for (const [key, target] of Object.entries(map)) {
          if (fields[key]) {
            setError(target as keyof Values, { message: fields[key] })
            handled = true
          }
        }
        if (fields.cover_file) toast.error(fields.cover_file)
        else if (!handled) toast.error(e.message)
      } else toast.error('Something went wrong. Please try again.')
    }
  })

  const hasExistingCover = !!entity?.cover && !removeCover && cover.length === 0

  return (
    <form onSubmit={onSubmit} className="space-y-4" noValidate>
      <Field label="Name" htmlFor="entity-name" error={errors.name?.message}>
        <Input id="entity-name" autoFocus maxLength={20} {...register('name')} />
      </Field>
      <Field
        label="Group"
        htmlFor="entity-category"
        hint="Optional, for example Family or Pets"
        error={errors.category?.message}
      >
        <Input
          id="entity-category"
          list="category-options"
          maxLength={30}
          {...register('category')}
        />
        <datalist id="category-options">
          {categories.map((c) => (
            <option key={c} value={c} />
          ))}
        </datalist>
      </Field>
      <Field label="Details" htmlFor="entity-comments" error={errors.comments?.message}>
        <Textarea id="entity-comments" maxLength={1000} {...register('comments')} />
      </Field>
      <div className="space-y-2">
        <p className="text-sm font-medium">Photo</p>
        {hasExistingCover && (
          <div className="flex items-center gap-3">
            <img src={entity!.cover!} alt="" className="h-16 w-16 rounded-lg object-cover" />
            <Button type="button" variant="ghost" size="sm" onClick={() => setRemoveCover(true)}>
              Remove photo
            </Button>
          </div>
        )}
        <ImagePicker files={cover} onChange={setCover} label="Choose a photo" />
      </div>
      <div className="flex justify-end gap-2 pt-2">
        <Button type="button" variant="outline" onClick={onDone}>
          Cancel
        </Button>
        <Button type="submit" loading={save.isPending}>
          {entity ? 'Save changes' : 'Create collection'}
        </Button>
      </div>
    </form>
  )
}
