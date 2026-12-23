import { RotateCcw, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'
import { Button } from '@/components/ui/button'
import { ConfirmDialog } from '@/components/ui/dialog'
import { Card, EmptyState, PageHeader, Skeleton } from '@/components/ui/misc'
import {
  useDeleteEntity,
  useDeleteEvent,
  useEntities,
  useEvents,
  useRestoreEntity,
  useRestoreEvent,
} from '@/lib/queries'
import { cn, formatDate } from '@/lib/utils'

type Kind = 'entities' | 'events'
const kindLabel: Record<Kind, string> = { entities: 'Collections', events: 'Moments' }
interface Pending {
  kind: Kind
  id: string
  name: string
}

export function TrashPage() {
  const [tab, setTab] = useState<Kind>('entities')
  const entities = useEntities({ trash: '1' })
  const events = useEvents({ trash: '1' })
  const restoreEntity = useRestoreEntity()
  const restoreEvent = useRestoreEvent()
  const deleteEntity = useDeleteEntity()
  const deleteEvent = useDeleteEvent()
  const [pending, setPending] = useState<Pending | null>(null)

  const entityRows = entities.data?.pages.flatMap((p) => p.results) ?? []
  const eventRows = events.data?.pages.flatMap((p) => p.results) ?? []

  const rows =
    tab === 'entities'
      ? entityRows.map((e) => ({
          id: e.id,
          name: e.name,
          sub: e.category || 'Collection',
          deleted: e.deleted_at,
        }))
      : eventRows.map((e) => ({
          id: e.id,
          name: e.name,
          sub: `${e.entity_name} · ${formatDate(e.date)}`,
          deleted: e.deleted_at,
        }))
  const loading = tab === 'entities' ? entities.isPending : events.isPending

  const restore = async (id: string, name: string) => {
    await (tab === 'entities' ? restoreEntity : restoreEvent).mutateAsync(id)
    toast.success(`${name} restored`)
  }

  return (
    <>
      <PageHeader title="Recently deleted" subtitle="Items are removed for good after 30 days." />
      <div className="mb-5 inline-flex rounded-xl bg-surface-2 p-1" role="tablist">
        {(['entities', 'events'] as Kind[]).map((k) => (
          <button
            key={k}
            role="tab"
            aria-selected={tab === k}
            onClick={() => setTab(k)}
            className={cn(
              'cursor-pointer rounded-lg px-4 py-1.5 text-sm font-medium transition-colors',
              tab === k ? 'bg-surface text-foreground shadow-soft' : 'text-muted',
            )}
          >
            {kindLabel[k]} ({k === 'entities' ? entityRows.length : eventRows.length})
          </button>
        ))}
      </div>

      {loading ? (
        <Skeleton className="h-40" />
      ) : rows.length === 0 ? (
        <EmptyState
          icon={<Trash2 className="h-6 w-6" />}
          title="Nothing here"
          text={`No ${kindLabel[tab].toLowerCase()} have been deleted recently.`}
        />
      ) : (
        <Card className="divide-y divide-border">
          {rows.map((row) => (
            <div key={row.id} className="flex items-center gap-3 p-4">
              <div className="min-w-0 flex-1">
                <p className="truncate font-medium">{row.name}</p>
                <p className="truncate text-sm text-muted">{row.sub}</p>
              </div>
              <Button variant="outline" size="sm" onClick={() => restore(row.id, row.name)}>
                <RotateCcw className="h-3.5 w-3.5" /> Restore
              </Button>
              <Button
                variant="ghost"
                size="sm"
                className="text-danger"
                onClick={() => setPending({ kind: tab, id: row.id, name: row.name })}
              >
                Delete forever
              </Button>
            </div>
          ))}
        </Card>
      )}

      <ConfirmDialog
        open={!!pending}
        onOpenChange={(o) => !o && setPending(null)}
        title={`Delete "${pending?.name ?? ''}" forever?`}
        description="This cannot be undone."
        confirmLabel="Delete forever"
        danger
        loading={deleteEntity.isPending || deleteEvent.isPending}
        onConfirm={async () => {
          if (!pending) return
          await (pending.kind === 'entities' ? deleteEntity : deleteEvent).mutateAsync(pending.id)
          toast.success('Deleted permanently')
          setPending(null)
        }}
      />
    </>
  )
}
