"""
Tool Registry for MCP Server.

Manages tool registrations, lookups, and execution.
"""

import asyncio
import inspect
from typing import Any, Callable, Dict, List, Optional
from dataclasses import dataclass, field

from .exceptions import RegistryError


@dataclass
class Tool:
    """Represents a registered tool."""
    name: str
    handler: Callable[[Dict[str, Any]], Any]
    description: str = ""
    parameters: Dict[str, Any] = field(default_factory=dict)


class ToolRegistry:
    """
    Registry for managing MCP tools.
    
    Provides methods for registering, listing, and calling tools.
    """
    
    def __init__(self):
        """Initialize empty tool registry."""
        self._tools: Dict[str, Tool] = {}
        self._handlers: Dict[str, Callable] = {}
    
    def register(
        self,
        name: str,
        handler: Callable[[Dict[str, Any]], Any],
        description: str = "",
        parameters: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Register a tool.
        
        Args:
            name: Tool name (must be unique)
            handler: Function to handle tool calls
            description: Tool description
            parameters: JSON schema for tool parameters
            
        Raises:
            RegistryError: If tool name is already registered
        """
        if name in self._tools:
            raise RegistryError(f"Tool '{name}' is already registered")
        
        tool = Tool(
            name=name,
            handler=handler,
            description=description,
            parameters=parameters or {},
        )
        
        self._tools[name] = tool
        self._handlers[name] = handler
    
    def unregister(self, name: str) -> None:
        """
        Unregister a tool.
        
        Args:
            name: Tool name to unregister
            
        Raises:
            RegistryError: If tool is not found
        """
        if name not in self._tools:
            raise RegistryError(f"Tool '{name}' not found")
        
        del self._tools[name]
        del self._handlers[name]
    
    def get_tool(self, name: str) -> Tool:
        """
        Get a tool by name.
        
        Args:
            name: Tool name
            
        Returns:
            Tool instance
            
        Raises:
            RegistryError: If tool is not found
        """
        if name not in self._tools:
            raise RegistryError(f"Tool '{name}' not found")
        
        return self._tools[name]
    
    def get_handler(self, name: str) -> Callable:
        """
        Get a tool handler by name.
        
        Args:
            name: Tool name
            
        Returns:
            Handler function
            
        Raises:
            RegistryError: If tool is not found
        """
        if name not in self._handlers:
            raise RegistryError(f"Tool '{name}' not found")
        
        return self._handlers[name]
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """
        List all registered tools.
        
        Returns:
            List of tool definitions
        """
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "inputSchema": tool.parameters,
            }
            for tool in self._tools.values()
        ]
    
    def list_tool_names(self) -> List[str]:
        """
        Get list of all registered tool names.
        
        Returns:
            List of tool names
        """
        return list(self._tools.keys())
    
    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> Any:
        """
        Call a tool by name with arguments.
        
        Args:
            name: Tool name
            arguments: Tool arguments
            
        Returns:
            Tool execution result
            
        Raises:
            RegistryError: If tool is not found
            Exception: If tool execution fails
        """
        if name not in self._handlers:
            raise RegistryError(f"Tool '{name}' not found")
        
        handler = self._handlers[name]
        
        # Check if handler is async
        if asyncio.iscoroutinefunction(handler):
            return await handler(arguments)
        else:
            # Run sync handler in thread pool
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, handler, arguments)
    
    def has_tool(self, name: str) -> bool:
        """
        Check if a tool is registered.
        
        Args:
            name: Tool name
            
        Returns:
            True if tool exists, False otherwise
        """
        return name in self._tools
    
    def clear(self) -> None:
        """Clear all registered tools."""
        self._tools.clear()
        self._handlers.clear()
    
    def count(self) -> int:
        """
        Get number of registered tools.
        
        Returns:
            Tool count
        """
        return len(self._tools)