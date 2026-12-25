import argparse
import os
import time
from collections import deque
from pathlib import Path

from database.db_manager import (
    initialize_database,
    save_event,
    save_risk
)
from engine.live_monitor import parse_live_line
from engine.risk_predictor import calculate_risk
from alerts.alert_manager import process_event, process_risk


def follow_file(file_path):
    """
    Yield new lines as they are appended to a log file.
    Handles basic file truncation and replacement.
    """
    path = Path(file_path)

    while not path.exists():
        print(f"Waiting for log file: {path}")
        time.sleep(1)

    with path.open("r", encoding="utf-8", errors="replace") as file:
        file.seek(0, os.SEEK_END)
        current_inode = path.stat().st_ino

        while True:
            line = file.readline()

            if line:
                yield line
                continue

            time.sleep(0.5)

            try:
                stat = path.stat()

                # File was replaced or rotated.
                if stat.st_ino != current_inode:
                    file.close()
                    file = path.open(
                        "r",
                        encoding="utf-8",
                        errors="replace"
                    )
                    current_inode = stat.st_ino
                    continue

                # File was truncated.
                if stat.st_size < file.tell():
                    file.seek(0)

            except FileNotFoundError:
                time.sleep(1)


def run_collector(file_path):
    initialize_database()

    recent_errors = deque()
    last_risk_check = 0
    risk_interval = 10

    print("CrashLens live collector started.")
    print(f"Monitoring: {file_path}")
    print("Press Ctrl+C to stop.")

    try:
        for line in follow_file(file_path):
            event = parse_live_line(line)

            if event is None:
                continue

            save_event(event)
            process_event(event)

            print(
                f"[{event['level']}] "
                f"{event['service']}: {event['message']}"
            )

            if event["level"] in ("ERROR", "CRITICAL"):
                recent_errors.append(time.time())

            now = time.time()

            # Keep only errors from the last 60 seconds.
            while recent_errors and now - recent_errors[0] > 60:
                recent_errors.popleft()

            if now - last_risk_check >= risk_interval:
                risk = calculate_risk(
                    error_count=len(recent_errors)
                )

                save_risk(risk)

                print(
                    f"[RISK] {risk['level']} "
                    f"({risk['score']}/100)"
                )

                process_risk(risk)
                last_risk_check = now

    except KeyboardInterrupt:
        print("\nCollector stopped.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="CrashLens AI live log collector"
    )

    parser.add_argument(
        "--file",
        required=True,
        help="Path to the application log file"
    )

    args = parser.parse_args()
    run_collector(args.file)