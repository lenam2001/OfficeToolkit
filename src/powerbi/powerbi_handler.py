"""
Power BI Handler
================
Main handler class for Power BI operations using ADOMD.
"""

import json
from typing import Any, Dict, List, Optional

try:
    from .adomd_integration import AdomdClient, HAS_ADOMD
    from .adomd_integration.port_detector import PortDetector
    HAS_NET_LIBS = HAS_ADOMD
except ImportError:
    HAS_NET_LIBS = False
    AdomdClient = None
    PortDetector = None


class PowerBIHandler:
    """Handle Power BI Desktop operations via ADOMD."""
    
    def __init__(self, port: Optional[int] = None):
        """Initialize PowerBI handler.
        
        Args:
            port: Power BI Desktop port (auto-detected if None)
        """
        self._port = port
        self._client: Optional[Any] = None
        
        if not HAS_NET_LIBS:
            raise Exception("ADOMD libraries not available. Install pythonnet.")
    
    def _get_client(self) -> Any:
        """Get or create ADOMD client."""
        if self._client is None:
            port = self._port or (PortDetector.detect_port() if PortDetector else None)
            if port is None:
                raise Exception("Power BI Desktop not running or port not detected")
            self._client = AdomdClient(port=port)
            if not self._client.connect():
                raise Exception("Failed to connect to Power BI Desktop")
        return self._client
    
    # ===== P1: Model Exploration (Read-Only) =====
    
    def list_tables(self) -> Dict[str, Any]:
        """List all tables in the model."""
        try:
            client = self._get_client()
            query = "EVALUATE INFO.TABLES()"
            result = client.execute_query(query)
            return {
                "success": True,
                "tables": [row.get("[Name]", "") for row in result],
                "count": len(result)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def list_measures(self, table_name: Optional[str] = None) -> Dict[str, Any]:
        """List all measures (optionally filtered by table)."""
        try:
            client = self._get_client()
            query = "EVALUATE INFO.MEASURES()"
            result = client.execute_query(query)
            
            measures = []
            for row in result:
                measures.append({
                    "Name": row.get("[Name]", ""),
                    "TableID": row.get("[TableID]", ""),
                    "Expression": row.get("[Expression]", ""),
                    "FormatString": row.get("[FormatString]", ""),
                    "IsHidden": row.get("[IsHidden]", False)
                })
            
            return {
                "success": True,
                "measures": measures,
                "count": len(measures)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def list_columns(self, table_name: Optional[str] = None) -> Dict[str, Any]:
        """List all columns (optionally filtered by table)."""
        try:
            client = self._get_client()
            query = "EVALUATE INFO.COLUMNS()"
            result = client.execute_query(query)
            
            columns = []
            for row in result:
                columns.append({
                    "Name": row.get("[Name]", ""),
                    "TableID": row.get("[TableID]", ""),
                    "DataType": row.get("[DataType]", ""),
                    "IsHidden": row.get("[IsHidden]", False)
                })
            
            return {
                "success": True,
                "columns": columns,
                "count": len(columns)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def list_relationships(self) -> Dict[str, Any]:
        """List all relationships in the model."""
        try:
            client = self._get_client()
            query = "EVALUATE INFO.RELATIONSHIPS()"
            result = client.execute_query(query)
            
            relationships = []
            for row in result:
                relationships.append({
                    "ID": row.get("[ID]", ""),
                    "FromTableID": row.get("[FromTableID]", ""),
                    "FromColumnID": row.get("[FromColumnID]", ""),
                    "ToTableID": row.get("[ToTableID]", ""),
                    "ToColumnID": row.get("[ToColumnID]", ""),
                    "IsActive": row.get("[IsActive]", True)
                })
            
            return {
                "success": True,
                "relationships": relationships,
                "count": len(relationships)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get general model information."""
        try:
            client = self._get_client()
            
            db_query = "EVALUATE INFO.PROPERTIES()"
            db_result = client.execute_query(db_query)
            database_name = "Unknown"
            for row in db_result:
                if row.get("[Name]") == "DatabaseName":
                    database_name = row.get("[Value]", "Unknown")
                    break
            
            tables = self.list_tables()
            
            return {
                "success": True,
                "model_name": database_name,
                "table_count": tables.get("count", 0),
                "port": self._port or (PortDetector.detect_port() if PortDetector else None)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def execute_dax(self, query: str) -> Dict[str, Any]:
        """Execute a DAX query."""
        try:
            client = self._get_client()
            result = client.execute_query(query)
            return {
                "success": True,
                "data": result,
                "row_count": len(result)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def query_dax(self, dax_query: str) -> Dict[str, Any]:
        """Alias for execute_dax."""
        return self.execute_dax(dax_query)
    
    # ===== P2/P3: Write Operations (Not Supported in Power BI Desktop) =====
    
    def _not_supported(self, operation: str) -> Dict[str, Any]:
        """Return error for unsupported operations."""
        return {
            "success": False,
            "error": f"'{operation}' is not supported in Power BI Desktop.",
            "reason": "Power BI Desktop only supports read-only operations via ADOMD.",
            "solution": "Use one of the following for write operations:",
            "alternatives": [
                "SQL Server Analysis Services (SSAS) 2016+",
                "Azure Analysis Services",
                "Power BI Premium (XMLA endpoint)"
            ],
            "note": "For Power BI Desktop, use the UI to make changes manually."
        }
    
    # P2: Measure Operations
    def create_measure(self, table_name: str, measure_name: str, dax_expression: str, 
                       format_string: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """Create a new DAX measure."""
        return self._not_supported("create_measure")
    
    def update_measure(self, table_name: str, measure_name: str, 
                       dax_expression: Optional[str] = None,
                       format_string: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """Update an existing DAX measure."""
        return self._not_supported("update_measure")
    
    def delete_measure(self, table_name: str, measure_name: str) -> Dict[str, Any]:
        """Delete a DAX measure."""
        return self._not_supported("delete_measure")
    
    # P3: Calculated Column Operations
    def create_calculated_column(self, table_name: str, column_name: str, 
                                  dax_expression: str, **kwargs) -> Dict[str, Any]:
        """Create a calculated column."""
        return self._not_supported("create_calculated_column")
    
    def update_calculated_column(self, table_name: str, column_name: str,
                                  dax_expression: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """Update a calculated column."""
        return self._not_supported("update_calculated_column")
    
    def delete_column(self, table_name: str, column_name: str) -> Dict[str, Any]:
        """Delete a column."""
        return self._not_supported("delete_column")
    
    # P3: Relationship Operations
    def create_relationship(self, from_table: str, from_column: str,
                           to_table: str, to_column: str, **kwargs) -> Dict[str, Any]:
        """Create a relationship between tables."""
        return self._not_supported("create_relationship")
    
    def update_relationship(self, relationship_name: str, **kwargs) -> Dict[str, Any]:
        """Update a relationship."""
        return self._not_supported("update_relationship")
    
    def delete_relationship(self, relationship_name: str) -> Dict[str, Any]:
        """Delete a relationship."""
        return self._not_supported("delete_relationship")
    
    # P3: Table Operations
    def rename_table(self, old_name: str, new_name: str) -> Dict[str, Any]:
        """Rename a table."""
        return self._not_supported("rename_table")
    
    def hide_table(self, table_name: str, is_hidden: bool = True) -> Dict[str, Any]:
        """Hide or unhide a table."""
        return self._not_supported("hide_table")
    
    def hide_column(self, table_name: str, column_name: str, is_hidden: bool = True) -> Dict[str, Any]:
        """Hide or unhide a column."""
        return self._not_supported("hide_column")
    
    # P3: Refresh Operations
    def refresh_partition(self, table_name: str, partition_name: Optional[str] = None) -> Dict[str, Any]:
        """Refresh a partition."""
        return self._not_supported("refresh_partition")
    
    def refresh_database(self) -> Dict[str, Any]:
        """Refresh entire database."""
        return self._not_supported("refresh_database")
    
    def get_table_dependencies(self, table_name: str) -> Dict[str, Any]:
        """Get dependencies for a table."""
        return self._not_supported("get_table_dependencies")
