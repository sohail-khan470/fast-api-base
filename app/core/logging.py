import logging
import sys


def setup_logger(name: str = "app"):
    """
    Creates a logger that can be imported anywhere in the app
    """
    # Create logger
    logger = logging.getLogger(name)

    # Only add handlers if they don't exist yet (avoid duplicate logs)
    if not logger.handlers:
        logger.setLevel(logging.INFO)

        # Create formatter
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        # Optional: File handler
        # file_handler = logging.FileHandler('app.log')
        # file_handler.setFormatter(formatter)
        # logger.addHandler(file_handler)

    return logger


# Create a default logger instance
logger = setup_logger()
