import { CalendarDays, MoreHorizontal, Pencil, Trash2 } from 'lucide-react'
import { motion } from 'motion/react'
import { Link } from 'react-router-dom'
import { Button } from '@/components/ui/button'
import { DropdownMenu, MenuItem } from '@/components/ui/dropdown'
import { Badge } from '@/components/ui/misc'
import type { Entity } from '@/lib/types'
import { formatDate } from '@/lib/utils'

const gradients = [
  'from-indigo-500 to-violet-600',
  'from-sky-500 to-indigo-600',
  'from-emerald-500 to-teal-600',
  'from-rose-500 to-orange-500',
  'from-fuchsia-500 to-purple-600',
  'from-amber-500 to-rose-500',
]

function gradientFor(name: string) {
  let h = 0
  for (const c of name) h = (h * 31 + c.charCodeAt(0)) >>> 0
  return gradients[h % gradients.length]
}

export function EntityCard({
  entity,
  index,
  onEdit,
  onDelete,
}: {
  entity: Entity
  index: number
  onEdit: () => void
  onDelete: () => void
}) {
  return (
    <motion.article
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: Math.min(index, 8) * 0.04, duration: 0.25 }}
      whileHover={{ y: -4 }}
      className="group relative overflow-hidden rounded-card border border-border bg-surface shadow-soft transition-shadow hover:shadow-lift"
    >
      <Link to={`/entities/${entity.id}`} className="block" aria-label={`Open ${entity.name}`}>
        <div className="relative aspect-[16/10] overflow-hidden">
          {entity.cover ? (
            <img
              src={entity.cover}
              alt=""
              loading="lazy"
              className="h-full w-full object-cover transition-transform duration-500 group-hover:scale-105"
            />
          ) : (
            <div
              className={`flex h-full w-full items-center justify-center bg-gradient-to-br ${gradientFor(entity.name)}`}
            >
              <span className="text-5xl font-semibold text-white/90">
                {entity.name.charAt(0).toUpperCase()}
              </span>
            </div>
          )}
          <div className="absolute inset-0 bg-gradient-to-t from-black/40 to-transparent" />
        </div>
        <div className="space-y-2 p-4">
          <div className="flex items-start justify-between gap-2">
            <h3 className="truncate text-lg font-semibold">{entity.name}</h3>
            {entity.category && <Badge>{entity.category}</Badge>}
          </div>
          {entity.comments && <p className="line-clamp-2 text-sm text-muted">{entity.comments}</p>}
          <p className="flex items-center gap-1.5 text-xs text-muted">
            <CalendarDays className="h-3.5 w-3.5" />
            {entity.event_count} {entity.event_count === 1 ? 'event' : 'events'}
            {entity.last_event_date && <> · last {formatDate(entity.last_event_date)}</>}
          </p>
        </div>
      </Link>
      <div className="absolute right-3 top-3">
        <DropdownMenu
          trigger={
            <Button
              variant="secondary"
              size="icon"
              aria-label={`Actions for ${entity.name}`}
              className="bg-surface/90 backdrop-blur"
            >
              <MoreHorizontal className="h-4 w-4" />
            </Button>
          }
        >
          <MenuItem onSelect={onEdit} icon={<Pencil className="h-4 w-4" />}>
            Edit
          </MenuItem>
          <MenuItem onSelect={onDelete} danger icon={<Trash2 className="h-4 w-4" />}>
            Move to trash
          </MenuItem>
        </DropdownMenu>
      </div>
    </motion.article>
  )
}
