# EventsTracker

[![CI](https://github.com/ajithcl/EventsTracker/actions/workflows/ci.yml/badge.svg)](https://github.com/ajithcl/EventsTracker/actions/workflows/ci.yml)

A web app for keeping timelines of the moments that matter: milestones, visits, repairs and photos for people, pets or things.
Built with Django (REST API) and a React + TypeScript front end. Works fully offline on your own machine.

![Demo](docs/screenshots/demo.gif)

<h3> Update History </h3>
<table>
  <tr>
    <th> Date</th>
    <th> Changes</th>
    <th> Comments</th>
  </tr>
  <tr>
    <td> 23 Dec 2026</td>
    <td> Demo data, CI and Docker </td>
    <td>Added <code>seed_demo</code> command (demo user with sample collections, moments, tags and real photos), GitHub Actions CI (back-end and front-end checks), Dockerfile and docker-compose, README screenshots and demo GIF.</td>
  </tr>
  <tr>
    <td> 23 Dec 2026</td>
    <td> Friendlier wording </td>
    <td>The UI now says Collections, Moments and Recently deleted instead of Entities, Events and Trash. API and database names are unchanged.</td>
  </tr>
  <tr>
    <td> 23 Dec 2026</td>
    <td> New React + TypeScript front end </td>
    <td>Replaced the server-rendered pages with a single-page app: dashboard, collections grid, moment timeline, multi-photo lightbox, tags, search, dark mode, mobile layout. Bundled fonts and icons, so it works without internet.</td>
  </tr>
  <tr>
    <td> 23 Dec 2026</td>
    <td> REST API v1 </td>
    <td>Accounts, collections, moments, tags, photos with thumbnails, dashboard, soft delete with a 30-day Recently deleted, pagination, rate limiting and an OpenAPI schema at <code>/api/schema/</code>.</td>
  </tr>
  <tr>
    <td> 23 Dec 2026</td>
    <td> Security fixes </td>
    <td>Per-user data isolation, safe uploads (type, size and content checks), CSRF protection, no stored XSS, login rate limits, secrets moved out of the code.</td>
  </tr>
  <tr>
    <td> 03 May 2022</td>
    <td> Blank image thumbnails corrected </td>
    <td>When Image is not present it was showing non image available icon. Fixed this.</td>
  </tr>
  <tr>
    <td> 22 Oct 2021</td>
    <td> initial working version </td>
    <td></td>
  </tr>
 </table>


In our day-to-day life we may have many people or things (such as vehicles), which we may need to track their life events or changes.
Best of example is tracking events or milestones of a baby such as first time he/she started walking, sitting, naming ceremony date etc.
This application designed to built for storing such events and images attached to it.

<h3> Ingredients </h3>
Python, Django 5 and Django REST Framework, React 19 with TypeScript, Vite, Tailwind CSS 4, TanStack Query and SQLite3 (PostgreSQL optional).

<h3> Who can use this? </h3>
Everyone.

<h3> How does it look? </h3>

| Home | Collections |
|---|---|
| ![Home](docs/screenshots/home-light.png) | ![Collections](docs/screenshots/collections-light.png) |

| A collection's timeline (dark mode) | On a phone |
|---|---|
| ![Timeline](docs/screenshots/timeline-dark.png) | ![Mobile](docs/screenshots/mobile-timeline.png) |

<details>
<summary>The original 2021 version (server-rendered pages)</summary>

Login page:

  ![ss1](https://user-images.githubusercontent.com/44773122/138453837-1ebd0388-4b11-44b4-a16b-134ab2ab4c0d.PNG)

Entities page for creating individiual entities to track:

 ![ss2](https://user-images.githubusercontent.com/44773122/138453935-3c8e698a-b2ab-4911-acda-0199f01c8a2c.PNG)

Events page associated with each entity:

  ![ss3](https://user-images.githubusercontent.com/44773122/138454022-2139f733-6810-4b82-ae5a-bc0498454bc9.PNG)

</details>

## How to run (local machine)

Requirements: Python 3.11+ and Node.js 18+ (Node is only needed to build the UI).

```
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
scripts/run.sh                      # builds the UI on first run, migrates, serves
```

Open http://127.0.0.1:8000/ and create an account on the sign-up page (or run `python manage.py createsuperuser`).

For live-reload UI development use `scripts/dev.sh` and open http://127.0.0.1:5173/.

### With Docker

```
docker compose up --build           # then open http://127.0.0.1:8000/
```

Data and uploaded photos are kept in Docker volumes. The port is published on `127.0.0.1` only.

### Try it with demo data

```
python manage.py seed_demo demo choose-a-password
```

This creates a user with nine collections, about 50 moments, tags and a deleted item. To add real photos first run
`python scripts/fetch_demo_photos.py` (needs internet once). The photos come from Wikimedia Commons and each keeps its own
licence; authors and licences are listed in `demo_assets/CREDITS.txt` after the download.

Notes:
- Intended for local use only. Keep the server on `127.0.0.1`.
- Data is in `db.sqlite3` and uploaded images in `media/`. Both are git-ignored, so back them up.
- After the first `pip install` and `npm install` the app works fully offline.
- Optional settings (see `.env.example`): `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DATABASE_URL`, `REGISTRATION_OPEN=0` to close sign-up.
- Forgot a password? `python manage.py changepassword <username>`.
- Tests: `python -m pytest` and `cd frontend && npm test`. CI runs both plus type, lint and schema checks. Design: `docs/ARCHITECTURE.md`.
