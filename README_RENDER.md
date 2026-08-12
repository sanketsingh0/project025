# FinSight — Render-ready Flask Web Application

This folder is the cleaned web/deployment version of FinSight.

## What was fixed

- Centralized SQLite database path and connection handling in `database.py`.
- Added automatic database creation and migration for older `users.db` schemas.
- Removed direct `sqlite3.connect("users.db")` usage from the Flask analytics, notifications, AI insights, and reports modules.
- Added `/health` endpoint for Render health checks.
- Added production-safe session cookie settings.
- Added SMTP configuration checks so missing email credentials do not crash the server.
- Fixed budget month/year comparison to use integer values.
- Added optional `ADMIN_EMAIL` environment variable for making one registered account an admin.
- Updated Gunicorn command for a stable single-worker SQLite deployment.
- Removed local secrets, database files, build artifacts, Git metadata, and Python cache files from this deployment package.

## Render deployment

1. Push the contents of this folder to a new GitHub repository.
2. In Render, create a **Web Service** from that repository.
3. Render can use `render.yaml`, or set:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn --workers 1 --threads 4 --timeout 120 app:app`
4. Add these environment variables:
   - `SECRET_KEY` — use a long random secret. Render can generate it when using `render.yaml`.
   - `EMAIL` — Gmail address used for SMTP.
   - `APP_PASSWORD` — Gmail App Password, not the normal Gmail password.
   - `ADMIN_EMAIL` — optional; when this email registers, the account is created with the `admin` role.
5. Deploy and open `/health`. It should return JSON with `"status": "ok"`.

## Important SQLite note

The application is deployable with SQLite, but SQLite stored on a normal Render web-service filesystem is not persistent across every restart/redeploy. This package is therefore suitable for a demo/college/internship deployment.

For production use with permanent financial data, migrate the database to PostgreSQL or attach supported persistent storage.

## Email

Never commit `.env` or Gmail App Passwords to GitHub. Configure the credentials in Render Environment Variables.

If an App Password was previously exposed in an old copy of this project, revoke it in Google and create a new one.

## Local run

```bash
python -m pip install -r requirements.txt
python app.py
```

Then open:

`http://127.0.0.1:5000`

## Project entry point

Render starts:

`app.py` → `app`

through Gunicorn.

The old Tkinter source files are retained for reference, but the deployed web application uses Flask, Jinja templates, and the modules imported by `app.py`.
