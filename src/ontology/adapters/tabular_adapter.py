# src/ontology/adapters/tabular_adapter.py
"""
Tabular Adapter Framework for Unified Ontology

Provides abstract interface and base implementations for connecting to
Power BI and Excel Power Pivot Tabular models.
"""

from __future__ import annotations

import abc
import json
from abc import ABC, abstractmethod
from contextlib import contextmanager
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Iterator, List, Optional, Tuple, Union

from ..schema.tabular_node import TabularNode, TabularObjectType, TabularPlatform


class ConnectionState(str, Enum):
    """Connection state of a Tabular adapter."""

    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    ERROR = "error"


class AdapterError(Exception):
    """Base exception for adapter errors."""

    def __init__(
        self,
        message: str,
        adapter_type: Optional[str] = None,
        connection_string: Optional[str] = None,
    ):
        self.message = message
        self.adapter_type = adapter_type
        self.connection_string = connection_string
        super().__init__(message)


class ConnectionError(AdapterError):
    """Exception raised when connection fails."""

    pass


class MetadataError(AdapterError):
    """Exception raised when metadata extraction fails."""

    pass


class QueryError(AdapterError):
    """Exception raised when query execution fails."""

    pass


class TabularAdapter(ABC):
    """
    Abstract base class for Tabular model adapters.

    Provides unified interface for connecting to and interacting with
    Tabular models (Power BI, Excel Power Pivot, SSAS, Azure AS).
    """

    def __init__(
        self,
        connection_string: str,
        platform: TabularPlatform,
        name: Optional[str] = None,
    ):
        """
        Initialize a Tabular adapter.

        Args:
            connection_string: Connection string or file path
            platform: Platform type (powerbi, excel_powerpivot, etc.)
            name: Optional adapter name for identification
        """
        self.connection_string = connection_string
        self.platform = platform
        self.name = name or f"{platform.value}_adapter"

        # Connection state
        self.state = ConnectionState.DISCONNECTED
        self.connection_time: Optional[datetime] = None
        self.error_message: Optional[str] = None

        # Metadata cache
        self._metadata: Optional[Dict[str, Any]] = None
        self._nodes: Optional[Dict[str, TabularNode]] = None
        self._last_metadata_refresh: Optional[datetime] = None

    @abstractmethod
    def _connect_impl(self) -> bool:
        """
        Platform-specific connection implementation.

        Returns:
            True if connection successful, False otherwise
        """
        pass

    @abstractmethod
    def _disconnect_impl(self) -> bool:
        """
        Platform-specific disconnection implementation.

        Returns:
            True if disconnection successful, False otherwise
        """
        pass

    @abstractmethod
    def _get_metadata_impl(self) -> Dict[str, Any]:
        """
        Platform-specific metadata extraction.

        Returns:
            Dictionary with model metadata
        """
        pass

    @abstractmethod
    def _execute_query_impl(self, query: str) -> List[Dict[str, Any]]:
        """
        Platform-specific query execution.

        Args:
            query: DMV query or custom query

        Returns:
            List of rows as dictionaries
        """
        pass

    @abstractmethod
    def _execute_tmsl_impl(self, tmsl_command: Dict[str, Any]) -> Dict[str, Any]:
        """
        Platform-specific TMSL command execution.

        Args:
            tmsl_command: TMSL command as dictionary

        Returns:
            Execution result
        """
        pass

    def connect(self, force_reconnect: bool = False) -> bool:
        """
        Connect to the Tabular model.

        Args:
            force_reconnect: If True, reconnect even if already connected

        Returns:
            True if connection successful, False otherwise

        Raises:
            ConnectionError: If connection fails
        """
        if self.state == ConnectionState.CONNECTED and not force_reconnect:
            return True

        self.state = ConnectionState.CONNECTING
        self.error_message = None

        try:
            if self._connect_impl():
                self.state = ConnectionState.CONNECTED
                self.connection_time = datetime.now()
                return True
            else:
                self.state = ConnectionState.ERROR
                self.error_message = "Connection implementation returned False"
                return False
        except Exception as e:
            self.state = ConnectionState.ERROR
            self.error_message = str(e)
            raise ConnectionError(
                message=f"Failed to connect: {str(e)}",
                adapter_type=type(self).__name__,
                connection_string=self.connection_string,
            ) from e

    def disconnect(self) -> bool:
        """
        Disconnect from the Tabular model.

        Returns:
            True if disconnection successful, False otherwise
        """
        if self.state == ConnectionState.DISCONNECTED:
            return True

        try:
            if self._disconnect_impl():
                self.state = ConnectionState.DISCONNECTED
                self.connection_time = None
                self._metadata = None
                self._nodes = None
                self._last_metadata_refresh = None
                return True
            else:
                self.state = ConnectionState.ERROR
                self.error_message = "Disconnection implementation returned False"
                return False
        except Exception as e:
            self.state = ConnectionState.ERROR
            self.error_message = str(e)
            return False

    @contextmanager
    def connection(self):
        """Context manager for connection."""
        try:
            self.connect()
            yield self
        finally:
            self.disconnect()

    def is_connected(self) -> bool:
        """Check if adapter is connected."""
        return self.state == ConnectionState.CONNECTED

    def get_metadata(self, refresh: bool = False) -> Dict[str, Any]:
        """
        Get model metadata.

        Args:
            refresh: If True, refresh metadata from source

        Returns:
            Dictionary with model metadata

        Raises:
            ConnectionError: If not connected
            MetadataError: If metadata extraction fails
        """
        if not self.is_connected():
            raise ConnectionError("Adapter is not connected")

        if self._metadata is None or refresh:
            try:
                self._metadata = self._get_metadata_impl()
                self._last_metadata_refresh = datetime.now()
            except Exception as e:
                raise MetadataError(
                    message=f"Failed to get metadata: {str(e)}",
                    adapter_type=type(self).__name__,
                    connection_string=self.connection_string,
                ) from e

        return self._metadata.copy()

    def execute_query(self, query: str) -> List[Dict[str, Any]]:
        """
        Execute a query against the model.

        Args:
            query: DMV query or custom query

        Returns:
            List of rows as dictionaries

        Raises:
            ConnectionError: If not connected
            QueryError: If query execution fails
        """
        if not self.is_connected():
            raise ConnectionError("Adapter is not connected")

        try:
            return self._execute_query_impl(query)
        except Exception as e:
            raise QueryError(
                message=f"Query execution failed: {str(e)}",
                adapter_type=type(self).__name__,
                connection_string=self.connection_string,
            ) from e

    def execute_tmsl(self, tmsl_command: Union[Dict[str, Any], str]) -> Dict[str, Any]:
        """
        Execute a TMSL command.

        Args:
            tmsl_command: TMSL command as dictionary or JSON string

        Returns:
            Execution result

        Raises:
            ConnectionError: If not connected
            QueryError: If TMSL execution fails
        """
        if not self.is_connected():
            raise ConnectionError("Adapter is not connected")

        # Parse if command is JSON string
        if isinstance(tmsl_command, str):
            try:
                tmsl_command = json.loads(tmsl_command)
            except json.JSONDecodeError as e:
                raise QueryError(f"Invalid JSON in TMSL command: {str(e)}")

        try:
            return self._execute_tmsl_impl(tmsl_command)
        except Exception as e:
            raise QueryError(
                message=f"TMSL execution failed: {str(e)}",
                adapter_type=type(self).__name__,
                connection_string=self.connection_string,
            ) from e

    def get_nodes(self, refresh: bool = False) -> Dict[str, TabularNode]:
        """
        Get all Tabular nodes from the model.

        Args:
            refresh: If True, refresh nodes from source

        Returns:
            Dictionary of node_id -> TabularNode

        Raises:
            ConnectionError: If not connected
            MetadataError: If node extraction fails
        """
        if self._nodes is None or refresh:
            metadata = self.get_metadata(refresh=refresh)
            self._nodes = self._build_nodes_from_metadata(metadata)

        return self._nodes.copy()

    def get_node(self, node_id: str) -> Optional[TabularNode]:
        """Get a specific node by ID."""
        nodes = self.get_nodes()
        return nodes.get(node_id)

    def get_nodes_by_type(self, node_type: TabularObjectType) -> List[TabularNode]:
        """Get all nodes of a specific type."""
        nodes = self.get_nodes()
        return [
            node
            for node in nodes.values()
            if node.type == node_type
            or (isinstance(node.type, str) and node.type == node_type.value)
        ]

    def find_nodes_by_name(
        self, name_pattern: str, case_sensitive: bool = False
    ) -> List[TabularNode]:
        """Find nodes with names matching a pattern."""
        import fnmatch

        nodes = self.get_nodes()
        pattern = name_pattern if case_sensitive else name_pattern.lower()
        matches = []

        for node in nodes.values():
            node_name = node.name if case_sensitive else node.name.lower()
            if fnmatch.fnmatch(node_name, pattern):
                matches.append(node)

        return matches

    @abstractmethod
    def _build_nodes_from_metadata(
        self, metadata: Dict[str, Any]
    ) -> Dict[str, TabularNode]:
        """
        Build TabularNode objects from metadata.

        Args:
            metadata: Model metadata

        Returns:
            Dictionary of node_id -> TabularNode
        """
        pass

    def get_model_info(self) -> Dict[str, Any]:
        """Get basic model information."""
        metadata = self.get_metadata()
        nodes = self.get_nodes()

        # Count nodes by type
        type_counts = {}
        for node in nodes.values():
            type_str = node.type.value if hasattr(node.type, "value") else node.type
            type_counts[type_str] = type_counts.get(type_str, 0) + 1

        return {
            "platform": self.platform.value,
            "connection_string": self.connection_string,
            "state": self.state.value,
            "connection_time": (
                self.connection_time.isoformat() if self.connection_time else None
            ),
            "last_metadata_refresh": (
                self._last_metadata_refresh.isoformat()
                if self._last_metadata_refresh
                else None
            ),
            "node_count": len(nodes),
            "type_counts": type_counts,
            "has_errors": self.state == ConnectionState.ERROR,
            "error_message": self.error_message,
        }

    def test_connection(self) -> Tuple[bool, Optional[str]]:
        """
        Test connection without affecting state.

        Returns:
            Tuple of (success, error_message)
        """
        try:
            with self.connection():
                # Try a simple metadata query
                self.get_metadata(refresh=True)
                return True, None
        except Exception as e:
            return False, str(e)

    def __enter__(self):
        """Enter context manager."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context manager."""
        self.disconnect()

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"{type(self).__name__}(platform={self.platform.value}, "
            f"state={self.state.value}, connection_string={self.connection_string!r})"
        )


