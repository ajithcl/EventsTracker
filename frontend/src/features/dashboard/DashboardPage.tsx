import { CalendarDays, Images, Tag, Users } from 'lucide-react'
import { motion } from 'motion/react'
import { Link } from 'react-router-dom'
import { Button } from '@/components/ui/button'
import { Card, EmptyState, PageHeader, Skeleton } from '@/components/ui/misc'
import { useAuth } from '@/features/auth/AuthContext'
import { useDashboard } from '@/lib/queries'
import { formatDate, monthLabel } from '@/lib/utils'

function greeting() {
  const h = new Date().getHours()
  return h < 12 ? 'Good morning' : h < 18 ? 'Good afternoon' : 'Good evening'
}

export function DashboardPage() {
  const { user } = useAuth()
  const { data, isPending, isError, refetch } = useDashboard()

  if (isPending) {
    return (
      <>
        <Skeleton className="mb-6 h-10 w-72" />
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <Skeleton key={i} className="h-28" />
          ))}
        </div>
        <Skeleton className="mt-6 h-64" />
      </>
    )
  }
  if (isError) {
    return (
      <EmptyState
        icon={<CalendarDays className="h-6 w-6" />}
        title="Could not load the dashboard"
        action={<Button onClick={() => refetch()}>Retry</Button>}
      />
    )
  }

  const tiles = [
    {
      label: 'Entities',
      value: data.counts.entities,
      icon: Users,
      color: 'from-indigo-500 to-violet-600',
    },
    {
      label: 'Events',
      value: data.counts.events,
      icon: CalendarDays,
      color: 'from-sky-500 to-indigo-500',
    },
    {
      label: 'Photos',
      value: data.counts.images,
      icon: Images,
      color: 'from-emerald-500 to-teal-500',
    },
    { label: 'Tags', value: data.counts.tags, icon: Tag, color: 'from-rose-500 to-orange-500' },
  ]
  const max = Math.max(1, ...data.per_month.map((m) => m.count))
  const empty = data.counts.entities === 0

  return (
    <>
      <PageHeader
        title={`${greeting()}, ${user?.display_name}`}
        subtitle="Here is what has been happening."
      />

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {tiles.map(({ label, value, icon: Icon, color }, i) => (
          <motion.div
            key={label}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
          >
            <Card className="p-5">
              <span
                className={`mb-3 flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br ${color} text-white`}
              >
                <Icon className="h-5 w-5" />
              </span>
              <p className="text-3xl font-semibold tabular-nums">{value}</p>
              <p className="text-sm text-muted">{label}</p>
            </Card>
          </motion.div>
        ))}
      </div>

      {empty ? (
        <div className="mt-8">
          <EmptyState
            icon={<Users className="h-6 w-6" />}
            title="Start your first timeline"
            text="Create an entity, such as a person, a pet or a project, then add events to it."
            action={
              <Button asChild>
                <Link to="/entities">Create an entity</Link>
              </Button>
            }
          />
        </div>
      ) : (
        <div className="mt-6 grid gap-6 lg:grid-cols-3">
          <Card className="p-5 lg:col-span-2">
            <h2 className="mb-1 font-semibold">Events per month</h2>
            <p className="mb-4 text-xs text-muted">Last 12 months</p>
            <div
              className="flex h-44 items-end gap-1.5 sm:gap-2"
              role="img"
              aria-label="Bar chart of events per month"
            >
              {data.per_month.map((m, i) => (
                <div
                  key={m.month}
                  className="group relative flex h-full flex-1 flex-col justify-end"
                >
                  <motion.div
                    initial={{ height: 0 }}
                    animate={{ height: `${(m.count / max) * 100}%` }}
                    transition={{ delay: i * 0.03, duration: 0.4 }}
                    className="min-h-[3px] rounded-t-md bg-gradient-to-t from-indigo-500 to-violet-500 opacity-80 transition-opacity group-hover:opacity-100"
                  />
                  <span className="pointer-events-none absolute -top-8 left-1/2 hidden -translate-x-1/2 whitespace-nowrap rounded-md bg-foreground px-2 py-1 text-xs text-background group-hover:block">
                    {monthLabel(m.month + '-01')}: {m.count}
                  </span>
                </div>
              ))}
            </div>
            <div className="mt-2 flex gap-1.5 sm:gap-2" aria-hidden>
              {data.per_month.map((m) => (
                <span key={m.month} className="flex-1 text-center text-[10px] text-muted">
                  {new Date(
                    Number(m.month.slice(0, 4)),
                    Number(m.month.slice(5)) - 1,
                    1,
                  ).toLocaleDateString(undefined, { month: 'narrow' })}
                </span>
              ))}
            </div>
          </Card>

          <Card className="p-5">
            <h2 className="mb-4 font-semibold">Most active</h2>
            <ul className="space-y-3">
              {data.top_entities.map((t) => (
                <li key={t.id}>
                  <Link
                    to={`/entities/${t.id}`}
                    className="flex items-center justify-between rounded-xl px-2 py-1.5 hover:bg-surface-2"
                  >
                    <span className="truncate font-medium">{t.name}</span>
                    <span className="text-sm tabular-nums text-muted">{t.event_count}</span>
                  </Link>
                </li>
              ))}
            </ul>
          </Card>

          <Card className="p-5 lg:col-span-3">
            <h2 className="mb-4 font-semibold">Recently added</h2>
            {data.recent_events.length === 0 ? (
              <p className="text-sm text-muted">No events yet.</p>
            ) : (
              <ul className="divide-y divide-border">
                {data.recent_events.map((e) => (
                  <li key={e.id}>
                    <Link
                      to={`/entities/${e.entity_id}`}
                      className="flex items-center gap-4 py-3 hover:opacity-80"
                    >
                      {e.images[0] ? (
                        <img
                          src={e.images[0].thumbnail_url}
                          alt=""
                          className="h-12 w-12 rounded-xl object-cover"
                        />
                      ) : (
                        <span className="flex h-12 w-12 items-center justify-center rounded-xl bg-brand-soft text-brand">
                          <CalendarDays className="h-5 w-5" />
                        </span>
                      )}
                      <span className="min-w-0 flex-1">
                        <span className="block truncate font-medium">{e.name}</span>
                        <span className="block truncate text-sm text-muted">{e.entity_name}</span>
                      </span>
                      <span className="text-sm text-muted">{formatDate(e.date)}</span>
                    </Link>
                  </li>
                ))}
              </ul>
            )}
          </Card>
        </div>
      )}
    </>
  )
}
