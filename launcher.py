"""
Frozen-aware process launcher for FinSight.

In development the app launches each window by running a separate
Python script via subprocess (e.g. `python login.py`). When packaged
with PyInstaller into a single EXE, there is no separate Python
interpreter available, so instead we re-invoke the same EXE with a
`--module` argument and let the bundled `main.py` dispatcher run the
requested window.

This module provides a single `launch()` helper that works in both
modes, so the rest of the application code does not need to know
whether it is running from source or from a frozen build.
"""

import os
import subprocess
import sys


def launch(module: str, *args) -> None:
    """Launch another window/module of the application.

    Parameters
    ----------
    module : str
        The name of the Python module to run, e.g. "login.py" or
        "dashboard.py".
    *args
        Extra command-line arguments passed to the target module
        (e.g. user email, name, etc.).
    """
    args = [str(a) for a in args]

    if getattr(sys, "frozen", False):
        # Frozen build: re-invoke the EXE with a --module flag.
        cmd = [sys.executable, "--module", module] + args
    else:
        # Development: run the Python script directly.
        cmd = [sys.executable, module] + args
        # Make sure the script's directory is on the path so the
        # child process can import sibling modules.
        here = os.path.dirname(os.path.abspath(__file__))
        if here not in sys.path:
            sys.path.insert(0, here)

    subprocess.Popen(cmd)