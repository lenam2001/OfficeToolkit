"""
ADOMD Client
============
Main ADOMD client for Power BI operations.
"""

import sys
import json
from pathlib import Path
from typing import Optional, Dict, Any, List

# Configure pythonnet
try:
    import clr_loader
    import pythonnet
    import clr
    import System
    
    # Try to load AdomdClient from PBI Desktop first (most compatible)
    pbi_bin = Path(r"C:\Program Files\Microsoft Power BI Desktop\bin")
    adomd_dll = pbi_bin / "Microsoft.PowerBI.AdomdClient.dll"
    
    if adomd_dll.exists():
        sys.path.append(str(pbi_bin))
        clr.AddReference(str(adomd_dll))
        HAS_ADOMD = True
        from Microsoft.AnalysisServices.AdomdClient import AdomdConnection, AdomdCommand
    else:
        # Fallback to local libs if present
        libs_dir = Path(__file__).parent.parent.parent.parent / "libs"
        as_dir = libs_dir / "analysis-services"
        
        # Add both dirs to path for dependencies
        sys.path.append(str(libs_dir))
        sys.path.append(str(as_dir))
        
        local_dll = as_dir / "Microsoft.AnalysisServices.AdomdClient.dll"
        if local_dll.exists():
            clr.AddReference(str(local_dll))
            HAS_ADOMD = True
            from Microsoft.AnalysisServices.AdomdClient import AdomdConnection, AdomdCommand
        else:
            HAS_ADOMD = False
            print("[WARN] AdomdClient DLL not found.")

except Exception as e:
    print(f"[WARN] .NET initialization failed: {e}")
    HAS_ADOMD = False


class AdomdClient:
    """Client for Power BI ADOMD operations."""
    
    def __init__(self, port: Optional[int] = None):
        """
        Initialize ADOMD client.
        
        Args:
            port: Power BI Desktop port (auto-detected if None)
        """
        self._port = port
        self._connection: Optional[Any] = None
        self._database: Optional[str] = None
    
    @property
    def is_connected(self) -> bool:
        """Check if client is connected."""
        if not HAS_ADOMD or not self._connection:
            return False
        return self._connection.State.ToString() == "Open"
    
    @property
    def database(self) -> Optional[str]:
        """Get current database name."""
        return self._database
    
    def connect(self, port: Optional[int] = None) -> bool:
        """
        Connect to Power BI Desktop.
        
        Args:
            port: Port to connect to (uses self._port if None)
            
        Returns:
            True if connected successfully
        """
        if not HAS_ADOMD:
            return False
        
        try:
            use_port = port or self._port
            if not use_port:
                from .port_detector import PortDetector
                use_port = PortDetector.detect_port()
                if not use_port:
                    return False
            
            self._port = use_port
            conn_str = f"Data Source=localhost:{use_port};"
            self._connection = AdomdConnection(conn_str)
            self._connection.Open()
            self._database = self._connection.Database
            return True
        except Exception as e:
            print(f"[ERROR] Connection error: {e}")
            return False
    
    def disconnect(self) -> None:
        """Close connection."""
        if self._connection and self.is_connected:
            self._connection.Close()
        self._connection = None
    
    def execute_query(self, query: str) -> List[Dict[str, Any]]:
        """
        Execute DAX/SQL query and return results.
        
        Args:
            query: Query to execute
            
        Returns:
            List of dictionaries with column names as keys
        """
        if not self.is_connected:
            if not self.connect():
                return []
        
        try:
            cmd = self._connection.CreateCommand()
            cmd.CommandText = query
            reader = cmd.ExecuteReader()
            
            results = []
            while reader.Read():
                row = {}
                for i in range(reader.FieldCount):
                    row[reader.GetName(i)] = reader.GetValue(i)
                results.append(row)
            
            reader.Close()
            return results
        except Exception as e:
            print(f"[ERROR] Query failed: {e}")
            return []
    
    def execute_tmsl(self, json_command: str) -> Dict[str, Any]:
        """
        Execute TMSL command.
        
        Args:
            json_command: TMSL JSON command string
            
        Returns:
            Dict with success status and error if any
        """
        if not self.is_connected:
            if not self.connect():
                return {"success": False, "error": "Could not connect to Power BI"}
        
        try:
            cmd = self._connection.CreateCommand()
            cmd.CommandText = json_command
            cmd.ExecuteNonQuery()
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - ensures connection is closed."""
        self.disconnect()
        return False
