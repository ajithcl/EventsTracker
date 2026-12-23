# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

EventsTracker is a learning Django 3.2 project for tracking events for persons or objects ("entities"). SQLite database (`db.sqlite3`, git-ignored). A local virtualenv lives in `venv/`. Requirements doc: `EventsTracker_Requirements.docx`.

## Commands

```
python manage.py runserver          # dev server, login page at /
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser    # users for login are Django auth users
python manage.py test               # all tests (security tests live in events/tests.py)
python manage.py test events        # one app
python manage.py test events.tests.SomeTest.test_x   # single test
```

No linter or build step is configured.

## Architecture

Three Django apps wired in `EventsTracker/urls.py`: `login` (mounted at `/`), `events` (`/events/`), `entities` (`/entities/`).

- **Page + JSON pattern**: each app serves one HTML template (`display_events` / `entities` / `login` views) and the page's JS (`<app>/static/js/*.js`) calls sibling endpoints (`create_*`, `get_*`) that return `JsonResponse({'result': 'success'|'error', 'comments'?, 'data'?})`; `data` is a plain list of dicts. JS builds DOM with `.text()`/`.attr()` (never `innerHTML` with user data).
- **Auth**: standard Django auth. `login.views.verify_login` is POST-only (CSRF token from the form), calls `authenticate` + `login()`. Pages use `@login_required` (redirect to `LOGIN_URL='/'`); JSON endpoints use `EventsTracker.common.api_login_required` (401 JSON). Use `request.user`.
- **Data ownership**: `Entity.user` is a FK to the auth user; `Event.entity` is a FK to `Entity`. Always filter by `user=request.user` / look entities up with `user=request.user`. Events page is addressed by `?entity=<id>`.
- **Image uploads**: `EventsTracker.common.save_uploaded_image` validates (extension allow-list, magic bytes, 5 MB) and writes a uuid-named file to `MEDIA_ROOT/entities|events/`; only the file name is stored in `ImageFileName`. `/media/` is served by runserver only (local use).
- **CSRF**: enabled everywhere; forms include `{% csrf_token %}` and `new FormData(this)` / `serialize()` send it.
- **Settings**: `SECRET_KEY` from `DJANGO_SECRET_KEY` or a generated git-ignored `.secret_key`; `DJANGO_DEBUG=0` turns debug off.
- Templates: `login/templates/bootstrap_theme.html` is the shared base theme.

## Repo notes

- `.gitignore` excludes `db.sqlite3`, `media/`, `.secret_key`, `__pycache__`, `.idea/`. Older commits still contain tracked copies of some of these.
