import logging
import sys
from logging.handlers import RotatingFileHandler
from datetime import datetime
from backend.core.config import settings

# Active queue to store logs for WebSocket broadcasting
class WebSocketLogHandler(logging.Handler):
    def __init__(self):
        super().__init__()
        self.listeners = []

    def add_listener(self, callback):
        self.listeners.append(callback)

    def remove_listener(self, callback):
        if callback in self.listeners:
            self.listeners.remove(callback)

    def emit(self, record):
        try:
            log_entry = self.format(record)
            for listener in self.listeners:
                try:
                    listener(log_entry)
                except Exception:
                    pass
        except Exception:
            self.handleError(record)

ws_log_handler = WebSocketLogHandler()

def setup_logger():
    logger = logging.getLogger("friday")
    logger.setLevel(settings.log_level)
    
    # Avoid duplicate handlers
    if logger.handlers:
        return logger

    # Formatters
    formatter = logging.Formatter(
        '[%(asctime)s] [%(levelname)s] [%(name)s] [%(filename)s:%(lineno)d]: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File Handler
    try:
        settings.log_file.parent.mkdir(exist_ok=True)
        file_handler = RotatingFileHandler(
            settings.log_file,
            maxBytes=10 * 1024 * 1024, # 10MB
            backupCount=5,
            encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        print(f"Failed to create file handler for logging: {e}", file=sys.stderr)

    # WebSocket Log Handler
    ws_log_handler.setFormatter(formatter)
    logger.addHandler(ws_log_handler)

    return logger

logger = setup_logger()
