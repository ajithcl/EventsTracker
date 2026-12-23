# EventsTracker architecture

EventsTracker keeps timelines of events for people, pets or things ("entities"). It is a **Django REST API** with a **React single-page app**. Everything runs on one machine and works offline.

## 1. Stack

| Layer | Technology |
|---|---|
| Back end | Django 5.2, Django REST Framework, drf-spectacular (OpenAPI), Pillow |
| Database | SQLite by default; `DATABASE_URL` switches to Postgres etc. |
| Front end | React 19, TypeScript (strict), Vite, Tailwind CSS 4, Radix UI primitives, TanStack Query, React Router, React Hook Form + Zod, Motion |
| Tests | pytest + pytest-django (API), Vitest + Testing Library (UI) |

## 2. Layout

```
EventsTracker/   settings, root urls, api_urls (router), spa view
accounts/        sign-up, login, logout, profile, password (API only)
entities/        Entity model, serializer, viewset (api.py)
events/          Event, EventImage, Tag models, serializers, viewsets, dashboard, management commands
common/          pagination, throttles, csrf helper, image validation + thumbnails, ordering filter
frontend/        Vite + React app (src/app, components, features/*, lib)
scripts/         run.sh (build + serve), dev.sh (live reload)
docs/            ARCHITECTURE.md, PLAN.md
```

## 3. Request flow

```mermaid
sequenceDiagram
    participant B as Browser (React)
    participant D as Django
    participant DB as Database
    participant FS as media/
    B->>D: GET /collections/abc (any non-API path)
    D-->>B: frontend/dist/index.html
    B->>D: GET /api/v1/auth/me (session cookie)
    D-->>B: 200 user, or 401/403
    B->>D: POST /api/v1/events/ (JSON, X-CSRFToken)
    D->>DB: validate, check entity belongs to user, insert
    B->>D: POST /api/v1/events/{id}/images/ (multipart)
    D->>FS: validate, store original + JPEG thumbnail
    D-->>B: image urls
```

Django serves the built React app (`frontend/dist`) for every path that is not `/api`, `/admin`, `/media` or `/static`. React Router handles the screens. In development, Vite runs on :5173 and proxies `/api` and `/media` to Django on :8000.

## 4. API (`/api/v1/`)

Interactive schema: `GET /api/schema/` (OpenAPI YAML). All endpoints need a login except `auth/csrf`, `auth/config`, `auth/register`, `auth/login`.

| Endpoint | Purpose |
|---|---|
| `auth/register`, `auth/login`, `auth/logout`, `auth/me` (GET/PATCH), `auth/password` | Accounts and profile (theme, display name, email) |
| `entities/` | CRUD. Query: `search`, `category`, `ordering` (`name`, `created`, `updated`, `event_count`, `last_event`, prefix `-` to reverse), `trash=1`, `page` |
| `entities/{id}/restore/`, `entities/categories/`, `entities/{id}/events/` | Restore from trash, category list, an entity's events |
| `events/` | CRUD. Query: `entity`, `tag`, `date_from`, `date_to`, `search`, `ordering`, `trash=1` |
| `events/{id}/images/` (POST), `events/{id}/images/{image_id}/` (DELETE), `events/{id}/images/reorder/` | Photos (max 10 per event) |
| `tags/` | CRUD |
| `dashboard/` | Counts, recent events, events per month, most active entities |

Conventions: ids are UUIDs; lists are paginated (`count`, `next`, `previous`, `results`); validation errors are `{field: [messages]}`. `DELETE` moves an item to the trash, and `DELETE` on an item already in the trash removes it permanently. `manage.py purge_trash` removes items trashed more than 30 days ago.

## 5. Security model

- **Sessions + CSRF.** DRF `SessionAuthentication`. The SPA calls `auth/csrf` once and sends `X-CSRFToken` on writes. Login and sign-up check CSRF explicitly.
- **Rate limiting.** Login and sign-up: 20/minute per IP. General: 2000/hour per user.
- **Ownership.** Every query is scoped to `request.user` (entities directly, events through their entity, tags by user). Another user's id returns 404.
- **Uploads.** Extension allow-list, leading-bytes check, Pillow verification, 5 MB cap, random file names, thumbnails re-encoded as JPEG.
- **Rendering.** React escapes all text; no `dangerouslySetInnerHTML`.
- **Config.** Secret key from `DJANGO_SECRET_KEY` or a generated, git-ignored `.secret_key`; `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DATABASE_URL`, `REGISTRATION_OPEN` from the environment or `.env`.

## 6. Data model

```mermaid
erDiagram
    USER ||--o{ ENTITY : owns
    USER ||--o{ TAG : owns
    USER ||--|| PROFILE : has
    ENTITY ||--o{ EVENT : has
    EVENT ||--o{ EVENT_IMAGE : has
    EVENT }o--o{ TAG : tagged
    ENTITY {
        uuid uuid
        string EntityName "max 20"
        string category "max 30"
        string Comments "max 1000"
        string ImageFileName "cover, in media/entities"
        datetime deleted_at "soft delete"
    }
    EVENT {
        uuid uuid
        date EventDate
        string EventName "max 25"
        string Comments "max 500"
        datetime deleted_at "soft delete"
    }
    EVENT_IMAGE {
        uuid uuid
        file image
        file thumbnail
        int position
    }
```

## 7. Caveats

- **Local use.** `ALLOWED_HOSTS` defaults to localhost, `DEBUG` defaults to on, and `/media/` and the built app are served by Django itself. A real deployment needs a web server for static and media files and `DJANGO_DEBUG=0`.
- **Offline.** All JS, CSS and fonts are bundled. Only the first `npm install` and `pip install` need the internet.
- **Gaps.** No end-to-end browser test suite is checked in (the UI was verified manually in Chrome). Password reset by email is not implemented. The admin site (`/admin/`) works for superusers.
- **History.** The original server-rendered app (login/entities/events templates and jQuery) was replaced by this design. See git history for it.
