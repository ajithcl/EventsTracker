# EventsTracker
A learning web project for tracking events for persons or objects.


## How to run (local machine)

Requirements: Python 3.11+ and Node.js 18+ (Node is only needed to build the UI).

```
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
scripts/run.sh                      # builds the UI on first run, migrates, serves
```

Open http://127.0.0.1:8000/ and create an account on the sign-up page (or run `python manage.py createsuperuser`).

For live-reload UI development use `scripts/dev.sh` and open http://127.0.0.1:5173/.

Notes:
- Intended for local use only. Keep the server on `127.0.0.1`.
- Data is in `db.sqlite3` and uploaded images in `media/`. Both are git-ignored, so back them up.
- After the first `pip install` and `npm install` the app works fully offline.
- Optional settings (see `.env.example`): `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DATABASE_URL`, `REGISTRATION_OPEN=0` to close sign-up.
- Forgot a password? `python manage.py changepassword <username>`.
- Tests: `python -m pytest` and `cd frontend && npm test`. Design: `docs/ARCHITECTURE.md`.
