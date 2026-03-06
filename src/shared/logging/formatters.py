"""
Custom log formatters for structured logging.
"""

import json
import logging
from datetime import datetime
from typing import Any, Dict


class JSONFormatter(logging.Formatter):
    """JSON formatter for structured logging."""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON string."""
        log_entry: Dict[str, Any] = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Add exception info if present
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields from record
        if hasattr(record, "extra"):
            log_entry.update(record.extra)
        
        return json.dumps(log_entry)


class ColoredFormatter(logging.Formatter):
    """Colored console formatter for better readability."""
    
    # ANSI color codes
    COLORS = {
        "DEBUG": "\033[36m",      # Cyan
        "INFO": "\033[32m",       # Green
        "WARNING": "\033[33m",    # Yellow
        "ERROR": "\033[31m",      # Red
        "CRITICAL": "\033[35m",   # Magenta
        "RESET": "\033[0m",       # Reset
    }
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record with colors."""
        # Get default formatted message
        message = super().format(record)
        
        # Add color based on level
        color = self.COLORS.get(record.levelname, self.COLORS["RESET"])
        reset = self.COLORS["RESET"]
        
        return f"{color}{message}{reset}"


class SimpleFormatter(logging.Formatter):
    """Simple formatter for concise logging."""
    
    def __init__(self):
        super().__init__('%(levelname)s: %(message)s')
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record with simple format."""
        return super().format(record)


class DetailedFormatter(logging.Formatter):
    """Detailed formatter with timestamp and location info."""
    
    def __init__(self):
        super().__init__(
            '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
        )


def get_formatter(formatter_type: str = "detailed") -> logging.Formatter:
    """
    Get formatter by type.
    
    Args:
        formatter_type: One of "json", "colored", "simple", "detailed"
    
    Returns:
        Formatter instance
    """
    formatters = {
        "json": JSONFormatter,
        "colored": ColoredFormatter,
        "simple": SimpleFormatter,
        "detailed": DetailedFormatter,
    }
    
    formatter_class = formatters.get(formatter_type, DetailedFormatter)
    return formatter_class()