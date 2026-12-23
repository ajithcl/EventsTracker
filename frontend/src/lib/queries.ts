import {
  useInfiniteQuery,
  useMutation,
  useQuery,
  useQueryClient,
  type QueryClient,
} from '@tanstack/react-query'
import { api } from '@/lib/api'
import type { Dashboard, Entity, EventItem, Paginated, Tag } from '@/lib/types'

type Params = Record<string, string | undefined>

/** After any change, refetch everything except the session/config queries. */
function invalidateData(qc: QueryClient) {
  return qc.invalidateQueries({
    predicate: (q) => !['me', 'config'].includes(String(q.queryKey[0])),
  })
}

function pageNumber(next: string | null) {
  return next ? Number(new URL(next, window.location.origin).searchParams.get('page')) : undefined
}

// ---- entities ---------------------------------------------------------------

export function useEntities(params: Params) {
  return useInfiniteQuery({
    queryKey: ['entities', params],
    queryFn: ({ pageParam }) =>
      api<Paginated<Entity>>('/entities/', { params: { ...params, page: pageParam } }),
    initialPageParam: 1,
    getNextPageParam: (last) => pageNumber(last.next),
  })
}

export function useEntity(id: string | undefined) {
  return useQuery({
    queryKey: ['entity', id],
    queryFn: () => api<Entity>(`/entities/${id}/`),
    enabled: !!id,
    retry: false,
  })
}

export function useCategories() {
  return useQuery({
    queryKey: ['categories'],
    queryFn: () => api<string[]>('/entities/categories/'),
  })
}

export interface EntityInput {
  name: string
  category: string
  comments: string
  cover?: File | null
  removeCover?: boolean
}

function entityBody(input: EntityInput) {
  const form = new FormData()
  form.set('name', input.name)
  form.set('category', input.category)
  form.set('comments', input.comments)
  if (input.cover) form.set('cover_file', input.cover)
  if (input.removeCover) form.set('remove_cover', 'true')
  return form
}

export function useSaveEntity(id?: string) {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (input: EntityInput) =>
      id
        ? api<Entity>(`/entities/${id}/`, { method: 'PATCH', form: entityBody(input) })
        : api<Entity>('/entities/', { method: 'POST', form: entityBody(input) }),
    onSuccess: () => invalidateData(qc),
  })
}

export function useDeleteEntity() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => api(`/entities/${id}/`, { method: 'DELETE' }),
    onSuccess: () => invalidateData(qc),
  })
}

export function useRestoreEntity() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => api(`/entities/${id}/restore/`, { method: 'POST' }),
    onSuccess: () => invalidateData(qc),
  })
}

// ---- events -----------------------------------------------------------------

export function useEvents(params: Params) {
  return useInfiniteQuery({
    queryKey: ['events', params],
    queryFn: ({ pageParam }) =>
      api<Paginated<EventItem>>('/events/', { params: { ...params, page: pageParam } }),
    initialPageParam: 1,
    getNextPageParam: (last) => pageNumber(last.next),
  })
}

export interface EventInput {
  entity?: string
  name: string
  date: string
  comments: string
  tags: string[]
}

export function useSaveEvent(id?: string) {
  return useMutation({
    mutationFn: (input: EventInput) =>
      id
        ? api<EventItem>(`/events/${id}/`, { method: 'PATCH', json: input })
        : api<EventItem>('/events/', { method: 'POST', json: input }),
    // Data is refreshed after images are uploaded (see EventFormDialog).
  })
}

export function useRefreshData() {
  const qc = useQueryClient()
  return () => invalidateData(qc)
}

export async function uploadEventImage(eventId: string, file: File) {
  const form = new FormData()
  form.set('image', file)
  return api(`/events/${eventId}/images/`, { method: 'POST', form })
}

export async function deleteEventImage(eventId: string, imageId: string) {
  return api(`/events/${eventId}/images/${imageId}/`, { method: 'DELETE' })
}

export function useDeleteEvent() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => api(`/events/${id}/`, { method: 'DELETE' }),
    onSuccess: () => invalidateData(qc),
  })
}

export function useRestoreEvent() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => api(`/events/${id}/restore/`, { method: 'POST' }),
    onSuccess: () => invalidateData(qc),
  })
}

// ---- tags, dashboard --------------------------------------------------------

export function useTags() {
  return useQuery({ queryKey: ['tags'], queryFn: () => api<Tag[]>('/tags/') })
}

export function useDashboard() {
  return useQuery({ queryKey: ['dashboard'], queryFn: () => api<Dashboard>('/dashboard/') })
}
