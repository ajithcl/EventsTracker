# EventsTracker Architecture

A small server-rendered Django 3.2 application with a jQuery front end. Users log in, create **entities** (people or objects) and record dated **events** against each entity, optionally with an image.

## 1. Stack

| Layer | Technology |
|---|---|
| Backend | Django 3.2, Python (venv in `venv/`) |
| Database | SQLite (`db.sqlite3`, committed to git) |
| Front end | Django templates, Bootstrap 5.1.1 and jQuery 3.6 from CDNs |
| Auth | `django.contrib.auth` users, with a hand-rolled session flag |
| File storage | Local filesystem, inside each app's `static/` directory |

## 2. Project layout

```
EventsTracker/     project package: settings.py, root urls.py, wsgi/asgi
login/             login page, credential check, logout; shared base template
entities/          Entity model, entity page and JSON endpoints, image upload
events/            Event model, event page and JSON endpoints, image upload
static/            empty project-level static dir (STATICFILES_DIRS is commented out)
```

Each app holds its own `views.py`, `urls.py`, `models.py`, `functions.py` (upload helper), `templates/` and `static/js/`. `login/templates/bootstrap_theme.html` is the base layout that every page extends.

## 3. Routing

Root `EventsTracker/urls.py` includes the three apps.

| URL | View | Purpose |
|---|---|---|
| `/` | `login.views.login` | Login page |
| `/login/verify_login` | `login.views.verify_login` | GET credential check, returns JSON |
| `/logout` | `login.views.logout` | Clears session flag, renders login page |
| `/entities/` | `entities.views.entities` | Entity list page (needs login) |
| `/entities/create_entity` | `create_entity` | POST, multipart, creates an Entity |
| `/entities/get_entities` | `get_entity_details` | GET, the user's entities as JSON |
| `/events/?entityname=X` | `events.views.display_events` | Event page for entity X |
| `/events/create_event` | `create_event` | POST, multipart, creates an Event |
| `/events/get_events?entity_name=X` | `get_event_details` | GET, events for X, newest first |
| `/admin/` | Django admin | No models are registered |

## 4. Request pattern: thin page, JSON API

Every screen follows the same two-step pattern:

1. A Django view renders a mostly static HTML template. Only `events.html` receives context (`entity_name`).
2. The page's JS (`<app>/static/js/*.js`) fetches data from sibling endpoints with `$.ajax`. It builds the DOM by injecting HTML strings. Create forms submit `FormData` (so images can be uploaded), then show a temporary success alert.

All endpoints return `JsonResponse({'result': 'success' | 'error', 'comments'?: ..., 'data'?: ...})`. List endpoints put `serializers.serialize('json', queryset)` in `data` as a **string**, so the client calls `JSON.parse(data.data)` and reads `row.fields.<Field>`.

```mermaid
sequenceDiagram
    participant B as Browser (jQuery)
    participant V as Django views
    participant DB as SQLite
    participant FS as static/images
    B->>V: GET /login/verify_login?login_name&login_password
    V->>V: authenticate() then session["logged_user"] = username
    V-->>B: {"result":"success"}
    B->>V: GET /entities/ (page)
    B->>V: GET /entities/get_entities
    V->>DB: Entity.filter(UserId=session user)
    V-->>B: {"data": "<serialized JSON string>"}
    B->>V: POST /entities/create_entity (FormData + image)
    V->>FS: write entity_<timestamp>.<ext>
    V->>DB: Entity.create(... ImageFileName)
    V-->>B: {"result":"success"}
```

User flow: login, then redirect to `/entities`. Each entity card links to `/events?entityname=<name>`, and the events page lists and creates events for that entity.

## 5. Authentication and session

- `verify_login` calls `django.contrib.auth.authenticate()`. On success it stores only the username in `request.session['logged_user']`. It does **not** call `django.contrib.auth.login()`, so `request.user` is never populated.
- Views read `request.session['logged_user']` directly. There is no `@login_required` and no middleware.
- Only the `entities` page checks for an empty value (returns "Please login"). The `events` page and the JSON endpoints do not check.
- Logout sets the session value to `''`.
- Users are created with `createsuperuser` or the admin. There is no sign-up flow.

## 6. Data model

```mermaid
erDiagram
    ENTITY {
        string EntityName "max 20"
        date CreatedDate
        date UpdatedDate
        string Comments "max 1000"
        string ImageFileName "max 50"
        string UserId "max 20, default blank_user"
    }
    EVENT {
        date EventDate
        string EntityName "max 25"
        string EventName "max 25"
        string Comments "max 500"
        string UserId "max 25"
        string ImageFileName "max 50, default empty"
    }
    ENTITY ||--o{ EVENT : "linked by EntityName string"
```

There are **no foreign keys**. Ownership is the `UserId` column holding the username, and an Event points to its Entity by name string (a commented-out `EntityId` field shows an intended UUID link). Every read filters on `UserId=<session user>`.

## 7. Image upload

`handle_uploaded_file` exists as two near-identical copies (`entities/functions.py`, `events/functions.py`). It builds a name from the prefix plus the current timestamp, adds the original extension, and writes the file straight into a static directory.

| App | Prefix | Written to | Browser URL used by JS |
|---|---|---|---|
| entities | `entity_` | `entities/static/images/entities/` | `../static/images/entities/<file>` |
| events | `event_` | `events/static/images/` | `../static/images/<file>` |

Only the filename is stored in `ImageFileName`. Django's staticfiles app serves the files, so new uploads are visible in development without `collectstatic`. There is no `MEDIA_ROOT`.

## 8. Known issues and design caveats

Worth knowing before extending the code:

- **No access control on pages and APIs.** `request.session['logged_user']` raises `KeyError` (HTTP 500) for a client that never logged in. The events page has no login check at all.
- **CSRF disabled** on both create endpoints (`@csrf_exempt`).
- **Credentials sent in a GET query string**, which ends up in logs and history.
- **Upload handling is weak.** There is no type or size validation, and `name.split('.')[1]` breaks on names with several dots or none. Files are written to a relative path, so the server must run from the repo root.
- **XSS risk.** Entity and event fields are interpolated into `innerHTML` unescaped. The template also writes `value={{entity_name}}` without quotes.
- **Name-based linking is fragile.** Renaming an entity orphans its events. Entity names are not unique per user. The same name for two users is fine only because of the `UserId` filter.
- **Field-length mismatches.** `Entity.EntityName` allows 20 characters but `Event.EntityName` allows 25. Neither is validated before save, and SQLite does not enforce the limit.
- **Unused or inert code.** `UpdatedDate` is only ever set at creation. The admin files register nothing, the `tests.py` files are empty, and `login` has no models.
- **Repo hygiene.** `db.sqlite3`, `__pycache__`, `.idea/` and some uploaded images are tracked in git. `SECRET_KEY` is the committed `django-insecure-…` key, with `DEBUG=True` and empty `ALLOWED_HOSTS`, so the settings are not production-ready.
