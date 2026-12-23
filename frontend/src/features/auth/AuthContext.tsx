import { useQuery, useQueryClient } from '@tanstack/react-query'
import { createContext, useCallback, useContext, useEffect, useMemo, type ReactNode } from 'react'
import { api, ApiError, ensureCsrf } from '@/lib/api'
import type { User } from '@/lib/types'
import { applyTheme } from '@/lib/theme'

interface AuthValue {
  user: User | null
  loading: boolean
  login: (username: string, password: string) => Promise<void>
  register: (username: string, password: string, email?: string) => Promise<void>
  logout: () => Promise<void>
  updateUser: (patch: Partial<Pick<User, 'display_name' | 'theme' | 'email'>>) => Promise<void>
}

const AuthContext = createContext<AuthValue | null>(null)

async function fetchMe(): Promise<User | null> {
  await ensureCsrf()
  try {
    return await api<User>('/auth/me')
  } catch (e) {
    if (e instanceof ApiError && (e.status === 401 || e.status === 403)) return null
    throw e
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const qc = useQueryClient()
  const { data: user = null, isLoading } = useQuery({
    queryKey: ['me'],
    queryFn: fetchMe,
    staleTime: Infinity,
    retry: false,
  })

  useEffect(() => {
    if (user) applyTheme(user.theme)
  }, [user])

  const setUser = useCallback((u: User | null) => qc.setQueryData(['me'], u), [qc])

  const value = useMemo<AuthValue>(
    () => ({
      user,
      loading: isLoading,
      login: async (username, password) => {
        setUser(await api<User>('/auth/login', { method: 'POST', json: { username, password } }))
        qc.removeQueries({ predicate: (q) => q.queryKey[0] !== 'me' })
      },
      register: async (username, password, email) => {
        setUser(
          await api<User>('/auth/register', {
            method: 'POST',
            json: { username, password, email },
          }),
        )
        qc.removeQueries({ predicate: (q) => q.queryKey[0] !== 'me' })
      },
      logout: async () => {
        await api('/auth/logout', { method: 'POST' })
        setUser(null)
        qc.removeQueries({ predicate: (q) => q.queryKey[0] !== 'me' })
      },
      updateUser: async (patch) => {
        setUser(await api<User>('/auth/me', { method: 'PATCH', json: patch }))
      },
    }),
    [user, isLoading, qc, setUser],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider')
  return ctx
}
