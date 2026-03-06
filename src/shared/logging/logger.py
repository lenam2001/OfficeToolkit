"""
Centralized logger setup for MCP server.

Provides configurable logging with file rotation, console output,
and structured logging capabilities.
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from ..config import get_settings


def setup_logger(
    name: str = "mcp-powerbi-excel",
    level: Optional[str] = None,
    log_file: Optional[str] = None,
    max_size_mb: Optional[int] = None,
    backup_count: Optional[int] = None,
) -> logging.Logger:
    """
    Setup and configure a logger with file rotation and console output.
    
    Args:
        name: Logger name
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file
        max_size_mb: Maximum log file size in MB before rotation
        backup_count: Number of backup files to keep
    
    Returns:
        Configured logger instance
    """
    # Get configuration from settings
    settings = get_settings()
    log_config = settings.logging
    
    # Use provided values or fall back to config
    if level is None:
        level = log_config.get("level", "INFO")
    if log_file is None:
        log_file = log_config.get("file", "logs/mcp_server.log")
    if max_size_mb is None:
        max_size_mb = log_config.get("max_size_mb", 10)
    if backup_count is None:
        backup_count = log_config.get("backup_count", 5)
    
    # Create logger
    logger = logging.getLogger(name)
    
    # Convert level string to logging constant
    log_level = getattr(logging, level.upper(), logging.INFO)
    logger.setLevel(log_level)
    
    # Clear existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
    )
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # File handler with rotation
    if log_file:
        # Ensure log directory exists
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=max_size_mb * 1024 * 1024,  # Convert MB to bytes
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(log_level)
        file_handler.setFormatter(detailed_formatter)
        logger.addHandler(file_handler)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(simple_formatter)
    logger.addHandler(console_handler)
    
    # Prevent propagation to root logger
    logger.propagate = False
    
    return logger


def get_logger(name: str = "mcp-powerbi-excel") -> logging.Logger:
    """
    Get or create a configured logger.
    
    Args:
        name: Logger name
    
    Returns:
        Logger instance
    """
    logger = logging.getLogger(name)
    
    # If logger already has handlers, return it
    if logger.handlers:
        return logger
    
    # Otherwise, set it up
    return setup_logger(name)


class StructuredLogger:
    """
    Structured logger for consistent log formatting.
    
    Provides methods for logging operations with consistent structure
    for operations, errors, and performance tracking.
    """
    
    def __init__(self, name: str = "mcp-powerbi-excel"):
        self.logger = get_logger(name)
    
    def operation_start(self, operation: str, **kwargs) -> None:
        """Log the start of an operation."""
        details = " ".join([f"{k}={v}" for k, v in kwargs.items()])
        message = f"Starting {operation}"
        if details:
            message += f" ({details})"
        self.logger.info(message)
    
    def operation_end(self, operation: str, duration: Optional[float] = None, **kwargs) -> None:
        """Log the completion of an operation."""
        details = " ".join([f"{k}={v}" for k, v in kwargs.items()])
        message = f"Completed {operation}"
        if duration is not None:
            message += f" in {duration:.2f}s"
        if details:
            message += f" ({details})"
        self.logger.info(message)
    
    def operation_error(self, operation: str, error: Exception, **kwargs) -> None:
        """Log an error during an operation."""
        details = " ".join([f"{k}={v}" for k, v in kwargs.items()])
        message = f"Error in {operation}: {str(error)}"
        if details:
            message += f" ({details})"
        self.logger.error(message, exc_info=True)
    
    def performance(self, operation: str, duration: float, **kwargs) -> None:
        """Log performance metrics."""
        details = " ".join([f"{k}={v}" for k, v in kwargs.items()])
        message = f"Performance: {operation} took {duration:.2f}s"
        if details:
            message += f" ({details})"
        self.logger.info(message)
    
    def debug(self, message: str, **kwargs) -> None:
        """Log debug message with optional context."""
        if kwargs:
            context = " ".join([f"{k}={v}" for k, v in kwargs.items()])
            message = f"{message} ({context})"
        self.logger.debug(message)
    
    def info(self, message: str, **kwargs) -> None:
        """Log info message with optional context."""
        if kwargs:
            context = " ".join([f"{k}={v}" for k, v in kwargs.items()])
            message = f"{message} ({context})"
        self.logger.info(message)
    
    def warning(self, message: str, **kwargs) -> None:
        """Log warning message with optional context."""
        if kwargs:
            context = " ".join([f"{k}={v}" for k, v in kwargs.items()])
            message = f"{message} ({context})"
        self.logger.warning(message)
    
    def error(self, message: str, **kwargs) -> None:
        """Log error message with optional context."""
        if kwargs:
            context = " ".join([f"{k}={v}" for k, v in kwargs.items()])
            message = f"{message} ({context})"
        self.logger.error(message)
    
    def critical(self, message: str, **kwargs) -> None:
        """Log critical message with optional context."""
        if kwargs:
            context = " ".join([f"{k}={v}" for k, v in kwargs.items()])
            message = f"{message} ({context})"
        self.logger.critical(message)


# Global logger instance
_structured_logger_instance: Optional[StructuredLogger] = None


def get_structured_logger() -> StructuredLogger:
    """Get or create global structured logger instance."""
    global _structured_logger_instance
    
    if _structured_logger_instance is None:
        _structured_logger_instance = StructuredLogger()
    
    return _structured_logger_instance