# Local folder to save downloaded files
SUBMISSIONS_DIR = "Submissions"
SANDBOX_DIR = "Sandbox"
DOWNLOADER_DIR = "Downloader"
MARKET_DIR = "Market"
DATA_DIR = "Data"

IMAGE_NAME = "python-sandbox"
CONTAINER_NAME = "python-worker"

STATE_FILE = f"{DOWNLOADER_DIR}/last_run.json"

TIME_LIMIT = 2  # Max execution time per submission (seconds)
COMODITIES = ["Stock1"]

RED = '\033[91m'
GREEN = '\033[92m'
CYAN = '\033[96m'
BLUE = '\033[94m'
BOLD = '\033[1m'
YELLOW = '\033[93m'
UNDERLINE = '\033[4m'
RESET = '\033[0m'

if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python config.py KEY", file=sys.stderr)
        sys.exit(1)

    key = sys.argv[1]
    print(globals()[key])