class PowerBIAdapter(TabularAdapter):
    """
    Adapter for Power BI Desktop models.

    Uses ADOMD.NET for connection and DMV queries.
    """

    def __init__(self, port: int = 52638, **kwargs):
        """
        Initialize Power BI adapter.

        Args:
            port: Power BI Desktop port (default: 52638)
            **kwargs: Additional arguments passed to TabularAdapter
        """
        connection_string = f"Data Source=localhost:{port};"
        super().__init__(
            connection_string=connection_string,
            platform=TabularPlatform.POWERBI,
            **kwargs,
        )
        self.port = port
        self._adomd_connection = None
        self._adomd_command = None

    def _connect_impl(self) -> bool:
        """Connect to Power BI Desktop using ADOMD.NET."""
        try:
            import clr
            import sys
            import os
            from pathlib import Path

            # Robust DLL Loading
            def load_adomd():
                try:
                    clr.AddReference("Microsoft.AnalysisServices.AdomdClient")
                    return True
                except:
                    # Try explicit paths
                    paths = [
                        Path("libs"),
                        Path(os.getcwd()) / "libs"
                    ]
                    if "TE3_PATH" in os.environ:
                        paths.append(Path(os.environ["TE3_PATH"]))
                    
                    for p in paths:
                        dll = p / "Microsoft.AnalysisServices.AdomdClient.dll"
                        if dll.exists():
                            try:
                                sys.path.append(str(p))
                                clr.AddReference(str(dll))
                                return True
                            except: pass
                    return False

            if not load_adomd():
                pass # Hope it's already loaded

            from Microsoft.AnalysisServices.AdomdClient import (
                AdomdCommand,
                AdomdConnection,
            )

            self._adomd_connection = AdomdConnection(self.connection_string)
            self._adomd_connection.Open()
            self._adomd_command = AdomdCommand()
            self._adomd_command.Connection = self._adomd_connection
            return True
        except Exception as e:
            self._adomd_connection = None
            self._adomd_command = None
            msg = str(e)
            if hasattr(e, 'InnerException') and e.InnerException:
                msg += f" Inner: {e.InnerException.Message}"
            raise Exception(msg)

    def _disconnect_impl(self) -> bool:
        """Disconnect from Power BI Desktop."""
        if self._adomd_connection:
            try:
                self._adomd_connection.Close()
                self._adomd_connection = None
                self._adomd_command = None
                return True
            except Exception:
                return False
        return True

    def _get_metadata_impl(self) -> Dict[str, Any]:
        """Extract metadata using correct TMSCHEMA DMV queries."""
        metadata = {
            "tables": [],
            "columns": [],
            "measures": [],
            "relationships": [],
        }

        # Query for tables
        tables_query = """
        SELECT
            [ID], [Name], [Description], [DataCategory], [IsHidden]
        FROM $SYSTEM.TMSCHEMA_TABLES
        """
        metadata["tables"] = self.execute_query(tables_query)

        # Query for columns
        columns_query = """
        SELECT
            [ID], [TableID], [ExplicitName], [Description], [ExplicitDataType], 
            [Type], [SourceColumn], [Expression], [FormatString], 
            [IsHidden], [IsUnique], [IsKey]
        FROM $SYSTEM.TMSCHEMA_COLUMNS
        """
        metadata["columns"] = self.execute_query(columns_query)

        # Query for measures
        measures_query = """
        SELECT
            [ID], [TableID], [Name], [Description], [Expression], 
            [FormatString], [IsHidden], [DisplayFolder]
        FROM $SYSTEM.TMSCHEMA_MEASURES
        """
        metadata["measures"] = self.execute_query(measures_query)

        # Query for relationships
        relationships_query = """
        SELECT
            [ID], [Name], [FromTableID], [FromColumnID], [ToTableID], 
            [ToColumnID], [IsActive], [CrossFilteringBehavior], 
            [SecurityFilteringBehavior]
        FROM $SYSTEM.TMSCHEMA_RELATIONSHIPS
        """
        metadata["relationships"] = self.execute_query(relationships_query)

        return metadata

    def _execute_query_impl(self, query: str) -> List[Dict[str, Any]]:
        """Execute DMV query."""
        if not self._adomd_command:
            raise QueryError("ADOMD command not initialized")

        try:
            self._adomd_command.CommandText = query
            reader = self._adomd_command.ExecuteReader()
            rows = []
            while reader.Read():
                row = {}
                for i in range(reader.FieldCount):
                    column_name = reader.GetName(i)
                    column_value = reader.GetValue(i)
                    row[column_name] = column_value
                rows.append(row)
            reader.Close()
            return rows
        except Exception as e:
            raise QueryError(f"Query execution failed: {str(e)}")

    def _execute_tmsl_impl(self, tmsl_command: Dict[str, Any]) -> Dict[str, Any]:
        """Execute TMSL command."""
        raise NotImplementedError("TMSL execution not implemented for PowerBIAdapter")

    def _build_nodes_from_metadata(
        self, metadata: Dict[str, Any]
    ) -> Dict[str, TabularNode]:
        """Build TabularNode objects using verified TMSCHEMA structure."""
        from ..schema.tabular_node import (
            create_column_node,
            create_measure_node,
            create_relationship_node,
            create_table_node,
        )

        nodes = {}
        table_id_map = {} # ID -> Name
        column_id_map = {} # ID -> (TableName, ColumnName)

        # 1. Tables
        for table_data in metadata.get("tables", []):
            table_name = table_data.get("Name")
            table_id = table_data.get("ID")
            if not table_name: continue
            if table_id: table_id_map[table_id] = table_name

            node = create_table_node(
                name=table_name,
                platform=self.platform,
                location=self.connection_string,
                metadata=table_data,
            )
            nodes[node.id] = node

        # 2. Columns
        for column_data in metadata.get("columns", []):
            table_id = column_data.get("TableID")
            column_name = column_data.get("Name") or column_data.get("ExplicitName")
            table_name = table_id_map.get(table_id)
            
            if not table_name or not column_name: continue
            
            if column_data.get("ID"):
                column_id_map[column_data["ID"]] = (table_name, column_name)
            
            # Type: 1 (Data), 2 (Calculated)
            col_type = column_data.get("Type", 1)
            is_calculated = (col_type == 2)
            
            # Map DataType enum to string if possible, or keep as is
            dtype = str(column_data.get("DataType") or column_data.get("ExplicitDataType") or "unknown")
            
            node = create_column_node(
                name=column_name,
                platform=self.platform,
                location=self.connection_string,
                table_name=table_name,
                data_type=dtype,
                is_calculated=is_calculated,
                dax_expression=column_data.get("Expression"),
                metadata=column_data,
            )
            nodes[node.id] = node

        # 3. Measures
        for measure_data in metadata.get("measures", []):
            table_id = measure_data.get("TableID")
            measure_name = measure_data.get("Name")
            table_name = table_id_map.get(table_id)
            
            if not table_name or not measure_name: continue
            
            node = create_measure_node(
                name=measure_name,
                platform=self.platform,
                location=self.connection_string,
                dax_expression=measure_data.get("Expression", ""),
                table_name=table_name,
                format_string=measure_data.get("FormatString"),
                metadata=measure_data,
            )
            nodes[node.id] = node

        # 4. Relationships
        for rel_data in metadata.get("relationships", []):
            from_tid = rel_data.get("FromTableID")
            from_cid = rel_data.get("FromColumnID")
            to_tid = rel_data.get("ToTableID")
            to_cid = rel_data.get("ToColumnID")
            
            if not (from_cid and to_cid): continue
            
            from_info = column_id_map.get(from_cid)
            to_info = column_id_map.get(to_cid)
            
            if not from_info or not to_info: continue
            
            rel_name = rel_data.get("Name")
            
            node = create_relationship_node(
                name=rel_name or f"{from_info[0]}_to_{to_info[0]}",
                platform=self.platform,
                location=self.connection_string,
                from_table=from_info[0],
                from_column=from_info[1],
                to_table=to_info[0],
                to_column=to_info[1],
                relationship_type="single", 
                metadata=rel_data,
            )
            nodes[node.id] = node

        return nodes




