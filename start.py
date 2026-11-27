#!/usr/bin/env python3
"""
Cross-platform self-contained launcher for ModelForge FastAPI apps.
Uses Python standard library only (no .bat execution required on Windows).
- Creates an isolated .venv virtual environment
- Installs requirements.txt only when its SHA-256 hash changes (.deps_installed)
- Starts Uvicorn on http://127.0.0.1:8000 and opens http://localhost:8000 automatically
"""

import hashlib
import os
import subprocess
import sys
import threading
import time
import urllib.request
import venv
import webbrowser

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
VENV_DIR = os.path.join(ROOT_DIR, ".venv")
REQUIREMENTS_FILE = os.path.join(ROOT_DIR, "requirements.txt")
MARKER_FILE = os.path.join(ROOT_DIR, ".deps_installed")
HOST = "127.0.0.1"
PORT = 8000
APP_URL = f"http://localhost:{PORT}"
HEALTH_URL = f"http://{HOST}:{PORT}/health"


def get_venv_python() -> str:
    if os.name == "nt":
        return os.path.join(VENV_DIR, "Scripts", "python.exe")
    return os.path.join(VENV_DIR, "bin", "python")


def compute_requirements_hash() -> str:
    hasher = hashlib.sha256()
    hasher.update(f"py-{sys.version_info.major}.{sys.version_info.minor}\n".encode("utf-8"))
    if os.path.exists(REQUIREMENTS_FILE):
        with open(REQUIREMENTS_FILE, "rb") as f:
            hasher.update(f.read())
    return hasher.hexdigest()


def ensure_venv() -> str:
    venv_python = get_venv_python()
    if not os.path.exists(venv_python):
        print("[INFO] Creating isolated virtual environment in .venv ...")
        builder = venv.EnvBuilder(with_pip=True)
        builder.create(VENV_DIR)
        if not os.path.exists(venv_python):
            raise RuntimeError(f"Virtual environment python not found at {venv_python}")
    return venv_python


def ensure_dependencies(venv_python: str) -> None:
    if not os.path.exists(REQUIREMENTS_FILE):
        print("[WARN] requirements.txt not found; skipping dependency installation.")
        return

    current_hash = compute_requirements_hash()
    cached_hash = ""
    if os.path.exists(MARKER_FILE):
        try:
            with open(MARKER_FILE, "r", encoding="utf-8") as f:
                cached_hash = f.read().strip()
        except OSError:
            cached_hash = ""

    if cached_hash == current_hash:
        print("[INFO] Dependencies already up to date (cached via .deps_installed).")
        return

    print("[INFO] Installing dependencies from requirements.txt ...")
    subprocess.run(
        [venv_python, "-m", "pip", "install", "--upgrade", "pip"],
        cwd=ROOT_DIR,
        check=False,
    )
    subprocess.run(
        [venv_python, "-m", "pip", "install", "-r", REQUIREMENTS_FILE],
        cwd=ROOT_DIR,
        check=True,
    )
    with open(MARKER_FILE, "w", encoding="utf-8") as f:
        f.write(current_hash + "\n")
    print("[INFO] Dependencies installed and cached in .deps_installed.")


def open_browser_when_ready(proc: subprocess.Popen) -> None:
    deadline = time.time() + 20.0
    while time.time() < deadline:
        if proc.poll() is not None:
            return
        try:
            with urllib.request.urlopen(HEALTH_URL, timeout=1.0) as resp:
                if resp.status == 200:
                    webbrowser.open(APP_URL)
                    return
        except Exception:
            time.sleep(0.4)
    if proc.poll() is None:
        webbrowser.open(APP_URL)


def main() -> int:
    print("========================================================")
    print("  Launching Multi-Page ML Application via FastAPI")
    print("========================================================")

    if sys.version_info < (3, 9):
        print("[ERROR] Python 3.9+ is required. Please upgrade Python from https://www.python.org/")
        return 1

    try:
        venv_python = ensure_venv()
        ensure_dependencies(venv_python)
    except subprocess.CalledProcessError as exc:
        print(f"[ERROR] Failed while installing dependencies (exit code {exc.returncode}).")
        return exc.returncode or 1
    except Exception as exc:
        print(f"[ERROR] Environment setup failed: {exc}")
        return 1

    print("========================================================")
    print(f"  Multi-Page App : {APP_URL}")
    print(f"  API Swagger    : {APP_URL}/docs")
    print("  Press Ctrl+C to stop the server.")
    print("========================================================")

    cmd = [
        venv_python,
        "-m",
        "uvicorn",
        "app:app",
        "--host",
        HOST,
        "--port",
        str(PORT),
    ]
    proc = subprocess.Popen(cmd, cwd=ROOT_DIR)
    threading.Thread(target=open_browser_when_ready, args=(proc,), daemon=True).start()

    try:
        return proc.wait()
    except KeyboardInterrupt:
        print("\n[INFO] Shutting down server...")
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        return 0


if __name__ == "__main__":
    sys.exit(main())
