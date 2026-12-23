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
entities/          Entity model, form, entity page and JSON endpoints
events/            Event model, form, event page and JSON endpoints
static/            empty project-level static dir (STATICFILES_DIRS is commented out)
```

Each app holds its own `views.py`, `urls.py`, `models.py`, `forms.py` (ModelForm validation), `templates/` and `static/js/`. `EventsTracker/common.py` holds the shared `api_login_required` decorator and `save_uploaded_image`. `login/templates/bootstrap_theme.html` is the base layout that every page extends.

## 3. Routing

Root `EventsTracker/urls.py` includes the three apps.

| URL | View | Purpose |
|---|---|---|
| `/` | `login.views.login` | Login page |
| `/login/verify_login` | `login.views.verify_login` | POST (CSRF-protected) credential check, returns JSON |
| `/logout` | `login.views.logout` | Logs out, redirects to `/` |
| `/entities/` | `entities.views.entities` | Entity list page (`@login_required`) |
| `/entities/create_entity` | `create_entity` | POST, multipart, creates an Entity |
| `/entities/get_entities` | `get_entity_details` | GET, the user's entities as JSON |
| `/events/?entity=<id>` | `events.views.display_events` | Event page for the user's entity (404 otherwise) |
| `/events/create_event` | `create_event` | POST, multipart, creates an Event |
| `/events/get_events?entity_id=<id>` | `get_event_details` | GET, events for that entity, newest first |
| `/admin/` | Django admin | No models are registered |

## 4. Request pattern: thin page, JSON API

Every screen follows the same two-step pattern:

1. A Django view renders a mostly static HTML template. Only `events.html` receives context (`entity`).
2. The page's JS (`<app>/static/js/*.js`) fetches data from sibling endpoints with `$.ajax`. It builds the DOM with jQuery `.text()`/`.attr()`, so user text is never parsed as HTML. Create forms submit `FormData` (so images can be uploaded), then show a temporary success alert.

All endpoints return `JsonResponse({'result': 'success' | 'error', 'comments'?: ..., 'data'?: ...})`. List endpoints put a plain list of dicts in `data` (for example `{id, name, comments, image}`).

```mermaid
sequenceDiagram
    participant B as Browser (jQuery)
    participant V as Django views
    participant DB as SQLite
    participant FS as media/
    B->>V: POST /login/verify_login (form + CSRF token)
    V->>V: authenticate() then login(request, user)
    V-->>B: {"result":"success"}
    B->>V: GET /entities/ (page)
    B->>V: GET /entities/get_entities
    V->>DB: Entity.filter(user=request.user)
    V-->>B: {"data": [{"id","name","comments","image"}]}
    B->>V: POST /entities/create_entity (FormData + image)
    V->>FS: validate, write media/entities/entity_<uuid>.<ext>
    V->>DB: Entity.create(... ImageFileName)
    V-->>B: {"result":"success"}
```

User flow: login, then redirect to `/entities`. Each entity card links to `/events/?entity=<id>`, and the events page lists and creates events for that entity.

## 5. Authentication and session

- `verify_login` is POST-only. It calls `authenticate()` and then `django.contrib.auth.login()`, so `request.user` and the standard session machinery are used everywhere.
- Pages use `@login_required` (redirect to `LOGIN_URL = '/'`). JSON endpoints use `api_login_required`, which answers HTTP 401 with JSON.
- Logout calls `django.contrib.auth.logout()` and redirects to `/`.
- Users are created with `createsuperuser` or the admin. There is no sign-up flow.

## 6. Data model

```mermaid
erDiagram
    USER ||--o{ ENTITY : owns
    ENTITY ||--o{ EVENT : has
    ENTITY {
        string EntityName "max 20"
        date CreatedDate
        date UpdatedDate
        string Comments "max 1000, optional"
        string ImageFileName "max 50, optional"
    }
    EVENT {
        date EventDate
        string EventName "max 25"
        string Comments "max 500, optional"
        string ImageFileName "max 50, optional"
    }
```

`Entity.user` and `Event.entity` are foreign keys (`on_delete=CASCADE`). Views always scope queries by `user=request.user`, so an event can only be created on, or read from, one of the user's own entities. Input is validated by `EntityForm` and `EventForm`.

## 7. Image upload

`EventsTracker.common.save_uploaded_image` is the single upload path. It allows only `.jpg .jpeg .png .gif .webp`, checks the file's leading bytes match, rejects files over 5 MB, and writes a `uuid4`-named file under `MEDIA_ROOT`.

| App | Prefix | Written to | Browser URL |
|---|---|---|---|
| entities | `entity_` | `media/entities/` | `/media/entities/<file>` |
| events | `event_` | `media/events/` | `/media/events/<file>` |

Only the filename is stored in `ImageFileName`. `/media/` is served by Django's `static()` URL helper, which works only with the dev server. That is fine for local use. Any real deployment needs a web server for `media/`.

## 8. Security notes and remaining caveats

Fixed in the security pass: login checks everywhere, real foreign keys, escaped rendering, CSRF protection, POST login, upload validation, ownership checks, settings from the environment, git-ignored data. Still to know:

- **Local use only.** `ALLOWED_HOSTS` is `127.0.0.1`/`localhost`, `DEBUG` defaults to on, and `/media/` is served by the dev server. Do not expose it to a network as is.
- **No login rate limiting or password policy beyond Django's defaults.** Logout works on GET.
- **Bootstrap and jQuery come from CDNs** (jQuery without an integrity hash), so the pages need internet access.
- **Unused code.** `UpdatedDate` is only set at creation, and the admin registers no models.
- **Secrets.** `SECRET_KEY` comes from `DJANGO_SECRET_KEY` or the git-ignored `.secret_key`. The old key is still in git history, so do not reuse it.
