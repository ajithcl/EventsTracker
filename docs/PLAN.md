# Modernisation plan: Django API + React front end

Status: implemented (phases 0 to 5). Differences from the plan: settings stay in one env-driven `settings.py` instead of a base/local split; no Playwright suite (UI was verified manually in Chrome); avatars were left out of the profile.

## 1. Decisions

| Area | Decision | Why |
|---|---|---|
| Language | TypeScript, strict mode | Catches API mismatches as the code grows |
| UI | React, Vite, Tailwind, shadcn/ui, Framer Motion, lucide icons | Modern look, accessible, all bundled locally |
| Data fetching | TanStack Query, React Router, React Hook Form with Zod | Caching, routing and validation are standard and testable |
| API | Django REST Framework under `/api/v1/`, OpenAPI schema from drf-spectacular | Versioned, documented API; a mobile app can use it later |
| Auth | Session login with CSRF, sign-up included | Safest for a same-origin app; token auth can be added later |
| IDs in the API | UUIDs, not integers | Records cannot be guessed or counted |
| Database | SQLite locally, settings driven by `DATABASE_URL` | Postgres is a config change |
| File storage | Django storage abstraction, thumbnails via Pillow | S3 or similar can replace local disk later |
| Deletes | Soft delete with a 30-day trash for entities and events | Users will delete things by mistake |
| Config | Environment variables, with a `.env.example` | Required for any deployment |
| Quality | pytest, Vitest, Playwright end-to-end, ESLint, Prettier, GitHub Actions CI | A safety net for growth |
| Offline | All packages, fonts and icons bundled, no CDNs | Owner requirement |

## 2. Layout

```
EventsTracker/        Django project (settings split: base / local)
accounts/             sign-up, login, profile, password change (replaces login app)
entities/  events/    models, serializers, viewsets, tests
common/               uploads, permissions, pagination, throttles
frontend/             Vite + React + TS
  src/{app,components,features/{auth,entities,events,dashboard},lib,styles}
docs/                 ARCHITECTURE.md, API.md, PLAN.md
```

Normal use: `npm run build` writes `frontend/dist`, and Django serves it. The old templates and JS are removed at the end.

## 3. Data model changes

- **Entity:** UUID, `deleted_at`, `UpdatedDate` that actually updates, optional `category`.
- **Event:** UUID, `deleted_at`, tags.
- **EventImage (new):** several images per event, with thumbnail, file size, sort order. The current single image becomes the first one via a migration.
- **Tag (new):** per user, many-to-many with events.
- **Profile (new):** display name, avatar, theme preference.

All changes use data-preserving migrations, with a database backup first.

## 4. API (login required except sign-up and login)

- `POST /auth/register`, `/auth/login`, `/auth/logout`, `GET /auth/me`, `POST /auth/password`
- `/entities/`: list, create, read, update, delete, with search, sort, pagination and `?trash=1`; `POST /entities/{id}/restore`
- `/entities/{id}/events/`, `/events/`, `/events/{id}/`: full CRUD, filters for text, date range, tag, entity
- `/events/{id}/images/`: upload, delete, reorder
- `/tags/`: CRUD
- `/dashboard/`: counts, recent activity, per-month event chart

Every query is scoped to the logged-in user. Responses are paginated. Login and sign-up are rate limited. Uploads keep the current validation (type, magic bytes, size).

## 5. Screens

1. Login and sign-up
2. Dashboard: summary tiles, recent activity, small chart
3. Entities: card grid with search, sort, category filter; create/edit modal with drag-and-drop image upload; delete from a card menu
4. Entity detail: header with cover image and counts; events in a timeline grouped by month, with thumbnails, lightbox, tag chips, filters
5. Trash: restore or delete forever
6. Profile and settings: theme, password, account

Everywhere: light and dark mode, phone-friendly layout, toasts, skeleton loaders, empty states, keyboard accessibility.

## 6. Phases

0. **Setup check:** confirm Node 18+ and npm.
1. **Foundation:** DRF, settings split, auth API with tests, Vite scaffold, app shell, theme and dark mode, login and sign-up screens.
2. **Entities and events:** API and screens including timeline, modals, uploads; existing data migrated.
3. **Edit, delete, trash, search, filters, tags.**
4. **Dashboard, multiple images and thumbnails, profile.**
5. **Hardening and cleanup:** Playwright tests, CI, remove old templates, update docs and `CLAUDE.md`, one-command run script.

## 7. Risks

- Old pages stay until phase 2 or 3, so both versions run side by side for a while.
- The first `npm install` needs the internet once; afterwards the app runs offline.
- Roughly 150 npm packages is normal for React but a bigger footprint than today.
- Sign-up is open by default; a setting will turn it off.
- UI is checked in Chrome with screenshots at each phase.
