import { CalendarHeart, Images, Search } from 'lucide-react'
import type { ReactNode } from 'react'
import { ThemeToggle } from '@/components/ThemeToggle'

export function AuthLayout({
  title,
  subtitle,
  children,
}: {
  title: string
  subtitle: string
  children: ReactNode
}) {
  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      <div className="relative hidden overflow-hidden bg-gradient-to-br from-indigo-600 via-violet-600 to-fuchsia-600 p-12 text-white lg:flex lg:flex-col lg:justify-between">
        <div className="flex items-center gap-3 text-lg font-semibold">
          <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-white/20 backdrop-blur">
            <CalendarHeart className="h-5 w-5" />
          </span>
          Events Tracker
        </div>
        <div>
          <h2 className="max-w-md text-4xl font-semibold leading-tight tracking-tight">
            Keep every moment that matters, beautifully organised.
          </h2>
          <ul className="mt-8 space-y-4 text-white/90">
            <li className="flex items-center gap-3">
              <CalendarHeart className="h-5 w-5" /> A timeline for every person, pet or thing
            </li>
            <li className="flex items-center gap-3">
              <Images className="h-5 w-5" /> Photos attached to each moment
            </li>
            <li className="flex items-center gap-3">
              <Search className="h-5 w-5" /> Find anything with search, tags and dates
            </li>
          </ul>
        </div>
        <p className="text-sm text-white/70">Your data stays on your own machine.</p>
        <div className="pointer-events-none absolute -right-24 -top-24 h-96 w-96 rounded-full bg-white/10 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-32 left-10 h-96 w-96 rounded-full bg-fuchsia-400/20 blur-3xl" />
      </div>
      <div className="relative flex items-center justify-center p-6">
        <div className="absolute right-4 top-4">
          <ThemeToggle />
        </div>
        <div className="w-full max-w-sm">
          <div className="mb-8 flex items-center gap-3 lg:hidden">
            <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 text-white">
              <CalendarHeart className="h-5 w-5" />
            </span>
            <span className="text-lg font-semibold">Events Tracker</span>
          </div>
          <h1 className="text-3xl font-semibold tracking-tight">{title}</h1>
          <p className="mb-8 mt-2 text-sm text-muted">{subtitle}</p>
          {children}
        </div>
      </div>
    </div>
  )
}
