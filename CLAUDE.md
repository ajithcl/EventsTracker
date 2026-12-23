# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

EventsTracker keeps timelines of events for people, pets or things ("entities"). Django 5.2 REST API (`/api/v1/`) plus a React + TypeScript single-page app in `frontend/`. SQLite by default (`db.sqlite3`, git-ignored). Local virtualenv in `venv/`. See `docs/ARCHITECTURE.md` (design) and `docs/PLAN.md` (modernisation plan).

## Commands

```
scripts/run.sh                         # build UI if needed, migrate, serve everything on http://127.0.0.1:8000/
scripts/dev.sh                         # live reload: Django :8000 + Vite :5173 (open :5173)
venv/bin/python -m pytest              # back-end tests (use -q; one file: pytest events/test_api.py)
cd frontend && npm test                # UI unit tests (vitest)
cd frontend && npm run typecheck && npx oxlint   # types + lint
cd frontend && npm run build           # production build into frontend/dist
venv/bin/python manage.py makemigrations / migrate / createsuperuser
venv/bin/python manage.py spectacular --validate --file schema.yml   # OpenAPI schema check
venv/bin/python manage.py backfill_thumbnails | purge_trash          # maintenance commands
```

## Architecture

- **Apps:** `accounts` (auth/profile API), `entities`, `events` (events, tags, images, dashboard), `common` (pagination, throttles, CSRF helper, image validation/thumbnails, ordering filter). Router is in `EventsTracker/api_urls.py`; `EventsTracker/views.py:spa` serves `frontend/dist/index.html` for all non-API paths.
- **Ownership:** `Entity.user` FK; `Event.entity` FK; tags per user. Always scope querysets by `request.user` (events via `entity__user`). Public ids are UUIDs (`id` in JSON = model `uuid`).
- **Soft delete:** `deleted_at` on Entity/Event. `DELETE` trashes; `DELETE` on a trashed item purges. Lists hide trashed items unless `?trash=1`.
- **Model field names are legacy** (`EntityName`, `EventDate`, ...); serializers expose clean names (`name`, `date`, ...).
- **Uploads:** validate with `common.images.validate_image`; event images are `EventImage` rows with a generated thumbnail; entity covers are stored as a file name in `Entity.ImageFileName` under `media/entities/`.
- **Auth:** session cookies + CSRF (SPA sends `X-CSRFToken`). Login/sign-up are rate limited; `REGISTRATION_OPEN=0` closes sign-up.
- **Front end:** `src/lib/api.ts` (fetch + CSRF), `src/lib/queries.ts` (TanStack Query hooks; after writes everything except `me`/`config` is invalidated), `src/features/*` screens, `src/components/ui` primitives. Tailwind 4 theme tokens live in `src/styles/index.css`; dark mode is the `dark` class on `<html>`.
- **UI wording vs code names:** the UI says *Collections* (API/model: Entity), *Moments* (Event), *Group* (category), *Details* (comments), *Recently deleted* (trash). Routes are `/collections`, `/collections/:id`, `/deleted`. Only user-facing text and routes use the friendly words; keep API and model names unchanged.
- **Offline:** no CDNs; fonts and icons are bundled.

## Repo notes

- `.gitignore` excludes `db.sqlite3`, `media/`, `.secret_key`, `.env`, `__pycache__`, `.idea/`, `frontend/node_modules`, `frontend/dist`.
- Some older files show whole-file diffs because of line-ending changes; avoid committing those unintentionally.
