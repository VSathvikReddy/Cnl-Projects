from config import DOWNLOADER_DIR, GREEN, CYAN, RESET

SCOPES = [
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/spreadsheets.readonly"
]
DRIVE_FOLDER_ID = "1vDBv4nuT_tQ2YwXYccwNkO92yCoY4-jU6a-_OAeGGZcfomIBX8QimoN4-6MJgDE0T5AyQ99m"
SPREADSHEET_ID = "1y-QiXaZwooAL_T73OILACSXSgVQFFDRgOHnVPeudJg8"
SHEET_RANGE = "Form Responses 1!A:C"

CREDS_FILE = f"{DOWNLOADER_DIR}/credentials.json"
TOKEN_PICKLE = f"{DOWNLOADER_DIR}/token.pickle"


import warnings
warnings.filterwarnings(
    "ignore",
    category=FutureWarning,
    module="google"
)

from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import pickle
import os




def get_credentials():

    creds = None
    print(f"Loading credentials...")
    if os.path.exists(TOKEN_PICKLE):
        print(f"{GREEN}Found existing token.pickle, loading...{RESET}")
        with open(TOKEN_PICKLE, "rb") as f:
            creds = pickle.load(f)

    if not creds or not creds.valid:
        print(f"{CYAN}Refreshing or obtaining new credentials...{RESET}")
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDS_FILE, SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open(TOKEN_PICKLE, "wb") as f:
            pickle.dump(creds, f)
    print(f"{GREEN}Credentials ready.{RESET}")

    return creds
