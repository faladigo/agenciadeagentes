import subprocess
import sys
import time
import webbrowser
from pathlib import Path

# Port and path settings
DASHBOARD_PORT = 8765
OFFICE_PORT = 3008

# Smart BASE_DIR config (works both as script and .EXE)
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

# Integrity check
if not (BASE_DIR / "visual-dashboard").exists():
    if (BASE_DIR.parent / "visual-dashboard").exists():
        BASE_DIR = BASE_DIR.parent


def kill_process_on_port(port):
    """Try to terminate any process listening on the given port (Windows)."""
    try:
        cmd = f"netstat -ano | findstr :{port}"
        output = subprocess.check_output(cmd, shell=True).decode()
        for line in output.strip().split("\n"):
            if "LISTENING" in line:
                pid = line.strip().split()[-1]
                subprocess.run(
                    ["taskkill", "/F", "/PID", pid],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
    except Exception:
        pass


def start_services():
    print("Starting read-only agent monitor...")

    CREATE_NO_WINDOW = 0x08000000

    # Clean only visualization ports; do not touch OpenClaw gateway port.
    for port in [DASHBOARD_PORT, OFFICE_PORT]:
        kill_process_on_port(port)

    print("Starting 2D office view...")
    subprocess.Popen(
        ["python", "-m", "http.server", str(OFFICE_PORT), "--directory", "agent-office"],
        creationflags=CREATE_NO_WINDOW,
        cwd=str(BASE_DIR),
    )

    print("Starting monitor API/dashboard...")
    dashboard_script = BASE_DIR / "visual-dashboard" / "server.py"
    subprocess.Popen(
        ["python", str(dashboard_script)],
        creationflags=CREATE_NO_WINDOW,
        cwd=str(BASE_DIR / "visual-dashboard"),
    )

    time.sleep(3)
    webbrowser.open(f"http://localhost:{DASHBOARD_PORT}")
    print("Monitor ready. OpenClaw execution remains separate.")


if __name__ == "__main__":
    start_services()
