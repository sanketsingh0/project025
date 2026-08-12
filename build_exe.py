"""Build FinSight as a Windows .exe with PyInstaller."""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
APP_NAME = "FinSight"


def main():
    try:
        import PyInstaller  # noqa
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

    env_file = os.path.join(ROOT, ".env")
    add_data = os.pathsep.join([env_file, "."]) if os.path.exists(env_file) else ""

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean",
        "--name", APP_NAME,
        "--windowed", "--onefile",
    ]
    if add_data:
        cmd += ["--add-data", add_data]
    cmd += [os.path.join(ROOT, "main.py")]

    print("Running:", " ".join(cmd))
    subprocess.check_call(cmd)

    out_dir = os.path.join(ROOT, "dist")
    if os.path.exists(env_file):
        shutil.copy2(env_file, os.path.join(out_dir, ".env"))
    db_file = os.path.join(ROOT, "users.db")
    if os.path.exists(db_file):
        shutil.copy2(db_file, os.path.join(out_dir, "users.db"))
    print("Done. Output:", os.path.join(out_dir, APP_NAME + ".exe"))


if __name__ == "__main__":
    main()