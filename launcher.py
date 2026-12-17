import os
import sys
import time
import secrets
import subprocess
import threading
import webbrowser
import urllib.request

from pathlib import Path

ROOT = Path(__file__).resolve().parent
APP = ROOT / "chainlit_app"

HOST = "127.0.0.1"
PORT = 8000

URL = f"http://{HOST}:{PORT}"

PASSWORD = secrets.token_urlsafe(12)

env = os.environ.copy()

env.update({
    "CHAINLIT_AUTH_SECRET": secrets.token_hex(32),
    "DUYGUAI_DEMO_PASSWORD": PASSWORD,
    "HF_HUB_OFFLINE": "1",
    "TRANSFORMERS_OFFLINE": "1",
    "HF_HUB_DISABLE_TELEMETRY": "1",
    "TOKENIZERS_PARALLELISM": "false",
    "PYTHONUTF8": "1"
})

print("=" * 60)
print("DUYGUAI V3.0")
print("Turkce Duygu Analizi ve Destekleyici Sohbet")
print("=" * 60)

print("\nAdres:", URL)
print("E-posta: demo@duyguai.com")
print("Sifre:", PASSWORD)

print("\nCalisma modu: Yerel CPU")
print("Akademik prototip - Genel kullanima acik degildir.")
print("Programi kapatmak icin CTRL+C kullanin.\n")

process = subprocess.Popen(
    [
        sys.executable,
        "-m",
        "chainlit",
        "run",
        "app.py",
        "--host", HOST,
        "--port", str(PORT),
        "--headless"
    ],
    cwd=str(APP),
    env=env
)

def open_browser():

    for _ in range(90):

        if process.poll() is not None:
            return

        try:

            with urllib.request.urlopen(
                URL,
                timeout=2
            ) as response:

                if response.status == 200:

                    webbrowser.open(URL)
                    return

        except Exception:
            time.sleep(1)

threading.Thread(
    target=open_browser,
    daemon=True
).start()

try:

    process.wait()

except KeyboardInterrupt:

    process.terminate()

    try:
        process.wait(timeout=15)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()

    print("\nDuyguAI kapatildi.")

sys.exit(process.returncode or 0)
