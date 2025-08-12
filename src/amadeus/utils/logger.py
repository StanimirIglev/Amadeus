"""Logger module for logging to stdout and file."""

import datetime
import enum
import logging
from pathlib import Path
from typing import ClassVar


class LogLevel(enum.Enum):
    """Logging levels."""

    CRITICAL = logging.CRITICAL
    ERROR = logging.ERROR
    WARNING = logging.WARNING
    INFO = logging.INFO
    DEBUG = logging.DEBUG


LOGS_DIR: Path = Path("logs/")


# Log format
FMT: str = (
    "%(levelname)-8s | %(name)-28s | %(funcName)-34s:%(lineno)4d | %(message)-40s"
)


class CustomFormatter(logging.Formatter):
    """Custom colored formatter."""

    COLORS: ClassVar[dict[int, str]] = {
        logging.DEBUG: "\x1b[38;21m",
        logging.INFO: "\x1b[38;5;39m",
        logging.WARNING: "\x1b[38;5;226m",
        logging.ERROR: "\x1b[38;5;196m",
        logging.CRITICAL: "\x1b[30;1;41m",
    }
    RESET = "\x1b[0m"

    def __init__(self, fmt: str) -> None:  # noqa: D107
        super().__init__()
        self.fmt = fmt
        self.formatters = {
            level: logging.Formatter(color + fmt + self.RESET)
            for level, color in self.COLORS.items()
        }

    def format(self, record: logging.LogRecord) -> str:  # noqa: D102
        formatter = self.formatters.get(record.levelno, logging.Formatter(self.fmt))
        return formatter.format(record)


def get_logger(
    name: str,
    log_level: LogLevel = LogLevel.WARNING,
    fmt: str = FMT,
    *,
    to_stdout: bool = True,
    to_file: bool = False,
) -> logging.Logger:
    """Get a logger with the specified name.

    Args:
        name (str): Name of the logger.
        log_level (LogLevel): Logging level.
        fmt (str): Format for the log messages.
        to_stdout (bool): Whether to log to stdout. Default is True.
        to_file (bool): Whether to log to a file. Default is False.

    Returns:
        logging.Logger: Configured logger.
    """
    logger = logging.getLogger(name)
    logger.setLevel(log_level.value)

    if logger.hasHandlers():
        # NOTE: In this case a logger with the given name exists.
        # We clear handlers to avoid duplicate logging.
        # Alternatively, we could directly return the existing logger,
        # but this would not allow changes to the logging level and handlers.
        logger.handlers.clear()

    if to_stdout:
        # Create stdout handler for logging to the console
        stdout_handler = logging.StreamHandler()
        stdout_handler.setLevel(log_level.value)
        stdout_handler.setFormatter(CustomFormatter(fmt))
        logger.addHandler(stdout_handler)

    if to_file:
        # Create file handler for logging to a file
        # Ensure the logs directory exists
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        today = datetime.datetime.now(tz=datetime.UTC).date()
        file_handler = logging.FileHandler(
            f"{LOGS_DIR}/{today}.log",
        )
        file_handler.setLevel(log_level.value)
        file_handler.setFormatter(
            logging.Formatter("%(asctime)s | " + fmt, datefmt="%H:%M:%S"),
        )
        logger.addHandler(file_handler)

    return logger
