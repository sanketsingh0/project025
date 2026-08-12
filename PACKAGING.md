# FinSight - Packaging Guide

This guide explains how to build FinSight into a distributable Windows `.exe`.

## Requirements

- Python 3.13+
- All project dependencies installed (`pip install -r requirements.txt`)
- PyInstaller (`pip install pyinstaller`)

## Build

Run the build script from the project root:

```bash
python build_exe.py
```

This will:

1. Install PyInstaller if missing.
2. Build `FinSight.exe` as a **single-file** Windows executable using PyInstaller.
3. Place the output in the `dist/` folder.
4. Copy `.env` and `users.db` next to the EXE (required at runtime).

## Output

```
dist/
├── FinSight.exe   <-- the distributable app
├── .env           <-- email credentials (keep next to EXE)
└── users.db       <-- the database (created/copied at build time)
```

> **Important:** Keep `FinSight.exe`, `.env`, and `users.db` in the **same folder**. The app writes and reads the database from next to the EXE.

## Distribution

Share the entire `dist/` folder (or zip it) to end users. They only need to run `FinSight.exe` — no Python installation required.

## How the packaging works

- `main.py` is the PyInstaller entry point. When frozen, it `chdir`s to the EXE directory so all relative paths (like `users.db`) resolve correctly.
- The app launches windows by re-invoking the same EXE with a `--module <file.py>` argument (see `launcher.py`). `main.py` dispatches these to the correct window.
- `email_config.py` is frozen-aware and loads `.env` from the EXE directory.

## Rebuilding after code changes

Simply run `python build_exe.py` again — it cleans and rebuilds automatically.

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Email doesn't send | Ensure `.env` is next to `FinSight.exe` and contains valid `EMAIL` / `APP_PASSWORD`. |
| "No logged-in user found" | Ensure `users.db` is next to the EXE and contains registered users. |
| App doesn't start | Run `FinSight.exe` from Command Prompt to see any error output. |