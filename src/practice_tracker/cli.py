import argparse
import subprocess
from enum import Enum
from pathlib import Path

from .database import initialize_database, create_session

class VALID_FOCUSES(Enum):
    WAVING = "Waving"
    POPPING = "Popping"
    ANIMATION = "Animation"
    BOOGALOO = "Boogaloo"
    TUTTING = "Tutting"
    MUSICALITY = "Musicality"
    FREESTYLE = "Freestyle"    

def main():
    parser = argparse.ArgumentParser(description="Track your practice.")
    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # Log Subcommand
    log_parser = subparsers.add_parser("log", help="log a new practice session")

    log_parser.add_argument(
        "--minutes", "-m",
        help="minutes spent practicing",
        type=int,
        required=True
    )

    log_parser.add_argument(
        "--focus", "-f",
        help="specific focus for practice session",
        type=str.title,
        choices=[focus.value for focus in VALID_FOCUSES],
        required=True
    )

    # start Subcommand
    start_parser = subparsers.add_parser("start", help="view diagnostics and analytics dashboard")

    args = parser.parse_args()

    initialize_database()

    if args.command == "log":
        create_session(args.minutes, args.focus)
        print(f"You practiced {args.focus} for {args.minutes} minutes!")

    elif args.command == "start":
        dashboard_path = Path(__file__).with_name("dashboard.py")

        if dashboard_path.exists():
            print("Launching the practice tracker dashboard...")
            subprocess.run(["streamlit", "run", str(dashboard_path)])
        else:
            print("Please ensure 'dashboard.py' exists in the same directory.")

if __name__ == "__main__":
    main()
