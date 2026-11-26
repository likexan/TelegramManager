
import logging

from config import (
    APP_NAME,
    APP_VERSION,
    LOG_LEVEL,
    LOG_FILE,
    initialize_directories
)

from backend.database.migrations import initialize_database


class Application:

    def __init__(self):
        self.name = APP_NAME
        self.version = APP_VERSION
        self.logger = None
        self.is_running = False

        self._setup()

    def _setup(self):
        initialize_directories()
        self._setup_logging()
        initialize_database()

        self.logger.info("%s v%s", self.name, self.version)
        self.logger.info("Приложение инициализировано")

    def _setup_logging(self):
        logging.basicConfig(
            level=getattr(
                logging,
                LOG_LEVEL.upper(),
                logging.INFO
            ),
            format=(
                "%(asctime)s | "
                "%(levelname)s | "
                "%(name)s | "
                "%(message)s"
            ),
            handlers=[
                logging.FileHandler(LOG_FILE, encoding="utf-8"),
                logging.StreamHandler()
            ],
            force=True
        )

        self.logger = logging.getLogger("TelegramManager")

    def start(self):
        if self.is_running:
            return

        self.is_running = True
        self.logger.info("Приложение запущено")

    async def shutdown(self):
        self.logger.info("Завершение работы приложения")

        try:
            from backend.tasks.scheduler import task_scheduler
            from backend.telegram.connection_manager import connection_manager

            await task_scheduler.stop()
            await connection_manager.disconnect_all()

        except Exception:
            self.logger.exception("Ошибка при завершении работы")

        self.is_running = False
        self.logger.info("Приложение остановлено")


application = Application()
