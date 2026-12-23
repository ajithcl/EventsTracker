import { MoreHorizontal, Pencil, Trash2 } from 'lucide-react'
import { motion } from 'motion/react'
import { useMemo, useState } from 'react'
import { Button } from '@/components/ui/button'
import { DropdownMenu, MenuItem } from '@/components/ui/dropdown'
import { Badge } from '@/components/ui/misc'
import type { EventImage, EventItem } from '@/lib/types'
import { formatDate, monthLabel } from '@/lib/utils'
import { Lightbox } from './Lightbox'
import { groupByMonth } from './groupByMonth'

export function Timeline({
  events,
  onEdit,
  onDelete,
}: {
  events: EventItem[]
  onEdit: (e: EventItem) => void
  onDelete: (e: EventItem) => void
}) {
  const groups = useMemo(() => groupByMonth(events), [events])
  const [viewer, setViewer] = useState<{ images: EventImage[]; index: number } | null>(null)

  return (
    <>
      <div className="space-y-10">
        {groups.map((group) => (
          <section key={group.month} aria-label={monthLabel(group.month + '-01')}>
            <h2 className="sticky top-14 z-10 -mx-1 mb-4 bg-background/80 px-1 py-1 text-sm font-semibold uppercase tracking-wider text-muted backdrop-blur lg:top-0">
              {monthLabel(group.month + '-01')}
            </h2>
            <ol className="relative ml-3 space-y-5 border-l-2 border-border pl-6">
              {group.events.map((event, i) => (
                <motion.li
                  key={event.id}
                  initial={{ opacity: 0, x: -8 }}
                  whileInView={{ opacity: 1, x: 0 }}
                  viewport={{ once: true, margin: '-40px' }}
                  transition={{ delay: Math.min(i, 4) * 0.04 }}
                  className="relative"
                >
                  <span className="absolute -left-[2.15rem] top-5 h-3.5 w-3.5 rounded-full border-[3px] border-background bg-gradient-to-br from-indigo-500 to-violet-600 shadow" />
                  <article className="rounded-card border border-border bg-surface p-4 shadow-soft sm:p-5">
                    <div className="flex items-start justify-between gap-3">
                      <div className="min-w-0">
                        <p className="text-xs font-medium uppercase tracking-wide text-brand">
                          {formatDate(event.date, { weekday: 'short' })}
                        </p>
                        <h3 className="mt-0.5 text-lg font-semibold">{event.name}</h3>
                      </div>
                      <DropdownMenu
                        trigger={
                          <Button
                            variant="ghost"
                            size="icon"
                            aria-label={`Actions for ${event.name}`}
                          >
                            <MoreHorizontal className="h-4 w-4" />
                          </Button>
                        }
                      >
                        <MenuItem
                          onSelect={() => onEdit(event)}
                          icon={<Pencil className="h-4 w-4" />}
                        >
                          Edit
                        </MenuItem>
                        <MenuItem
                          onSelect={() => onDelete(event)}
                          danger
                          icon={<Trash2 className="h-4 w-4" />}
                        >
                          Move to trash
                        </MenuItem>
                      </DropdownMenu>
                    </div>
                    {event.comments && (
                      <p className="mt-2 whitespace-pre-line text-sm text-muted">
                        {event.comments}
                      </p>
                    )}
                    {event.tag_list.length > 0 && (
                      <ul className="mt-3 flex flex-wrap gap-1.5">
                        {event.tag_list.map((t) => (
                          <li key={t.id}>
                            <Badge>#{t.name}</Badge>
                          </li>
                        ))}
                      </ul>
                    )}
                    {event.images.length > 0 && (
                      <ul className="mt-4 grid grid-cols-3 gap-2 sm:grid-cols-4 md:grid-cols-5">
                        {event.images.map((img, idx) => (
                          <li key={img.id}>
                            <button
                              onClick={() => setViewer({ images: event.images, index: idx })}
                              aria-label={`View photo ${idx + 1} of ${event.name}`}
                              className="block aspect-square w-full cursor-zoom-in overflow-hidden rounded-xl"
                            >
                              <img
                                src={img.thumbnail_url}
                                alt=""
                                loading="lazy"
                                className="h-full w-full object-cover transition-transform duration-300 hover:scale-110"
                              />
                            </button>
                          </li>
                        ))}
                      </ul>
                    )}
                  </article>
                </motion.li>
              ))}
            </ol>
          </section>
        ))}
      </div>
      <Lightbox
        images={viewer?.images ?? []}
        index={viewer?.index ?? null}
        onIndexChange={(i) => setViewer((v) => (v ? { ...v, index: i } : v))}
        onClose={() => setViewer(null)}
      />
    </>
  )
}
