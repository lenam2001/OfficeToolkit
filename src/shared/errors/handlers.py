"""
Error handling utilities for MCP server.

Provides functions for handling exceptions and converting them
to user-friendly error responses.
"""

import traceback
from typing import Any, Dict, Optional

from ..logging import get_structured_logger
from .exceptions import MCPError


logger = get_structured_logger()


def handle_exception(error: Exception, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Handle an exception and convert it to a standardized error response.
    
    Args:
        error: The exception to handle
        context: Additional context about where the error occurred
    
    Returns:
        Dictionary with error information suitable for JSON response
    """
    context = context or {}
    
    # Log the error
    logger.error(
        f"Exception handled: {error.__class__.__name__}",
        error=str(error),
        **context
    )
    
    # If it's already an MCPError, use its to_dict method
    if isinstance(error, MCPError):
        return error.to_dict()
    
    # For other exceptions, create a generic error response
    error_dict = {
        "error": error.__class__.__name__,
        "message": str(error),
        "details": {
            "exception_type": error.__class__.__name__,
            "traceback": traceback.format_exception_only(type(error), error)[-1].strip(),
        }
    }
    
    # Add context if provided
    if context:
        error_dict["details"]["context"] = context
    
    # In debug mode, include full traceback
    import os
    if os.getenv("DEBUG", "").lower() in ("true", "1", "yes"):
        error_dict["details"]["full_traceback"] = traceback.format_exc()
    
    return error_dict


def wrap_tool_execution(tool_name: str, func, *args, **kwargs) -> Any:
    """
    Wrap a tool execution function with error handling.
    
    Args:
        tool_name: Name of the tool being executed
        func: The function to wrap
        *args: Arguments to pass to the function
        **kwargs: Keyword arguments to pass to the function
    
    Returns:
        The result of the function execution
    
    Raises:
        MCPError: If an error occurs during execution
    """
    try:
        return func(*args, **kwargs)
    except MCPError:
        # Re-raise MCPErrors as-is
        raise
    except Exception as e:
        # Wrap other exceptions in ToolExecutionError
        from .exceptions import ToolExecutionError
        raise ToolExecutionError(tool_name, e)


def create_error_response(error_dict: Dict[str, Any]) -> Dict[str, Any]:
    """
    Create a standardized error response for MCP clients.
    
    Args:
        error_dict: Error dictionary from handle_exception
    
    Returns:
        Dictionary with error response structure
    """
    return {
        "success": False,
        "error": error_dict["error"],
        "message": error_dict["message"],
        "details": error_dict.get("details", {}),
    }


def create_success_response(result: Any) -> Dict[str, Any]:
    """
    Create a standardized success response for MCP clients.
    
    Args:
        result: The result to include in the response
    
    Returns:
        Dictionary with success response structure
    """
    return {
        "success": True,
        "result": result,
    }


def format_error_for_mcp(error: Exception) -> str:
    """
    Format an error for MCP text response.
    
    Args:
        error: The exception to format
    
    Returns:
        JSON string with error information
    """
    import json
    error_dict = handle_exception(error)
    return json.dumps(create_error_response(error_dict))


def format_success_for_mcp(result: Any) -> str:
    """
    Format a success result for MCP text response.
    
    Args:
        result: The result to format
    
    Returns:
        JSON string with success information
    """
    import json
    return json.dumps(create_success_response(result))