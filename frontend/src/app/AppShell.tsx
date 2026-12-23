import { CalendarHeart, LayoutDashboard, LogOut, Settings, Trash2, Users } from 'lucide-react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { ThemeToggle } from '@/components/ThemeToggle'
import { DropdownMenu, MenuItem } from '@/components/ui/dropdown'
import { useAuth } from '@/features/auth/AuthContext'
import { cn } from '@/lib/utils'

const nav: { to: string; label: string; short?: string; icon: typeof Users; end?: boolean }[] = [
  { to: '/', label: 'Home', icon: LayoutDashboard, end: true },
  { to: '/collections', label: 'Collections', icon: Users },
  { to: '/deleted', label: 'Recently deleted', short: 'Deleted', icon: Trash2 },
  { to: '/settings', label: 'Settings', icon: Settings },
]

function linkClass({ isActive }: { isActive: boolean }) {
  return cn(
    'flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors',
    isActive ? 'bg-brand-soft text-brand' : 'text-muted hover:bg-surface-2 hover:text-foreground',
  )
}

export function AppShell() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const initial = (user?.display_name || user?.username || '?').charAt(0).toUpperCase()

  const signOut = async () => {
    await logout()
    navigate('/login', { replace: true })
  }

  return (
    <div className="min-h-screen lg:grid lg:grid-cols-[16rem_1fr]">
      <aside className="sticky top-0 hidden h-screen flex-col border-r border-border bg-surface/80 p-4 backdrop-blur lg:flex">
        <div className="mb-8 flex items-center gap-3 px-2 pt-2">
          <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 text-white shadow-lift">
            <CalendarHeart className="h-5 w-5" />
          </span>
          <span className="text-lg font-semibold tracking-tight">Events Tracker</span>
        </div>
        <nav className="flex flex-col gap-1" aria-label="Main">
          {nav.map(({ to, label, icon: Icon, end }) => (
            <NavLink key={to} to={to} end={end} className={linkClass}>
              <Icon className="h-4 w-4" /> {label}
            </NavLink>
          ))}
        </nav>
        <div className="mt-auto flex items-center gap-3 rounded-xl border border-border bg-surface p-3">
          <span className="flex h-9 w-9 items-center justify-center rounded-full bg-brand-soft font-semibold text-brand">
            {initial}
          </span>
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-medium">{user?.display_name}</p>
            <p className="truncate text-xs text-muted">@{user?.username}</p>
          </div>
          <ThemeToggle />
        </div>
      </aside>

      <div className="flex min-w-0 flex-col pb-20 lg:pb-0">
        <header className="sticky top-0 z-30 flex items-center justify-between border-b border-border bg-background/80 px-4 py-3 backdrop-blur lg:hidden">
          <span className="flex items-center gap-2 font-semibold">
            <CalendarHeart className="h-5 w-5 text-brand" /> Events Tracker
          </span>
          <div className="flex items-center gap-1">
            <ThemeToggle />
            <DropdownMenu
              trigger={
                <button
                  aria-label="Account menu"
                  className="flex h-9 w-9 items-center justify-center rounded-full bg-brand-soft font-semibold text-brand"
                >
                  {initial}
                </button>
              }
            >
              <MenuItem onSelect={signOut} icon={<LogOut className="h-4 w-4" />}>
                Sign out
              </MenuItem>
            </DropdownMenu>
          </div>
        </header>

        <div className="hidden items-center justify-end px-8 pt-5 lg:flex">
          <button
            onClick={signOut}
            className="flex cursor-pointer items-center gap-2 rounded-xl px-3 py-2 text-sm text-muted transition-colors hover:bg-surface-2 hover:text-foreground"
          >
            <LogOut className="h-4 w-4" /> Sign out
          </button>
        </div>

        <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 sm:px-6 lg:px-8">
          <Outlet />
        </main>
      </div>

      <nav
        aria-label="Main"
        className="fixed inset-x-0 bottom-0 z-30 grid grid-cols-4 border-t border-border bg-surface/90 pb-[env(safe-area-inset-bottom)] backdrop-blur lg:hidden"
      >
        {nav.map(({ to, label, short, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              cn(
                'flex flex-col items-center gap-1 py-2.5 text-[11px] font-medium',
                isActive ? 'text-brand' : 'text-muted',
              )
            }
          >
            <Icon className="h-5 w-5" /> {short ?? label}
          </NavLink>
        ))}
      </nav>
    </div>
  )
}
