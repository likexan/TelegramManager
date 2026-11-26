
import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data"
SESSIONS_DIR = BASE_DIR / "sessions"
LOGS_DIR = DATA_DIR / "logs"

DATABASE_PATH = DATA_DIR / "manager.db"

APP_NAME = "Telegram Account Manager"
APP_VERSION = "1.0.0"

DEBUG = True

DATABASE_TIMEOUT = 30

TELEGRAM_API_ID = os.getenv("TELEGRAM_API_ID")
TELEGRAM_API_HASH = os.getenv("TELEGRAM_API_HASH")

MAX_CONCURRENT_TASKS = 10
TASK_TIMEOUT = 60

LOG_LEVEL = "INFO"
LOG_FILE = LOGS_DIR / "application.log"


def initialize_directories():
    directories = [
        DATA_DIR,
        SESSIONS_DIR,
        LOGS_DIR
    ]

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)

    # Ограничиваем доступ к папке с сессиями на macOS/Linux
    try:
        SESSIONS_DIR.chmod(0o700)
    except OSError:
        pass
