from pathlib import Path
import logging


PROJECT_ROOT = Path(__file__).resolve().parents[2]

LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "application.log"


def setup_logging() -> None:
    """
    Configure application logging.

    Logs are saved in:

        logs/application.log
    """

    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    log_file_path = LOG_FILE.resolve()

    for handler in root_logger.handlers:
        if isinstance(handler, logging.FileHandler):
            existing_file = Path(handler.baseFilename).resolve()

            if existing_file == log_file_path:
                return

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    file_handler = logging.FileHandler(
        LOG_FILE,
        mode="a",
        encoding="utf-8",
    )

    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    root_logger.addHandler(file_handler)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
