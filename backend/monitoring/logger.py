
import logging

from config import LOG_LEVEL, LOG_FILE, initialize_directories


class ApplicationLogger:

    def __init__(self, name="TelegramManager"):
        initialize_directories()

        self.logger = logging.getLogger(name)

        if not self.logger.handlers:
            self.logger.setLevel(
                getattr(logging, LOG_LEVEL.upper(), logging.INFO)
            )

            formatter = logging.Formatter(
                "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
            )

            file_handler = logging.FileHandler(
                LOG_FILE,
                encoding="utf-8"
            )
            file_handler.setFormatter(formatter)

            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)

            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)

            self.logger.propagate = False

    def info(self, message, *args):
        self.logger.info(message, *args)

    def warning(self, message, *args):
        self.logger.warning(message, *args)

    def error(self, message, *args):
        self.logger.error(message, *args)

    def exception(self, message, *args):
        self.logger.exception(message, *args)

    def debug(self, message, *args):
        self.logger.debug(message, *args)


app_logger = ApplicationLogger()
