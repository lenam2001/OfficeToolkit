"""
Transport layer for MCP Server.

Handles communication via stdio and HTTP transports.
"""

import asyncio
import json
import sys
from abc import ABC, abstractmethod
from typing import Any, Callable, Dict, Optional

from .exceptions import TransportError


class Transport(ABC):
    """Abstract base class for MCP transports."""
    
    @abstractmethod
    async def start(self, message_handler: Callable[[Dict[str, Any]], Any]) -> None:
        """Start the transport."""
        pass
    
    @abstractmethod
    async def stop(self) -> None:
        """Stop the transport."""
        pass
    
    @abstractmethod
    async def send(self, message: Dict[str, Any]) -> None:
        """Send a message."""
        pass


class StdioTransport(Transport):
    """
    Stdio transport for MCP.
    
    Communicates via stdin/stdout using JSON-RPC protocol.
    """
    
    def __init__(self):
        self._running = False
        self._message_handler: Optional[Callable] = None
        self._read_buffer = ""
    
    async def start(self, message_handler: Callable[[Dict[str, Any]], Any]) -> None:
        """
        Start stdio transport.
        
        Args:
            message_handler: Function to handle incoming messages
        """
        self._message_handler = message_handler
        self._running = True
        
        try:
            await self._read_loop()
        except asyncio.CancelledError:
            pass
        except Exception as e:
            raise TransportError(f"Stdio transport error: {e}")
    
    async def stop(self) -> None:
        """Stop stdio transport."""
        self._running = False
    
    async def _read_loop(self) -> None:
        """Read messages from stdin."""
        loop = asyncio.get_event_loop()
        
        while self._running:
            try:
                # Read line from stdin
                line = await loop.run_in_executor(None, sys.stdin.readline)
                
                if not line:
                    break
                
                # Parse JSON-RPC message
                try:
                    message = json.loads(line)
                except json.JSONDecodeError as e:
                    await self._send_error(None, -32700, f"Parse error: {e}")
                    continue
                
                # Handle message
                if self._message_handler:
                    response = await self._message_handler(message)
                    if response:
                        await self.send(response)
                        
            except Exception as e:
                await self._send_error(None, -32603, f"Internal error: {e}")
    
    async def send(self, message: Dict[str, Any]) -> None:
        """
        Send a message to stdout.
        
        Args:
            message: Message to send
        """
        try:
            json_str = json.dumps(message, ensure_ascii=False)
            print(json_str, flush=True)
        except Exception as e:
            raise TransportError(f"Failed to send message: {e}")
    
    async def _send_error(
        self, request_id: Any, code: int, message: str
    ) -> None:
        """Send an error response."""
        error_response = {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {
                "code": code,
                "message": message,
            },
        }
        await self.send(error_response)


class HttpTransport(Transport):
    """
    HTTP transport for MCP.
    
    Communicates via HTTP/HTTPS using JSON-RPC protocol.
    """
    
    def __init__(self, host: str = "localhost", port: int = 8080):
        self.host = host
        self.port = port
        self._server = None
        self._message_handler: Optional[Callable] = None
        self._running = False
    
    async def start(self, message_handler: Callable[[Dict[str, Any]], Any]) -> None:
        """
        Start HTTP transport.
        
        Args:
            message_handler: Function to handle incoming messages
        """
        self._message_handler = message_handler
        self._running = True
        
        try:
            from aiohttp import web
            
            app = web.Application()
            app.router.add_post("/mcp", self._handle_request)
            app.router.add_get("/health", self._health_check)
            
            runner = web.AppRunner(app)
            await runner.setup()
            
            site = web.TCPSite(runner, self.host, self.port)
            await site.start()
            
            print(f"HTTP transport started on http://{self.host}:{self.port}")
            
            # Keep running
            while self._running:
                await asyncio.sleep(1)
                
        except ImportError:
            raise TransportError("aiohttp is required for HTTP transport")
        except Exception as e:
            raise TransportError(f"HTTP transport error: {e}")
    
    async def stop(self) -> None:
        """Stop HTTP transport."""
        self._running = False
    
    async def send(self, message: Dict[str, Any]) -> None:
        """Send is not used in HTTP transport (response is sent via HTTP)."""
        pass
    
    async def _handle_request(self, request) -> Any:
        """Handle HTTP request."""
        try:
            from aiohttp import web
            
            body = await request.json()
            
            if self._message_handler:
                response = await self._message_handler(body)
                return web.json_response(response)
            else:
                return web.json_response(
                    {"error": "No message handler configured"},
                    status=500
                )
                
        except json.JSONDecodeError:
            from aiohttp import web
            return web.json_response(
                {"error": "Invalid JSON"},
                status=400
            )
        except Exception as e:
            from aiohttp import web
            return web.json_response(
                {"error": str(e)},
                status=500
            )
    
    async def _health_check(self, request) -> Any:
        """Health check endpoint."""
        try:
            from aiohttp import web
            return web.json_response({"status": "healthy"})
        except ImportError:
            pass
