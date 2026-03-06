"""
Custom exceptions for MCP server.

Provides domain-specific exceptions for better error handling
and more informative error messages.
"""

from typing import Any, Dict, Optional


class MCPError(Exception):
    """Base exception for all MCP-related errors."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary for JSON serialization."""
        return {
            "error": self.__class__.__name__,
            "message": self.message,
            "details": self.details,
        }


class ConfigurationError(MCPError):
    """Raised when there's a configuration error."""
    pass


class ValidationError(MCPError):
    """Raised when validation fails."""
    
    def __init__(self, message: str, errors: Optional[list] = None, **kwargs):
        details = {"errors": errors or []}
        details.update(kwargs)
        super().__init__(message, details)


class ToolNotFoundError(MCPError):
    """Raised when a requested tool is not found."""
    
    def __init__(self, tool_name: str, **kwargs):
        message = f"Tool not found: {tool_name}"
        details = {"tool_name": tool_name}
        details.update(kwargs)
        super().__init__(message, details)


class ToolExecutionError(MCPError):
    """Raised when a tool fails to execute."""
    
    def __init__(self, tool_name: str, error: Exception, **kwargs):
        message = f"Tool execution failed: {tool_name} - {str(error)}"
        details = {
            "tool_name": tool_name,
            "error_type": error.__class__.__name__,
            "error_message": str(error),
        }
        details.update(kwargs)
        super().__init__(message, details)


# Excel domain exceptions
class ExcelError(MCPError):
    """Base exception for Excel-related errors."""
    pass


class ExcelNotFoundError(ExcelError):
    """Raised when Excel is not installed or not found."""
    
    def __init__(self, **kwargs):
        message = "Excel not found. Please ensure Microsoft Excel is installed."
        super().__init__(message, kwargs)


class ExcelCOMError(ExcelError):
    """Raised when there's a COM communication error with Excel."""
    
    def __init__(self, operation: str, error: Exception, **kwargs):
        message = f"Excel COM error during {operation}: {str(error)}"
        details = {
            "operation": operation,
            "error_type": error.__class__.__name__,
            "error_message": str(error),
        }
        details.update(kwargs)
        super().__init__(message, details)


class WorkbookNotFoundError(ExcelError):
    """Raised when a workbook is not found."""
    
    def __init__(self, workbook_path: str, **kwargs):
        message = f"Workbook not found: {workbook_path}"
        details = {"workbook_path": workbook_path}
        details.update(kwargs)
        super().__init__(message, details)


class WorksheetNotFoundError(ExcelError):
    """Raised when a worksheet is not found."""
    
    def __init__(self, worksheet_name: str, workbook_path: Optional[str] = None, **kwargs):
        message = f"Worksheet not found: {worksheet_name}"
        details = {"worksheet_name": worksheet_name}
        if workbook_path:
            message += f" in workbook {workbook_path}"
            details["workbook_path"] = workbook_path
        details.update(kwargs)
        super().__init__(message, details)


# Power BI domain exceptions
class PowerBIError(MCPError):
    """Base exception for Power BI-related errors."""
    pass


class PowerBINotFoundError(PowerBIError):
    """Raised when Power BI Desktop is not found."""
    
    def __init__(self, **kwargs):
        message = "Power BI Desktop not found. Please ensure it's installed and running."
        super().__init__(message, kwargs)


class PowerBIConnectionError(PowerBIError):
    """Raised when unable to connect to Power BI Desktop."""
    
    def __init__(self, port: Optional[int] = None, error: Optional[Exception] = None, **kwargs):
        if port:
            message = f"Unable to connect to Power BI Desktop on port {port}"
        else:
            message = "Unable to connect to Power BI Desktop"
        
        if error:
            message += f": {str(error)}"
        
        details = {"port": port, "error": str(error) if error else None}
        details.update(kwargs)
        super().__init__(message, details)


class ADOMDError(PowerBIError):
    """Raised when there's an ADOMD.NET error."""
    
    def __init__(self, operation: str, error: Exception, **kwargs):
        message = f"ADOMD error during {operation}: {str(error)}"
        details = {
            "operation": operation,
            "error_type": error.__class__.__name__,
            "error_message": str(error),
        }
        details.update(kwargs)
        super().__init__(message, details)


class DAXExecutionError(PowerBIError):
    """Raised when a DAX query fails to execute."""
    
    def __init__(self, query: str, error: Exception, **kwargs):
        message = f"DAX query execution failed: {str(error)}"
        details = {
            "query": query,
            "error_type": error.__class__.__name__,
            "error_message": str(error),
        }
        details.update(kwargs)
        super().__init__(message, details)


# Utility exceptions
class FileSystemError(MCPError):
    """Raised when there's a file system error."""
    
    def __init__(self, operation: str, path: str, error: Exception, **kwargs):
        message = f"File system error during {operation} on {path}: {str(error)}"
        details = {
            "operation": operation,
            "path": path,
            "error_type": error.__class__.__name__,
            "error_message": str(error),
        }
        details.update(kwargs)
        super().__init__(message, details)