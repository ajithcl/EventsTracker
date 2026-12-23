export interface User {
  username: string
  email: string
  display_name: string
  theme: 'system' | 'light' | 'dark'
}

export interface Paginated<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export interface Entity {
  id: string
  name: string
  comments: string
  category: string
  created: string
  updated: string
  deleted_at: string | null
  cover: string | null
  event_count: number
  last_event_date: string | null
}

export interface TagBrief {
  id: string
  name: string
  color: string
}

export interface Tag extends TagBrief {
  event_count: number
}

export interface EventImage {
  id: string
  url: string
  thumbnail_url: string
  size: number
  position: number
}

export interface EventItem {
  id: string
  entity_id: string
  entity_name: string
  name: string
  date: string
  comments: string
  tag_list: TagBrief[]
  images: EventImage[]
  created_at: string | null
  deleted_at: string | null
}

export interface Dashboard {
  counts: { entities: number; events: number; tags: number; images: number }
  recent_events: EventItem[]
  per_month: { month: string; count: number }[]
  top_entities: { id: string; name: string; event_count: number }[]
}
