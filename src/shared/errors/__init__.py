"""
Error handling infrastructure for MCP server.

Provides custom exceptions and error handling utilities
for consistent error reporting across the application.
"""

from .exceptions import (
    MCPError,
    ConfigurationError,
    ValidationError as ValidationErrorBase,
    ToolNotFoundError,
    ToolExecutionError,
    ExcelError,
    ExcelNotFoundError,
    ExcelCOMError,
    WorkbookNotFoundError,
    WorksheetNotFoundError,
    PowerBIError,
    PowerBINotFoundError,
    PowerBIConnectionError,
    ADOMDError,
    DAXExecutionError,
    FileSystemError,
)
from .handlers import (
    handle_exception,
    wrap_tool_execution,
    create_error_response,
    create_success_response,
    format_error_for_mcp,
    format_success_for_mcp,
)

# Alias ValidationError to avoid conflict with validation module
ValidationError = ValidationErrorBase

__all__ = [
    "MCPError",
    "ConfigurationError",
    "ValidationError",
    "ToolNotFoundError",
    "ToolExecutionError",
    "ExcelError",
    "ExcelNotFoundError",
    "ExcelCOMError",
    "WorkbookNotFoundError",
    "WorksheetNotFoundError",
    "PowerBIError",
    "PowerBINotFoundError",
    "PowerBIConnectionError",
    "ADOMDError",
    "DAXExecutionError",
    "FileSystemError",
    "handle_exception",
    "wrap_tool_execution",
    "create_error_response",
    "create_success_response",
    "format_error_for_mcp",
    "format_success_for_mcp",
]