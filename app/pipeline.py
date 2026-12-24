from pathlib import Path
import sys

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from load_tickets import load_tickets


def main():
    summary = load_tickets()
    print("Loader summary:", summary)
    print("Hello! Python pipeline is running successfully.")


if __name__ == "__main__":
    main()