# Factory function for creating adapters
def create_adapter(
    platform: Union[str, TabularPlatform],
    connection_info: Union[str, Dict[str, Any]],
    **kwargs,
) -> TabularAdapter:
    """
    Factory function to create appropriate adapter.

    Args:
        platform: Platform type (powerbi, excel_powerpivot)
        connection_info: Connection string or dictionary with connection details
        **kwargs: Additional adapter-specific arguments

    Returns:
        TabularAdapter instance

    Raises:
        ValueError: If platform is not supported
    """
    platform_enum = TabularPlatform(platform) if isinstance(platform, str) else platform

    if platform_enum == TabularPlatform.POWERBI:
        if isinstance(connection_info, dict):
            port = connection_info.get("port", 52638)
            return PowerBIAdapter(port=port, **kwargs)
        elif isinstance(connection_info, str):
            # Try to parse port from connection string
            import re

            port_match = re.search(r":(\d+)", connection_info)
            port = int(port_match.group(1)) if port_match else 52638
            return PowerBIAdapter(port=port, **kwargs)
        else:
            raise ValueError(
                f"Invalid connection_info type for Power BI: {type(connection_info)}"
            )

    elif platform_enum == TabularPlatform.EXCEL_POWERPIVOT:
        # Import here to avoid circular import
        from .excel_powerpivot_adapter import ExcelPowerPivotAdapter
        if isinstance(connection_info, str):
            return ExcelPowerPivotAdapter(excel_file_path=connection_info, **kwargs)
        elif isinstance(connection_info, dict):
            file_path = connection_info.get("file_path")
            if not file_path:
                raise ValueError("Excel Power Pivot requires file_path")
            return ExcelPowerPivotAdapter(excel_file_path=file_path, **kwargs)
        else:
            raise ValueError(
                f"Invalid connection_info type for Excel Power Pivot: {type(connection_info)}"
            )

    else:
        raise ValueError(f"Unsupported platform: {platform_enum}")
