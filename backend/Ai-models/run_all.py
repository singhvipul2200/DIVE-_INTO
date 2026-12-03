
import subprocess
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

models = [
    {
        "name": "Lead Generation",
        "folder": "Lead Generation",
        "module": "api:app",
        "port": 8000,
    },
    {
        "name": "Lead Scoring",
        "folder": "Lead Scoring",
        "module": "api:app",
        "port": 8001,
    },
    {
        "name": "Conversation & Followup Final Model",
        "folder": "Conversation & Followup Final Model",
        "module": "main:app",
        "port": 8002,
    },
    {
            "name": "Conversion Rate Final",
            "folder": "Conversion Rate Final",
            "module": "main:app",
            "port": 8003,
        },
]

processes = []

try:
    for model in models:
        model_dir = BASE_DIR / model["folder"]

        if not model_dir.exists():
            print(f"Folder not found: {model_dir}")
            continue

        print(f"Starting {model['name']}...")

        process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                model["module"],
                "--host",
                "127.0.0.1",
                "--port",
                str(model["port"]),
            ],
            cwd=str(model_dir),
        )

        processes.append((model["name"], process))

    print("\nAll model processes launched.")

    while True:
        for name, process in processes:
            if process.poll() is not None:
                print(
                    f"WARNING: {name} stopped "
                    f"with exit code {process.returncode}"
                )

        time.sleep(2)

except KeyboardInterrupt:
    print("\nStopping all AI models...")

finally:
    for name, process in processes:
        if process.poll() is None:
            process.terminate()

    for name, process in processes:
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()

    print("All AI models stopped.")