import type { EventItem } from '@/lib/types'

export function groupByMonth(events: EventItem[]) {
  const groups: { month: string; events: EventItem[] }[] = []
  for (const e of events) {
    const key = e.date.slice(0, 7)
    const last = groups[groups.length - 1]
    if (last && last.month === key) last.events.push(e)
    else groups.push({ month: key, events: [e] })
  }
  return groups
}
