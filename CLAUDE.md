# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

EventsTracker is a learning Django 3.2 project for tracking events for persons or objects ("entities"). SQLite database (`db.sqlite3`, committed to git). A local virtualenv lives in `venv/`. Requirements doc: `EventsTracker_Requirements.docx`.

## Commands

```
python manage.py runserver          # dev server, login page at /
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser    # users for login are Django auth users
python manage.py test               # all tests (tests.py files are currently empty stubs)
python manage.py test events        # one app
python manage.py test events.tests.SomeTest.test_x   # single test
```

No linter or build step is configured.

## Architecture

Three Django apps wired in `EventsTracker/urls.py`: `login` (mounted at `/`), `events` (`/events/`), `entities` (`/entities/`).

- **Page + JSON pattern**: each app serves one HTML template (`display_events` / `entities` / `login` views) and the page's JS (`<app>/static/js/*.js`) calls sibling endpoints (`create_*`, `get_*`) that return `JsonResponse({'result': 'success'|'error', ...})`. Business logic is in the views; `functions.py` holds helpers (e.g. image upload).
- **Auth**: `login.views.verify_login` uses `django.contrib.auth.authenticate` (via GET params) and then stores the username in `request.session['logged_user']`. Other views read that session key directly (no `@login_required`); logout sets it to `''`. The views index `request.session['logged_user']` directly, so they raise KeyError if the user never logged in.
- **Per-user data without foreign keys**: `Entity` and `Event` store `UserId` as a plain CharField holding the username, and `Event` references its entity by `EntityName` string (the `EntityId` field is commented out). Queries filter by `UserId=request.session['logged_user']`.
- **Image uploads**: `entities/functions.py:handle_uploaded_file` writes files straight into `entities/static/images/entities/` with a timestamp-based name; only the filename is stored in `ImageFileName`. Events use the same field. No MEDIA settings are used; images are served as static files.
- **CSRF**: create endpoints are decorated `@csrf_exempt`.
- Templates: `login/templates/bootstrap_theme.html` is the shared base theme.

## Repo notes

- `__pycache__/*.pyc` and `.idea/` files are tracked in git, so they show up as modified noise; avoid committing them unintentionally.
