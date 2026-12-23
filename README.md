# EventsTracker
A learning web project for tracking events for persons or objects.


## How to run (local machine)

Requires Python 3.9+.

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # only if you need a new user
python manage.py runserver
```

Then open http://127.0.0.1:8000/ and log in.

Notes:
- This app is intended for local use only. Keep the server on `127.0.0.1` and don't expose it to a network.
- Data is stored in `db.sqlite3`, and uploaded images in the `static/images` folders under `entities/` and `events/`. Back these up if they matter.
- Forgot a password? Run `python manage.py changepassword <username>`.
- More detail: see `docs/ARCHITECTURE.md`.
