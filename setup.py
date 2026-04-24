#!/usr/bin/env python3
"""一键安装依赖脚本"""
import sys
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent
BACKEND = ROOT / "backend"
VENV = BACKEND / "venv"
PYTHON = VENV / "Scripts" / "python.exe"
REQUIREMENTS = BACKEND / "requirements.txt"
ENV_FILE = BACKEND / ".env"
ENV_EXAMPLE = BACKEND / ".env.example"

REQUIREMENTS_CONTENT = """\
langchain>=0.2.0
langchain-community>=0.2.0
langchain-openai>=0.1.0
langgraph>=0.2.0
fastapi>=0.110.0
uvicorn[standard]>=0.29.0
chromadb>=0.5.0
arxiv>=2.1.0
pymupdf>=1.24.0
pydantic>=2.7.0
pydantic-settings>=2.2.0
python-dotenv>=1.0.0
httpx>=0.27.0
tenacity>=8.2.0
python-multipart>=0.0.9
sse-starlette>=2.1.0
"""

def run(cmd, **kwargs):
    result = subprocess.run(cmd, **kwargs)
    if result.returncode != 0:
        print(f"[ERROR] Command failed: {' '.join(str(c) for c in cmd)}")
        sys.exit(1)

def main():
    print("=" * 60)
    print("  ArXiv RAG - Setup")
    print("=" * 60)

    # 1. Check Python
    print("\n[1/4] Checking Python...")
    print(f"       Python {sys.version.split()[0]} found")

    # 2. Create venv
    print("\n[2/4] Creating virtual environment...")
    if VENV.exists():
        # Verify venv is functional (may be broken if copied from another machine)
        test = subprocess.run(
            [str(PYTHON), "-c", "import sys; print(sys.executable)"],
            capture_output=True, text=True
        )
        if test.returncode != 0:
            print("       Existing venv is broken (wrong path). Recreating...")
            import shutil
            shutil.rmtree(str(VENV))
            run([sys.executable, "-m", "venv", str(VENV)])
            print("       venv recreated")
        else:
            print("       venv already exists, skipping")
    else:
        run([sys.executable, "-m", "venv", str(VENV)])
        print("       venv created")

    # 3. Install dependencies
    print("\n[3/4] Installing dependencies (first time: 3-5 min)...")

    # Remove stale editable-install .pth files (cause GBK decode errors on Chinese paths)
    site_packages = VENV / "Lib" / "site-packages"
    for pth in list(site_packages.glob("*.pth")) + list(site_packages.glob("__editable__*")):
        try:
            pth.unlink()
            print(f"       Removed stale file: {pth.name}")
        except Exception:
            pass

    if not REQUIREMENTS.exists():
        REQUIREMENTS.write_text(REQUIREMENTS_CONTENT, encoding="utf-8")
        print("       Generated requirements.txt")

    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    # Use "python -m pip" instead of pip.exe to avoid hardcoded path issues
    run([str(PYTHON), "-m", "pip", "install", "-r", str(REQUIREMENTS)], env=env)
    print("       Dependencies installed")

    # 4. Create dirs and check .env
    print("\n[4/4] Initializing directories and config...")
    (BACKEND / "data" / "chroma_db").mkdir(parents=True, exist_ok=True)
    (BACKEND / "papers").mkdir(exist_ok=True)
    print("       Data directories ready")

    if not ENV_FILE.exists():
        if ENV_EXAMPLE.exists():
            import shutil
            shutil.copy(ENV_EXAMPLE, ENV_FILE)
            print("       Generated backend/.env from .env.example")
        print("\n  [REQUIRED] Edit backend/.env and set your API key:")
        print("             SILICONFLOW_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx")
    else:
        content = ENV_FILE.read_text(encoding="utf-8", errors="ignore")
        if "SILICONFLOW_API_KEY=sk-" in content:
            print("       backend/.env OK")
        else:
            print("\n  [WARNING] SILICONFLOW_API_KEY may not be set in backend/.env")

    print("\n" + "=" * 60)
    print("  Setup complete! Run: python start.py")
    print("=" * 60)
    input("\nPress Enter to exit...")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[FATAL ERROR] {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")
        sys.exit(1)
