import { Moon, Sun } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { useIsDark } from '@/lib/hooks'
import { applyTheme } from '@/lib/theme'
import { useAuth } from '@/features/auth/AuthContext'

/** Quick light/dark switch. Saves to the profile when logged in. */
export function ThemeToggle() {
  const { user, updateUser } = useAuth()
  const dark = useIsDark()
  const toggle = () => {
    const next = dark ? 'light' : 'dark'
    applyTheme(next)
    if (user) void updateUser({ theme: next })
  }
  return (
    <Button
      variant="ghost"
      size="icon"
      onClick={toggle}
      aria-label={dark ? 'Switch to light mode' : 'Switch to dark mode'}
    >
      {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
    </Button>
  )
}
