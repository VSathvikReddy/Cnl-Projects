import re
from googleapiclient.discovery import build
from datetime import datetime
from .auth import SPREADSHEET_ID, SHEET_RANGE
from config import GREEN, YELLOW, RED, RESET


def parse_ts(ts):
    # Google Forms format
    return datetime.strptime(ts, "%m/%d/%Y %H:%M:%S")

def extract_drive_file_id(link: str) -> str | None:
    if not link:
        return None

    patterns = [
        r"/d/([a-zA-Z0-9_-]+)",        # /d/<id>/
        r"id=([a-zA-Z0-9_-]+)",        # id=<id>
        r"open\?id=([a-zA-Z0-9_-]+)"   # open?id=<id>
    ]

    for pattern in patterns:
        match = re.search(pattern, link)
        if match:
            return match.group(1)

    return None

def get_new_submissions(creds, last_run):
    print("Fetching new submissions from Google Sheets...")
    service = build("sheets", "v4", credentials=creds)
    sheet = service.spreadsheets()

    rows = sheet.values().get(
        spreadsheetId=SPREADSHEET_ID,
        range=SHEET_RANGE
    ).execute().get("values", [])

    header, data = rows[0], rows[1:]

    new_entries = []

    for row in data:
        if len(row) < 3:
            continue

        ts = parse_ts(row[0])
        team = row[1]
        link = row[2]

        if ts > last_run:
            print(f"Raw link from sheet: {YELLOW}{repr(link)}{RESET}")
            file_id = extract_drive_file_id(link)
            if not file_id:
                print(f"Skipping invalid or empty link: {RED} {link} {RESET}")
                continue
            new_entries.append((ts, team, file_id))
    print(f"{GREEN}Found {len(new_entries)} new submissions.{RESET}")
    return sorted(new_entries)
