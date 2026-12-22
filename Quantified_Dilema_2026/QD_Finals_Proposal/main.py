import json
import os
from datetime import datetime

from config import SUBMISSIONS_DIR, STATE_FILE, BLUE, RESET
from Downloader.auth import get_credentials
from Downloader.sheets import get_new_submissions
from Downloader.drive import download


def load_last_run():
    print("Loading last run timestamp...")
    if not os.path.exists(STATE_FILE):
        return datetime.min
    with open(STATE_FILE) as f:
        return datetime.fromisoformat(json.load(f)["last_run"])


def save_last_run(ts):
    with open(STATE_FILE, "w") as f:
        json.dump({"last_run": ts.isoformat()}, f)


def main():
    creds = get_credentials()
    last_run = load_last_run()

    new_subs = get_new_submissions(creds, last_run)

    if not new_subs:
        return

    latest_ts = last_run

    for ts, team, file_id in new_subs:
        path = os.path.join(SUBMISSIONS_DIR, team, "strategy.py")
        print(f"{BLUE}[NEW] {team} @ {ts}{RESET}")
        download(creds, file_id, path)
        latest_ts = max(latest_ts, ts)

    save_last_run(latest_ts)


if __name__ == "__main__":
    main()
