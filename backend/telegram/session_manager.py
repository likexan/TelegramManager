
from pathlib import Path

from config import SESSIONS_DIR


class SessionManager:

    def __init__(self):
        self.sessions_dir = SESSIONS_DIR
        self.sessions_dir.mkdir(parents=True, exist_ok=True)

    def get_session_path(self, account_id):
        """Получение пути к сессии аккаунта."""

        if not isinstance(account_id, int) or account_id <= 0:
            raise ValueError("Некорректный ID аккаунта")

        return self.sessions_dir / f"account_{account_id}"

    def session_exists(self, account_id):
        path = self.get_session_path(account_id)

        return Path(str(path) + ".session").exists()

    def delete_session(self, account_id):
        path = Path(str(self.get_session_path(account_id)) + ".session")

        if path.exists():
            path.unlink()

            return True

        return False


session_manager = SessionManager()
