"""
Centralized path resolution for the FinSight application.
Works both in development (running .py files) and in
PyInstaller frozen builds (running from the EXE).
"""

import os
import sys

def app_dir() -> str:
    """Return the directory where the application lives.

    - In a PyInstaller frozen build: the directory containing the EXE.
    - In development: the directory containing this file.
    """
    if getattr(sys, "frozen", False):
        # sys.executable points to the EXE in frozen builds
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def database_path() -> str:
    """Return the absolute path to users.db.

    In a frozen (packaged) build the DB is stored next to the EXE so
    users' data persists and is not lost when the app updates.
    """
    # First check next to the application (works in dev and packaged)
    candidate = os.path.join(app_dir(), "users.db")
    if os.path.exists(candidate):
        return candidate

    # Fallback: alongside the running script's folder (e.g. PyInstaller temp _MEIPASS)
    base = os.path.dirname(os.path.abspath(__file__))
    fallback = os.path.join(base, "users.db")
    return fallback if os.path.exists(fallback) else candidate


def resource_path(relative: str) -> str:
    """Resolve a bundled resource path.

    In a frozen build uses the PyInstaller _MEIPASS temp folder for
    bundled data files; in development uses the script directory.
    """
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relative)