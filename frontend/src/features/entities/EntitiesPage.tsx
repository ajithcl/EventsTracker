import { Plus, Search, Users } from 'lucide-react'
import { useMemo, useState } from 'react'
import { toast } from 'sonner'
import { Button } from '@/components/ui/button'
import { ConfirmDialog } from '@/components/ui/dialog'
import { Input, Select } from '@/components/ui/input'
import { EmptyState, PageHeader, Skeleton } from '@/components/ui/misc'
import { useDebounced } from '@/lib/hooks'
import { useCategories, useDeleteEntity, useEntities } from '@/lib/queries'
import type { Entity } from '@/lib/types'
import { EntityCard } from './EntityCard'
import { EntityFormDialog } from './EntityFormDialog'

export function EntitiesPage() {
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')
  const [ordering, setOrdering] = useState('name')
  const debounced = useDebounced(search)
  const { data: categories = [] } = useCategories()
  const query = useEntities({
    search: debounced || undefined,
    category: category || undefined,
    ordering,
  })
  const entities = useMemo(() => query.data?.pages.flatMap((p) => p.results) ?? [], [query.data])
  const total = query.data?.pages[0]?.count ?? 0

  const [formOpen, setFormOpen] = useState(false)
  const [editing, setEditing] = useState<Entity | undefined>()
  const [deleting, setDeleting] = useState<Entity | null>(null)
  const remove = useDeleteEntity()

  const openCreate = () => {
    setEditing(undefined)
    setFormOpen(true)
  }
  const filtered = !!debounced || !!category

  return (
    <>
      <PageHeader
        title="Entities"
        subtitle={query.isSuccess ? `${total} ${total === 1 ? 'entity' : 'entities'}` : undefined}
        actions={
          <Button onClick={openCreate}>
            <Plus className="h-4 w-4" /> New entity
          </Button>
        }
      />

      <div className="mb-6 flex flex-wrap gap-3">
        <div className="relative min-w-52 flex-1">
          <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-muted" />
          <Input
            aria-label="Search entities"
            placeholder="Search entities"
            className="pl-10"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <Select
          aria-label="Category"
          className="w-44"
          value={category}
          onChange={(e) => setCategory(e.target.value)}
        >
          <option value="">All categories</option>
          {categories.map((c) => (
            <option key={c}>{c}</option>
          ))}
        </Select>
        <Select
          aria-label="Sort by"
          className="w-48"
          value={ordering}
          onChange={(e) => setOrdering(e.target.value)}
        >
          <option value="name">Name A to Z</option>
          <option value="-name">Name Z to A</option>
          <option value="-last_event">Latest activity</option>
          <option value="-event_count">Most events</option>
          <option value="-created">Newest first</option>
        </Select>
      </div>

      {query.isPending ? (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <Skeleton key={i} className="h-72" />
          ))}
        </div>
      ) : query.isError ? (
        <EmptyState
          icon={<Users className="h-6 w-6" />}
          title="Could not load entities"
          text="Check that the server is running, then try again."
          action={<Button onClick={() => query.refetch()}>Retry</Button>}
        />
      ) : entities.length === 0 ? (
        <EmptyState
          icon={<Users className="h-6 w-6" />}
          title={filtered ? 'No matches' : 'No entities yet'}
          text={
            filtered
              ? 'Try a different search or category.'
              : 'Create your first entity to start a timeline.'
          }
          action={
            !filtered && (
              <Button onClick={openCreate}>
                <Plus className="h-4 w-4" /> New entity
              </Button>
            )
          }
        />
      ) : (
        <>
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {entities.map((entity, i) => (
              <EntityCard
                key={entity.id}
                entity={entity}
                index={i}
                onEdit={() => {
                  setEditing(entity)
                  setFormOpen(true)
                }}
                onDelete={() => setDeleting(entity)}
              />
            ))}
          </div>
          {query.hasNextPage && (
            <div className="mt-8 flex justify-center">
              <Button
                variant="outline"
                loading={query.isFetchingNextPage}
                onClick={() => query.fetchNextPage()}
              >
                Load more
              </Button>
            </div>
          )}
        </>
      )}

      <EntityFormDialog open={formOpen} onOpenChange={setFormOpen} entity={editing} />
      <ConfirmDialog
        open={!!deleting}
        onOpenChange={(o) => !o && setDeleting(null)}
        title={`Move ${deleting?.name ?? ''} to trash?`}
        description="Its events are hidden too. You can restore it from the Trash for 30 days."
        confirmLabel="Move to trash"
        danger
        loading={remove.isPending}
        onConfirm={async () => {
          if (!deleting) return
          await remove.mutateAsync(deleting.id)
          toast.success(`${deleting.name} moved to trash`)
          setDeleting(null)
        }}
      />
    </>
  )
}
