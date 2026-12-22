import os
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from config import BLUE, RESET


def download(creds, file_id, path):
    print(f"{BLUE}Downloading file ID {file_id} to {path}...{RESET}")
    service = build("drive", "v3", credentials=creds)
    request = service.files().get_media(fileId=file_id)

    os.makedirs(os.path.dirname(path), exist_ok=True)

    with open(path, "wb") as f:
        downloader = MediaIoBaseDownload(f, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
