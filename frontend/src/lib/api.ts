export class ApiError extends Error {
  status: number
  data: unknown
  constructor(status: number, data: unknown) {
    super(extractMessage(data) ?? `Request failed (${status})`)
    this.status = status
    this.data = data
  }
  /** DRF field errors, e.g. { name: ["This field is required."] } */
  get fieldErrors(): Record<string, string> {
    const out: Record<string, string> = {}
    if (this.data && typeof this.data === 'object') {
      for (const [key, value] of Object.entries(this.data as Record<string, unknown>)) {
        if (key === 'detail') continue
        out[key] = Array.isArray(value) ? String(value[0]) : String(value)
      }
    }
    return out
  }
}

function extractMessage(data: unknown): string | undefined {
  if (data && typeof data === 'object') {
    const d = data as Record<string, unknown>
    if (typeof d.detail === 'string') return d.detail
    const first = Object.values(d)[0]
    if (Array.isArray(first) && typeof first[0] === 'string') return first[0]
  }
  return undefined
}

function csrfToken() {
  const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/)
  return match ? decodeURIComponent(match[1]) : ''
}

type Params = Record<string, string | number | boolean | undefined | null>

interface Options {
  method?: 'GET' | 'POST' | 'PATCH' | 'DELETE'
  json?: unknown
  form?: FormData
  params?: Params
  signal?: AbortSignal
}

export async function ensureCsrf() {
  if (!csrfToken()) await fetch('/api/v1/auth/csrf', { credentials: 'same-origin' })
}

export function buildQuery(params?: Params) {
  const qs = new URLSearchParams()
  for (const [k, v] of Object.entries(params ?? {})) {
    if (v !== undefined && v !== null && v !== '') qs.set(k, String(v))
  }
  const s = qs.toString()
  return s ? `?${s}` : ''
}

export async function api<T = unknown>(path: string, opts: Options = {}): Promise<T> {
  const method = opts.method ?? 'GET'
  const headers: Record<string, string> = { Accept: 'application/json' }
  let body: BodyInit | undefined
  if (method !== 'GET') {
    await ensureCsrf()
    headers['X-CSRFToken'] = csrfToken()
  }
  if (opts.form) body = opts.form
  else if (opts.json !== undefined) {
    headers['Content-Type'] = 'application/json'
    body = JSON.stringify(opts.json)
  }
  const res = await fetch(`/api/v1${path}${buildQuery(opts.params)}`, {
    method,
    headers,
    body,
    credentials: 'same-origin',
    signal: opts.signal,
  })
  if (res.status === 204) return undefined as T
  const text = await res.text()
  let data: unknown = undefined
  try {
    data = text ? JSON.parse(text) : undefined
  } catch {
    data = { detail: 'Unexpected server response.' }
  }
  if (!res.ok) throw new ApiError(res.status, data)
  return data as T
}
