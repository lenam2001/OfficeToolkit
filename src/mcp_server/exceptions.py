"""
MCP Server Exceptions.

Custom exceptions for MCP server operations.
"""


class MCPServerError(Exception):
    """Base exception for MCP server errors."""
    
    def __init__(self, message: str, code: int = -32603):
        super().__init__(message)
        self.message = message
        self.code = code


class RegistryError(MCPServerError):
    """Exception for tool registry errors."""
    
    def __init__(self, message: str):
        super().__init__(message, code=-32602)


class TransportError(MCPServerError):
    """Exception for transport layer errors."""
    
    def __init__(self, message: str):
        super().__init__(message, code=-32000)


class ValidationError(MCPServerError):
    """Exception for parameter validation errors."""
    
    def __init__(self, message: str, param: str = ""):
        super().__init__(message, code=-32602)
        self.param = param


class ToolExecutionError(MCPServerError):
    """Exception for tool execution errors."""
    
    def __init__(self, message: str, tool_name: str = ""):
        super().__init__(message, code=-32603)
        self.tool_name = tool_name


class InitializationError(MCPServerError):
    """Exception for server initialization errors."""
    
    def __init__(self, message: str):
        super().__init__(message, code=-32001)
