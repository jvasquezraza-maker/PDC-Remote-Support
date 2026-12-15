import logging
import sys
from pathlib import Path
from config import CONFIG_DIR


LOG_FILE = CONFIG_DIR / "pdc_remote_support.log"


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger("pdc_remote_support")
    logger.setLevel(level)
    logger.handlers.clear()

    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(fmt)
    logger.addHandler(console)

    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
        file_handler.setFormatter(fmt)
        logger.addHandler(file_handler)
    except OSError:
        pass

    return logger


LOGGER = setup_logging()