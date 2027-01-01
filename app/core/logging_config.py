import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def configure_logging(level: str) -> None:

    log_directory = Path("logs")
    log_directory.mkdir(parents=True, exist_ok=True)

    log_file = log_directory / "smart-grocery-ai-assistant.log"

    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")

    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Avoid duplicate handlers during reloads
    if not any(
        isinstance(handler, RotatingFileHandler) for handler in root_logger.handlers
    ):
        file_handler = RotatingFileHandler(
            log_file, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
        )

        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)

    if not any(
        type(handler) is logging.StreamHandler for handler in root_logger.handlers
    ):
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)
