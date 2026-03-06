"""
Connection Manager
==================
Manage ADOMD connections with pooling and retry logic.
"""

from typing import Optional, Dict, Any
from .client import AdomdClient, HAS_ADOMD


class ConnectionManager:
    """Manage ADOMD connections with connection pooling."""
    
    def __init__(self, max_connections: int = 5):
        """
        Initialize connection manager.
        
        Args:
            max_connections: Maximum number of connections to pool
        """
        self._max_connections = max_connections
        self._connections: Dict[str, AdomdClient] = {}
        self._active_connection: Optional[AdomdClient] = None
    
    def get_connection(self, port: Optional[int] = None) -> Optional[AdomdClient]:
        """
        Get or create connection.
        
        Args:
            port: Power BI port (auto-detected if None)
            
        Returns:
            AdomdClient if connected, None otherwise
        """
        if not HAS_ADOMD:
            return None
        
        # Check existing active connection
        if self._active_connection and self._active_connection.is_connected:
            return self._active_connection
        
        # Create new connection
        client = AdomdClient(port)
        if client.connect():
            self._active_connection = client
            return client
        
        return None
    
    def execute_with_retry(self, query: str, max_retries: int = 3) -> list:
        """
        Execute query with automatic retry on failure.
        
        Args:
            query: Query to execute
            max_retries: Maximum number of retry attempts
            
        Returns:
            Query results
        """
        for attempt in range(max_retries):
            client = self.get_connection()
            if not client:
                if attempt == max_retries - 1:
                    return []
                continue
            
            try:
                results = client.execute_query(query)
                return results
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                # Connection might be stale, force reconnect
                self._active_connection = None
    
    def close_all(self) -> None:
        """Close all connections."""
        for client in self._connections.values():
            client.disconnect()
        self._connections.clear()
        self._active_connection = None
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - closes all connections."""
        self.close_all()
        return False
