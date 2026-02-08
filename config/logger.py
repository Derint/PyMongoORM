import logging

from config.config import config

logging.root.setLevel(logging.WARNING)
logging.getLogger("asyncio").setLevel(logging.WARNING)
logging.getLogger("asyncio").setLevel(logging.WARNING)


import json, os
from logging.handlers import RotatingFileHandler
from colorama import Fore, Style, init


# Initialize colorama
init(autoreset=True)

# Default logger settings (fallback if no config is provided)
DEFAULT_LOG_FILE_SIZE = config.logging.file_size_mb
DEFAULT_BACKUP_COUNT = config.logging.backup_count

# Create a logs directory if it doesn't exist
log_dir = "logs"
if not os.path.exists(log_dir):
    os.makedirs(log_dir)


class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_record = {
            "time": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "module": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_record)


class ColorFormatter(logging.Formatter):
    COLORS = {
        "DEBUG": Fore.CYAN,
        "INFO": Fore.GREEN,
        "WARNING": Fore.YELLOW,
        "ERROR": Fore.RED,
        "CRITICAL": Fore.RED + Style.BRIGHT,
    }

    def format(self, record):
        log_color = self.COLORS.get(record.levelname, Fore.WHITE)
        log_message = super().format(record)
        return f"{log_color}{log_message}{Style.RESET_ALL}"


class JSONLineRotatingFileHandler(RotatingFileHandler):
    """
    Custom handler to write each log entry as a new JSON object on a new line.
    """

    def emit(self, record):
        try:
            log_entry = self.format(record)
            with open(self.baseFilename, "a", encoding="utf-8") as log_file:
                log_file.write(log_entry + "\n")
        except Exception:
            self.handleError(record)


def setup_rotating_file_handler(
    file_name,
    level=logging.DEBUG,
    json_format=False,
    log_file_size=None,
    backup_count=None,
):
    """
    Set up a rotating file handler for logs with JSON format, each entry on a new line.

    Args:
        file_name (str): Log file path.
        level (logging.Level): Log level.
        json_format (bool): Whether to use JSON formatter.
        log_file_size (int): Maximum size of the log file (defaults to 5 MB).
        backup_count (int): Number of backup files to keep.

    Returns:
        logging.Handler: Configured JSONLineRotatingFileHandler
    """
    file_handler = JSONLineRotatingFileHandler(
        file_name,
        maxBytes=log_file_size or DEFAULT_LOG_FILE_SIZE,
        backupCount=backup_count or DEFAULT_BACKUP_COUNT,
    )
    file_handler.setLevel(level)
    file_formatter = (
        JSONFormatter()
        if json_format
        else logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    )
    file_handler.setFormatter(file_formatter)
    return file_handler


def setup_console_handler(level=logging.DEBUG):
    """
    Set up a console handler for logs with color formatting.

    Args:
        level (logging.Level): Log level.

    Returns:
        logging.Handler: Configured StreamHandler for console.
    """
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_formatter = ColorFormatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    console_handler.setFormatter(console_formatter)
    return console_handler


def setup_general_logger(
    log_file_size=None,
    backup_count=None,
):
    """
    Setup advanced logging configuration for the entire app.

    Args:
        log_file_size (int): Maximum size of the log file (defaults to 5 MB).
        backup_count (int): Number of backup files to keep.
    """
    logger = logging.getLogger("App Log")

    logger.setLevel(logging.DEBUG)

    # Silence additional Quart and asyncio logs
    for logger_name in [
        "asyncio",
        "quart",
        "quart.app",
        "quart.serving",
        "quart.utils",
    ]:
        logging.getLogger(logger_name).setLevel(logging.WARNING)

    # Console handler (development)
    console_handler = setup_console_handler()
    logger.addHandler(console_handler)

    # File handler with rotation and JSON formatting
    file_handler = setup_rotating_file_handler(
        f"{log_dir}/logs.json",
        json_format=True,
        log_file_size=log_file_size,
        backup_count=backup_count,
    )
    logger.addHandler(file_handler)

    return logger


def get_logger(module_name, verbose=True, log_file_size=None, backup_count=None):
    """
    Get a logger specific to the module.

    Args:
        module_name (str): The name of the module for the logger.
        log_file_size (int): Maximum size of the log file (defaults to 5 MB).
        backup_count (int): Number of backup files to keep.

    Returns:
        logging.Logger: Configured logger for the module.
    """
    logger = logging.getLogger(module_name)
    logger.setLevel(logging.DEBUG)

    # Check if the logger already has handlers to avoid duplicates
    if not logger.hasHandlers():

        if verbose:
            # Console handler with color formatting
            console_handler = setup_console_handler()
            logger.addHandler(console_handler)

        # File handler for module-specific logs (in JSON format)
        file_handler = setup_rotating_file_handler(
            f"logs/{module_name}.json",
            json_format=True,
            log_file_size=log_file_size,
            backup_count=backup_count,
        )
        logger.addHandler(file_handler)

    return logger


# Initialize the general logger with fallback defaults
app_logger = setup_general_logger()
energy_load_survey_logger = get_logger("Energy Load surveys")


app_logger.info("Logger is set up correctly!")
