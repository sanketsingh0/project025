"""
FinSight - Frozen-aware entry point.

When the app is packaged with PyInstaller into a single EXE, each
window is launched by re-invoking the EXE with a `--module` argument.
This dispatcher reads that argument and runs (executes) the requested
window module in-process.

In development this file is not needed; the .py files are launched
directly. It only becomes active in a frozen build.
"""

import os
import runpy
import sys


def main() -> None:
    # In a frozen build, make the EXE's directory the working directory
    # so all relative paths (e.g. sqlite3.connect("users.db")) resolve
    # next to the EXE where the DB lives.
    if getattr(sys, "frozen", False):
        exe_dir = os.path.dirname(os.path.abspath(sys.executable))
        os.chdir(exe_dir)
        if exe_dir not in sys.path:
            sys.path.insert(0, exe_dir)

    # Look for a --module argument:  FinSight.exe --module login.py
    if len(sys.argv) >= 3 and sys.argv[1] == "--module":
        module_name = sys.argv[2]

        # Strip the leading "--module login.py" arguments so the
        # target module sees only its own arguments at sys.argv[0..].
        # We keep the target module name as argv[0] so modules that
        # read sys.argv (e.g. sys.argv[1]) still work exactly as in
        # development.
        module_args = [module_name] + sys.argv[3:]
        sys.argv = module_args

        # Locate and run the requested module.
        here = os.path.dirname(os.path.abspath(__file__))
        target = os.path.join(here, module_name)
        if not os.path.exists(target):
            # Fall back to a plain module name (e.g. "dashboard")
            target = os.path.join(here, module_name if module_name.endswith(".py") else module_name + ".py")

        runpy.run_path(target, run_name="__main__")
        return

    # No --module flag: launch the login window (default entry point).
    here = os.path.dirname(os.path.abspath(__file__))
    runpy.run_path(os.path.join(here, "login.py"), run_name="__main__")


if __name__ == "__main__":
    main()