import { zodResolver } from '@hookform/resolvers/zod'
import { Monitor, Moon, Sun } from 'lucide-react'
import { useForm } from 'react-hook-form'
import { toast } from 'sonner'
import { z } from 'zod'
import { Button } from '@/components/ui/button'
import { Field, Input } from '@/components/ui/input'
import { Card, PageHeader } from '@/components/ui/misc'
import { useAuth } from '@/features/auth/AuthContext'
import { api, ApiError } from '@/lib/api'
import { applyTheme, type Theme } from '@/lib/theme'
import { cn } from '@/lib/utils'

const profileSchema = z.object({
  display_name: z.string().max(60),
  email: z.union([z.literal(''), z.email('Enter a valid email')]),
})
const passwordSchema = z
  .object({
    current_password: z.string().min(1, 'Enter your current password'),
    new_password: z.string().min(8, 'At least 8 characters'),
    confirm: z.string(),
  })
  .refine((v) => v.new_password === v.confirm, {
    path: ['confirm'],
    message: 'Passwords do not match',
  })

const themes: { value: Theme; label: string; icon: typeof Sun }[] = [
  { value: 'light', label: 'Light', icon: Sun },
  { value: 'dark', label: 'Dark', icon: Moon },
  { value: 'system', label: 'System', icon: Monitor },
]

export function SettingsPage() {
  const { user, updateUser } = useAuth()

  const profile = useForm<z.infer<typeof profileSchema>>({
    resolver: zodResolver(profileSchema),
    defaultValues: { display_name: user?.display_name ?? '', email: user?.email ?? '' },
  })
  const password = useForm<z.infer<typeof passwordSchema>>({
    resolver: zodResolver(passwordSchema),
  })

  const saveProfile = profile.handleSubmit(async (v) => {
    try {
      await updateUser(v)
      toast.success('Profile saved')
    } catch (e) {
      toast.error(e instanceof ApiError ? e.message : 'Could not save your profile.')
    }
  })

  const changePassword = password.handleSubmit(async (v) => {
    try {
      await api('/auth/password', {
        method: 'POST',
        json: { current_password: v.current_password, new_password: v.new_password },
      })
      password.reset()
      toast.success('Password changed')
    } catch (e) {
      if (e instanceof ApiError) {
        const f = e.fieldErrors
        if (f.current_password)
          password.setError('current_password', { message: f.current_password })
        else if (f.new_password) password.setError('new_password', { message: f.new_password })
        else toast.error(e.message)
      } else toast.error('Could not change the password.')
    }
  })

  return (
    <>
      <PageHeader title="Settings" subtitle={`Signed in as @${user?.username}`} />
      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="p-6 lg:col-span-2">
          <h2 className="mb-1 font-semibold">Appearance</h2>
          <p className="mb-4 text-sm text-muted">Choose how Events Tracker looks.</p>
          <div className="grid max-w-md grid-cols-3 gap-3" role="radiogroup" aria-label="Theme">
            {themes.map(({ value, label, icon: Icon }) => (
              <button
                key={value}
                role="radio"
                aria-checked={user?.theme === value}
                onClick={() => {
                  applyTheme(value)
                  void updateUser({ theme: value })
                }}
                className={cn(
                  'flex cursor-pointer flex-col items-center gap-2 rounded-xl border p-4 text-sm font-medium transition-colors',
                  user?.theme === value
                    ? 'border-brand bg-brand-soft text-brand'
                    : 'border-border hover:bg-surface-2',
                )}
              >
                <Icon className="h-5 w-5" />
                {label}
              </button>
            ))}
          </div>
        </Card>

        <Card className="p-6">
          <h2 className="mb-4 font-semibold">Profile</h2>
          <form onSubmit={saveProfile} className="space-y-4" noValidate>
            <Field
              label="Display name"
              htmlFor="display_name"
              error={profile.formState.errors.display_name?.message}
            >
              <Input id="display_name" maxLength={60} {...profile.register('display_name')} />
            </Field>
            <Field label="Email" htmlFor="email" error={profile.formState.errors.email?.message}>
              <Input id="email" type="email" {...profile.register('email')} />
            </Field>
            <Button type="submit" loading={profile.formState.isSubmitting}>
              Save profile
            </Button>
          </form>
        </Card>

        <Card className="p-6">
          <h2 className="mb-4 font-semibold">Change password</h2>
          <form onSubmit={changePassword} className="space-y-4" noValidate>
            <Field
              label="Current password"
              htmlFor="current_password"
              error={password.formState.errors.current_password?.message}
            >
              <Input
                id="current_password"
                type="password"
                autoComplete="current-password"
                {...password.register('current_password')}
              />
            </Field>
            <Field
              label="New password"
              htmlFor="new_password"
              error={password.formState.errors.new_password?.message}
            >
              <Input
                id="new_password"
                type="password"
                autoComplete="new-password"
                {...password.register('new_password')}
              />
            </Field>
            <Field
              label="Confirm new password"
              htmlFor="confirm"
              error={password.formState.errors.confirm?.message}
            >
              <Input
                id="confirm"
                type="password"
                autoComplete="new-password"
                {...password.register('confirm')}
              />
            </Field>
            <Button type="submit" variant="outline" loading={password.formState.isSubmitting}>
              Change password
            </Button>
          </form>
        </Card>
      </div>
    </>
  )
}
