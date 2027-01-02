
from pathlib import Path
import subprocess
import sys

PROJECT_DIR = Path(__file__).resolve().parent.parent
APP_DIR = Path(__file__).resolve().parent


def run_step(script_name):
    script_path = APP_DIR / script_name
    print(f"\nRunning {script_name}...", flush=True)

    subprocess.run(
        [sys.executable, str(script_path)],
        cwd=str(PROJECT_DIR),
        check=True
    )

    print(f"Completed {script_name}", flush=True)


def main():
    print("Starting CivicPulse pipeline...", flush=True)

    # Loader and validation database
    run_step("loader.py")
    run_step("checks.py")

    # Warehouse database
    run_step("load_tickets.py")
    run_step("build_warehouse.py")

    # Measures from Loader and Checks database
    run_step("measures.py")

    print("\nCivicPulse pipeline completed successfully!", flush=True)


if __name__ == "__main__":
    main()
