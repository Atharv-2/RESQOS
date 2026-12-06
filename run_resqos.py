
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = PROJECT_DIR / "frontend"

backend = subprocess.Popen(
    [
        sys.executable, "-m", "uvicorn",
        "main:app", "--reload"
    ],
    cwd=PROJECT_DIR
)

frontend = subprocess.Popen(
    [
        sys.executable, "-m", "http.server", "5500"
    ],
    cwd=FRONTEND_DIR
)

time.sleep(3)

print("Dashboard: http://localhost:5500/dashboard.html")
webbrowser.open("http://localhost:5500/dashboard.html")

try:
    while True:
        time.sleep(1)

        if backend.poll() is not None or frontend.poll() is not None:
            print("A server has stopped.")
            break

except KeyboardInterrupt:
    print("\nStopping RESQOS...")

finally:
    backend.terminate()
    frontend.terminate()
    print("RESQOS stopped.")
