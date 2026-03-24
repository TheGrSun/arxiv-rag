#!/usr/bin/env python3
"""一键启动脚本：后端 + CLI"""
import sys
import os
import subprocess
import time
import urllib.request
from pathlib import Path

def main():
    ROOT = Path(__file__).parent
    BACKEND = ROOT / "backend"
    VENV = BACKEND / "venv"
    PYTHON = VENV / "Scripts" / "python.exe"
    ENV_FILE = BACKEND / ".env"

    print("=" * 60)
    print("  ArXiv RAG - Starting")
    print("=" * 60)

    # Pre-flight checks
    if not PYTHON.exists():
        print("\n[ERROR] venv not found. Run: python setup.py")
        input("Press Enter to exit...")
        sys.exit(1)

    if not ENV_FILE.exists():
        print("\n[ERROR] backend/.env not found. Run: python setup.py")
        input("Press Enter to exit...")
        sys.exit(1)

    content = ENV_FILE.read_text(encoding="utf-8", errors="ignore")
    if "SILICONFLOW_API_KEY=sk-" not in content:
        print("\n[WARNING] SILICONFLOW_API_KEY may not be set in backend/.env")
        input("Press Enter to continue anyway...")

    # Start backend
    print("\n[1/2] Starting backend service (new window)...")
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"

    subprocess.Popen(
        [str(PYTHON), "-m", "uvicorn", "api.main:app",
         "--host", "127.0.0.1", "--port", "8001", "--reload"],
        cwd=str(BACKEND),
        env=env,
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )

    # Wait for backend
    print("[2/2] Waiting for backend", end="", flush=True)
    for _ in range(30):
        time.sleep(2)
        try:
            urllib.request.urlopen("http://127.0.0.1:8001/", timeout=2)
            print("\n       Backend ready!")
            break
        except Exception:
            print(".", end="", flush=True)
    else:
        print("\n[ERROR] Backend timed out. Check the backend window for errors.")
        input("Press Enter to exit...")
        sys.exit(1)

    # Start CLI
    print("\n" + "=" * 60)
    print("  Launching CLI...  Type 'help' to see commands")
    print("=" * 60 + "\n")

    env2 = os.environ.copy()
    env2["PYTHONUTF8"] = "1"
    subprocess.run([str(PYTHON), str(ROOT / "cli.py")], env=env2)

    print("\n  CLI exited. Close the backend window to stop the service.")
    input("Press Enter to exit...")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[FATAL ERROR] {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")
        sys.exit(1)
