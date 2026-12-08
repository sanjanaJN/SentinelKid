"""Single-command launcher for SentinelKid backend and frontend."""
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
BACKEND_DIR = ROOT / "backend"
FRONTEND_DIR = ROOT / "frontend"


def resolve_python() -> str:
    venv_win = ROOT / ".venv" / "Scripts" / "python.exe"
    venv_unix = ROOT / ".venv" / "bin" / "python"
    if venv_win.exists():
        return str(venv_win)
    if venv_unix.exists():
        return str(venv_unix)
    return sys.executable


def resolve_alembic() -> list[str]:
    venv_win = ROOT / ".venv" / "Scripts" / "alembic.exe"
    venv_unix = ROOT / ".venv" / "bin" / "alembic"
    if venv_win.exists():
        return [str(venv_win)]
    if venv_unix.exists():
        return [str(venv_unix)]
    return [resolve_python(), "-m", "alembic"]


def _free_stale_port(port: int) -> None:
    """Terminate stale Python/Node listeners already holding SentinelKid dev ports on Windows."""
    if os.name != "nt":
        return
    try:
        out = subprocess.check_output(["netstat", "-ano", "-p", "TCP"], text=True, stderr=subprocess.DEVNULL)
        pids: set[int] = set()
        for line in out.splitlines():
            parts = line.split()
            if len(parts) >= 5 and parts[3] == "LISTENING" and parts[1].endswith(f":{port}"):
                if parts[4].isdigit():
                    pids.add(int(parts[4]))
        for pid in pids:
            if pid <= 4 or pid == os.getpid():
                continue
            tl = subprocess.check_output(["tasklist", "/FI", f"PID eq {pid}", "/NH"], text=True, stderr=subprocess.DEVNULL).lower()
            if "python" in tl or "node" in tl:
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
                print(f"[SentinelKid] Cleared stale process PID {pid} on port {port}.")
    except Exception:
        pass


def main() -> None:
    py = resolve_python()
    alembic_cmd = resolve_alembic()
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm") or "npm"

    _free_stale_port(8000)
    for fe_port in (5173, 5174, 5175, 5176):
        _free_stale_port(fe_port)

    print("[SentinelKid] Applying database migrations...")
    subprocess.run([*alembic_cmd, "upgrade", "head"], cwd=str(BACKEND_DIR), check=True)

    print("[SentinelKid] Ensuring DEMO ACCOUNT seed exists...")
    subprocess.run([py, "-m", "app.core.seed"], cwd=str(BACKEND_DIR), check=True)

    print("[SentinelKid] Starting FastAPI backend on http://127.0.0.1:8000 ...")
    backend_proc = subprocess.Popen(
        [py, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000", "--reload"],
        cwd=str(BACKEND_DIR),
    )

    print("[SentinelKid] Starting React Vite frontend on http://127.0.0.1:5173 ...")
    frontend_proc = subprocess.Popen(
        [npm, "run", "dev"],
        cwd=str(FRONTEND_DIR),
    )

    print("\nSentinelKid is running:")
    print("  Frontend : http://127.0.0.1:5173")
    print("  Backend  : http://127.0.0.1:8000/docs")
    print("  Demo User: demo@sentinelkid.org / DemoUser!2026")
    print("Press Ctrl+C to stop both services.\n")

    def shutdown(*_args):
        print("\n[SentinelKid] Stopping services...")
        for proc in (frontend_proc, backend_proc):
            if proc.poll() is None:
                proc.terminate()
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, shutdown)

    while True:
        if backend_proc.poll() is not None or frontend_proc.poll() is not None:
            shutdown()
        time.sleep(1)


if __name__ == "__main__":
    main()
