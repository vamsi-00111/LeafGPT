
import logging
from pathlib import Path
from datetime import datetime
from functools import lru_cache


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Logs directory
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_logger():

    # Current timestamp for unique log filename
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    log_file = LOG_DIR / f"app_{timestamp}.log"

    # Create logger
    logger = logging.getLogger("PLANT_DISEASE_CLASSIFICATION")
    logger.setLevel(logging.DEBUG)

    logger.propagate = False

    # Prevent duplicate handlers
    if logger.handlers:
        return logger

    # Log format
    formatter = logging.Formatter(
        fmt=(
            "%(asctime)s | "
            "%(levelname)-8s | "
            "%(name)s | "
            "%(filename)s:%(lineno)d | "
            "%(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # File handler
    file_handler = logging.FileHandler(
        log_file,
        encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Attach handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


# Global logger
logger = get_logger()
