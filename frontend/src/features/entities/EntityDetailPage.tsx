import { ArrowLeft, CalendarPlus, CalendarX2, Pencil, Search } from 'lucide-react'
import { useMemo, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { toast } from 'sonner'
import { Button } from '@/components/ui/button'
import { ConfirmDialog } from '@/components/ui/dialog'
import { Input, Select } from '@/components/ui/input'
import { Badge, EmptyState, Skeleton } from '@/components/ui/misc'
import { EventFormDialog } from '@/features/events/EventFormDialog'
import { Timeline } from '@/features/events/Timeline'
import { ApiError } from '@/lib/api'
import { useDebounced } from '@/lib/hooks'
import { useDeleteEvent, useEntity, useEvents, useTags } from '@/lib/queries'
import type { EventItem } from '@/lib/types'
import { EntityFormDialog } from './EntityFormDialog'

export function EntityDetailPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const entity = useEntity(id)
  const { data: tags = [] } = useTags()

  const [search, setSearch] = useState('')
  const [tag, setTag] = useState('')
  const [from, setFrom] = useState('')
  const [to, setTo] = useState('')
  const [ordering, setOrdering] = useState('-date')
  const debounced = useDebounced(search)

  const events = useEvents({
    entity: id,
    search: debounced || undefined,
    tag: tag || undefined,
    date_from: from || undefined,
    date_to: to || undefined,
    ordering,
  })
  const items = useMemo(() => events.data?.pages.flatMap((p) => p.results) ?? [], [events.data])
  const filtered = !!(debounced || tag || from || to)

  const [eventForm, setEventForm] = useState<{ open: boolean; event?: EventItem }>({ open: false })
  const [entityForm, setEntityForm] = useState(false)
  const [deleting, setDeleting] = useState<EventItem | null>(null)
  const remove = useDeleteEvent()

  if (entity.isError) {
    const notFound = entity.error instanceof ApiError && entity.error.status === 404
    return (
      <EmptyState
        icon={<CalendarX2 className="h-6 w-6" />}
        title={notFound ? 'Collection not found' : "Couldn't load this collection"}
        text={notFound ? 'It may have been deleted.' : undefined}
        action={<Button onClick={() => navigate('/collections')}>Back to collections</Button>}
      />
    )
  }
  if (!entity.data) {
    return (
      <div className="space-y-4">
        <Skeleton className="h-40 w-full" />
        <Skeleton className="h-64 w-full" />
      </div>
    )
  }
  const e = entity.data

  return (
    <>
      <Link
        to="/collections"
        className="mb-4 inline-flex items-center gap-1.5 text-sm text-muted hover:text-foreground"
      >
        <ArrowLeft className="h-4 w-4" /> All collections
      </Link>

      <header className="mb-8 overflow-hidden rounded-card border border-border bg-surface shadow-soft">
        <div className="flex flex-col gap-5 p-5 sm:flex-row sm:items-center sm:p-6">
          {e.cover ? (
            <img
              src={e.cover}
              alt=""
              className="h-28 w-28 shrink-0 rounded-2xl object-cover shadow-soft"
            />
          ) : (
            <div className="flex h-28 w-28 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br from-indigo-500 to-violet-600 text-5xl font-semibold text-white">
              {e.name.charAt(0).toUpperCase()}
            </div>
          )}
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-2">
              <h1 className="truncate text-3xl font-semibold tracking-tight">{e.name}</h1>
              {e.category && <Badge>{e.category}</Badge>}
            </div>
            {e.comments && (
              <p className="mt-2 whitespace-pre-line text-sm text-muted">{e.comments}</p>
            )}
            <p className="mt-3 text-sm text-muted">
              <strong className="text-foreground">{e.event_count}</strong>{' '}
              {e.event_count === 1 ? 'moment' : 'moments'}
            </p>
          </div>
          <div className="flex gap-2 sm:flex-col">
            <Button onClick={() => setEventForm({ open: true })}>
              <CalendarPlus className="h-4 w-4" /> Add a moment
            </Button>
            <Button variant="outline" onClick={() => setEntityForm(true)}>
              <Pencil className="h-4 w-4" /> Edit
            </Button>
          </div>
        </div>
      </header>

      <div className="mb-6 flex flex-wrap gap-3">
        <div className="relative min-w-48 flex-1">
          <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-muted" />
          <Input
            aria-label="Search moments"
            placeholder="Search moments"
            className="pl-10"
            value={search}
            onChange={(ev) => setSearch(ev.target.value)}
          />
        </div>
        <Select
          aria-label="Filter by tag"
          className="w-40"
          value={tag}
          onChange={(ev) => setTag(ev.target.value)}
        >
          <option value="">All tags</option>
          {tags.map((t) => (
            <option key={t.id} value={t.name}>
              #{t.name}
            </option>
          ))}
        </Select>
        <Input
          aria-label="From date"
          type="date"
          className="w-40"
          value={from}
          onChange={(ev) => setFrom(ev.target.value)}
        />
        <Input
          aria-label="To date"
          type="date"
          className="w-40"
          value={to}
          onChange={(ev) => setTo(ev.target.value)}
        />
        <Select
          aria-label="Sort moments"
          className="w-40"
          value={ordering}
          onChange={(ev) => setOrdering(ev.target.value)}
        >
          <option value="-date">Newest first</option>
          <option value="date">Oldest first</option>
        </Select>
      </div>

      {events.isPending ? (
        <div className="space-y-4">
          {Array.from({ length: 3 }).map((_, i) => (
            <Skeleton key={i} className="h-32" />
          ))}
        </div>
      ) : events.isError ? (
        <EmptyState
          icon={<CalendarX2 className="h-6 w-6" />}
          title="Couldn't load moments"
          action={<Button onClick={() => events.refetch()}>Retry</Button>}
        />
      ) : items.length === 0 ? (
        <EmptyState
          icon={<CalendarPlus className="h-6 w-6" />}
          title={filtered ? 'No matching moments' : 'No moments yet'}
          text={filtered ? 'Try clearing the filters.' : `Add the first moment for ${e.name}.`}
          action={
            !filtered && (
              <Button onClick={() => setEventForm({ open: true })}>
                <CalendarPlus className="h-4 w-4" /> Add a moment
              </Button>
            )
          }
        />
      ) : (
        <>
          <Timeline
            events={items}
            onEdit={(ev) => setEventForm({ open: true, event: ev })}
            onDelete={setDeleting}
          />
          {events.hasNextPage && (
            <div className="mt-8 flex justify-center">
              <Button
                variant="outline"
                loading={events.isFetchingNextPage}
                onClick={() => events.fetchNextPage()}
              >
                Load older moments
              </Button>
            </div>
          )}
        </>
      )}

      <EventFormDialog
        open={eventForm.open}
        onOpenChange={(o) => setEventForm((s) => ({ ...s, open: o }))}
        entityId={e.id}
        event={eventForm.event}
      />
      <EntityFormDialog open={entityForm} onOpenChange={setEntityForm} entity={e} />
      <ConfirmDialog
        open={!!deleting}
        onOpenChange={(o) => !o && setDeleting(null)}
        title={`Delete "${deleting?.name ?? ''}"?`}
        description="You can restore it from Recently deleted for 30 days."
        confirmLabel="Delete"
        danger
        loading={remove.isPending}
        onConfirm={async () => {
          if (!deleting) return
          await remove.mutateAsync(deleting.id)
          toast.success('Moment deleted')
          setDeleting(null)
        }}
      />
    </>
  )
}
