"""
Main MCP Server implementation.

Provides the core server functionality for handling MCP protocol
requests and managing tool registrations.
"""

import asyncio
import json
from typing import Any, Callable, Dict, List, Optional, TypeVar
from dataclasses import dataclass, field

from .exceptions import MCPServerError, RegistryError
from .registry import ToolRegistry


T = TypeVar('T')


@dataclass
class ServerConfig:
    """Configuration for MCP Server."""
    name: str = "mcp-server"
    version: str = "1.0.0"
    description: str = ""
    enable_logging: bool = True
    log_level: str = "INFO"
    max_concurrent_requests: int = 10
    request_timeout: float = 30.0


class MCPServer:
    """
    Main MCP Server class.
    
    Manages tool registrations, handles incoming requests,
    and coordinates between transport and business logic.
    """
    
    def __init__(self, config: Optional[ServerConfig] = None):
        """
        Initialize MCP Server.
        
        Args:
            config: Server configuration. Uses defaults if not provided.
        """
        self.config = config or ServerConfig()
        self.registry = ToolRegistry()
        self._initialized = False
        self._request_handlers: Dict[str, Callable] = {}
        self._setup_handlers()
    
    def _setup_handlers(self) -> None:
        """Setup request handlers for MCP protocol methods."""
        self._request_handlers = {
            "initialize": self._handle_initialize,
            "initialized": self._handle_initialized,
            "tools/list": self._handle_list_tools,
            "tools/call": self._handle_call_tool,
            "ping": self._handle_ping,
        }
    
    def register_tool(
        self,
        name: str,
        handler: Callable[[Dict[str, Any]], Any],
        description: str = "",
        parameters: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Register a tool with the server.
        
        Args:
            name: Tool name
            handler: Function to handle tool calls
            description: Tool description
            parameters: JSON schema for tool parameters
        """
        self.registry.register(
            name=name,
            handler=handler,
            description=description,
            parameters=parameters or {},
        )
    
    def register_tools(self, tools: List[Dict[str, Any]]) -> None:
        """
        Register multiple tools at once.
        
        Args:
            tools: List of tool definitions with name, handler, description, parameters
        """
        for tool in tools:
            self.register_tool(
                name=tool["name"],
                handler=tool["handler"],
                description=tool.get("description", ""),
                parameters=tool.get("parameters", {}),
            )
    
    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle an incoming MCP request.
        
        Args:
            request: MCP request object
            
        Returns:
            Response object
        """
        method = request.get("method", "")
        request_id = request.get("id")
        
        if method not in self._request_handlers:
            return self._create_error_response(
                request_id, -32601, f"Method not found: {method}"
            )
        
        try:
            handler = self._request_handlers[method]
            result = await handler(request)
            return self._create_success_response(request_id, result)
        except Exception as e:
            return self._create_error_response(
                request_id, -32603, f"Internal error: {str(e)}"
            )
    
    async def _handle_initialize(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle initialize request."""
        client_info = request.get("params", {}).get("clientInfo", {})
        
        return {
            "protocolVersion": "2024-11-05",
            "capabilities": {
                "tools": {
                    "listChanged": True,
                },
                "logging": {},
            },
            "serverInfo": {
                "name": self.config.name,
                "version": self.config.version,
            },
        }
    
    async def _handle_initialized(self, request: Dict[str, Any]) -> None:
        """Handle initialized notification."""
        self._initialized = True
        return None
    
    async def _handle_list_tools(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle tools/list request."""
        tools = self.registry.list_tools()
        return {"tools": tools}
    
    async def _handle_call_tool(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle tools/call request."""
        params = request.get("params", {})
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        
        if not tool_name:
            raise MCPServerError("Tool name is required")
        
        result = await self.registry.call_tool(tool_name, arguments)
        return {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(result) if not isinstance(result, str) else result,
                }
            ],
            "isError": False,
        }
    
    async def _handle_ping(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle ping request."""
        return {"pong": True}
    
    def _create_success_response(
        self, request_id: Any, result: Any
    ) -> Dict[str, Any]:
        """Create a successful JSON-RPC response."""
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": result,
        }
    
    def _create_error_response(
        self, request_id: Any, code: int, message: str
    ) -> Dict[str, Any]:
        """Create an error JSON-RPC response."""
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {
                "code": code,
                "message": message,
            },
        }
    
    async def start(self) -> None:
        """Start the server. Must be implemented by subclasses."""
        raise NotImplementedError("Subclasses must implement start()")
    
    async def stop(self) -> None:
        """Stop the server."""
        self._initialized = False


def create_server(
    name: str = "mcp-server",
    version: str = "1.0.0",
    description: str = "",
) -> MCPServer:
    """
    Factory function to create an MCP server.
    
    Args:
        name: Server name
        version: Server version
        description: Server description
        
    Returns:
        Configured MCPServer instance
    """
    config = ServerConfig(
        name=name,
        version=version,
        description=description,
    )
    return MCPServer(config)