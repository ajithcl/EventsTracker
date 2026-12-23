import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter, Navigate, Route, Routes, useLocation } from 'react-router-dom'
import { Toaster } from 'sonner'
import { useIsDark } from '@/lib/hooks'
import { Skeleton } from '@/components/ui/misc'
import { AuthProvider, useAuth } from '@/features/auth/AuthContext'
import { LoginPage } from '@/features/auth/LoginPage'
import { RegisterPage } from '@/features/auth/RegisterPage'
import { DashboardPage } from '@/features/dashboard/DashboardPage'
import { EntitiesPage } from '@/features/entities/EntitiesPage'
import { EntityDetailPage } from '@/features/entities/EntityDetailPage'
import { SettingsPage } from '@/features/settings/SettingsPage'
import { TrashPage } from '@/features/trash/TrashPage'
import { AppShell } from './AppShell'

const queryClient = new QueryClient({
  defaultOptions: { queries: { staleTime: 15_000, refetchOnWindowFocus: false, retry: 1 } },
})

function RequireAuth() {
  const { user, loading } = useAuth()
  const location = useLocation()
  if (loading) {
    return (
      <div className="mx-auto max-w-6xl space-y-4 p-8">
        <Skeleton className="h-10 w-64" />
        <Skeleton className="h-64 w-full" />
      </div>
    )
  }
  if (!user) return <Navigate to="/login" state={{ from: location.pathname }} replace />
  return <AppShell />
}

export function App() {
  const dark = useIsDark()
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route element={<RequireAuth />}>
              <Route index element={<DashboardPage />} />
              <Route path="collections" element={<EntitiesPage />} />
              <Route path="collections/:id" element={<EntityDetailPage />} />
              <Route path="deleted" element={<TrashPage />} />
              <Route path="settings" element={<SettingsPage />} />
            </Route>
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
        <Toaster position="bottom-right" richColors closeButton theme={dark ? 'dark' : 'light'} />
      </AuthProvider>
    </QueryClientProvider>
  )
}
