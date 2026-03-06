# src/ontology/adapters/excel_powerpivot_adapter.py
"""
Excel Power Pivot Adapter for Ontology Engine.

Uses Excel COM automation to extract metadata from Power Pivot Data Model.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from .tabular_adapter import TabularAdapter, TabularPlatform, ConnectionError, QueryError
from ..schema.tabular_node import TabularNode


class ExcelPowerPivotAdapter(TabularAdapter):
    """
    Adapter for Excel Power Pivot models.

    Uses Excel COM automation to extract metadata from Power Pivot Data Model.
    Requires Excel to be running with the file open.
    """

    def __init__(self, excel_file_path: str, **kwargs):
        """
        Initialize Excel Power Pivot adapter.

        Args:
            excel_file_path: Path to Excel file with Power Pivot model
            **kwargs: Additional arguments passed to TabularAdapter
        """
        super().__init__(
            connection_string=excel_file_path,
            platform=TabularPlatform.EXCEL_POWERPIVOT,
            **kwargs,
        )
        self.excel_file_path = excel_file_path
        self._excel_app = None
        self._workbook = None
        self._metadata_cache = None

    def _connect_impl(self) -> bool:
        """Connect to Excel via COM."""
        try:
            import win32com.client as win32
            from pathlib import Path

            # Try to get existing Excel instance
            try:
                self._excel_app = win32.GetActiveObject("Excel.Application")
            except:
                # Create new instance if not running
                self._excel_app = win32.Dispatch("Excel.Application")

            # Find the workbook with matching path
            target_path = Path(self.excel_file_path).resolve()
            workbook_found = False

            for wb in self._excel_app.Workbooks:
                try:
                    wb_path = Path(wb.FullName).resolve()
                    if wb_path == target_path:
                        self._workbook = wb
                        workbook_found = True
                        break
                except:
                    continue

            if not workbook_found:
                # Try to open the workbook
                try:
                    self._workbook = self._excel_app.Workbooks.Open(str(target_path))
                    workbook_found = True
                except Exception as e:
                    raise ConnectionError(f"Could not open workbook: {e}")

            if not workbook_found:
                raise ConnectionError(
                    f"Workbook not found: {self.excel_file_path}. "
                    "Ensure Excel is running with the file open."
                )

            return True

        except Exception as e:
            self.error_message = f"Failed to connect: {str(e)}"
            return False

    def _disconnect_impl(self) -> bool:
        """Disconnect from Excel."""
        try:
            self._workbook = None
            self._excel_app = None
            return True
        except Exception as e:
            self.error_message = f"Disconnection error: {str(e)}"
            return False

    def _get_metadata_impl(self) -> Dict[str, Any]:
        """Extract metadata from Excel Power Pivot using COM."""
        metadata = {
            "platform": "excel_powerpivot",
            "file_path": self.excel_file_path,
            "tables": [],
            "columns": [],
            "measures": [],
            "relationships": [],
        }

        try:
            # Access Power Pivot model via Model property (Excel 2013+)
            if not hasattr(self._workbook, 'Model'):
                raise MetadataError("Power Pivot not available in this Excel version")

            model = self._workbook.Model

            # Get tables
            for table in model.ModelTables:
                table_data = {
                    "ID": table.Name,
                    "Name": table.Name,
                    "Description": getattr(table, 'Description', ''),
                    "DataCategory": getattr(table, 'DataCategory', ''),
                    "IsHidden": getattr(table, 'IsHidden', False),
                }
                metadata["tables"].append(table_data)

                # Get columns for this table
                if hasattr(table, 'ModelTableColumns'):
                    for col in table.ModelTableColumns:
                        col_data = {
                            "ID": f"{table.Name}.{col.Name}",
                            "TableID": table.Name,
                            "ExplicitName": col.Name,
                            "Name": col.Name,
                            "Description": getattr(col, 'Description', ''),
                            "ExplicitDataType": str(getattr(col, 'DataType', 'unknown')),
                            "Type": 2 if getattr(col, 'IsCalculated', False) else 1,
                            "IsHidden": getattr(col, 'IsHidden', False),
                        }
                        metadata['columns'].append(col_data)

            # Get measures (at model level)
            if hasattr(model, 'ModelMeasures'):
                for measure in model.ModelMeasures:
                    table_name = None
                    if hasattr(measure, 'Parent'):
                        try:
                            parent = measure.Parent
                            if hasattr(parent, 'Name'):
                                table_name = parent.Name
                        except:
                            pass
                    if not table_name:
                        table_name = metadata['tables'][0]['Name'] if metadata['tables'] else 'Unknown'
                    
                    measure_data = {
                        'ID': f'{table_name}.{measure.Name}',
                        'TableID': table_name,
                        'Name': measure.Name,
                        'Description': getattr(measure, 'Description', ''),
                        'Expression': getattr(measure, 'Formula', ''),
                        'FormatString': getattr(measure, 'FormatString', ''),
                        'IsHidden': getattr(measure, 'IsHidden', False),
                    }
                    metadata['measures'].append(measure_data)

            # Get relationships
            if hasattr(model, 'ModelRelationships'):
                for rel in model.ModelRelationships:
                    # Excel Power Pivot uses ForeignKey/PrimaryKey instead of From/To
                    fk_table = rel.ForeignKeyTable.Name
                    fk_col = rel.ForeignKeyColumn.Name
                    pk_table = rel.PrimaryKeyTable.Name
                    pk_col = rel.PrimaryKeyColumn.Name
                    rel_data = {
                        "ID": f"{fk_table}_{fk_col}_to_{pk_table}_{pk_col}",
                        "Name": getattr(rel, 'Name', ''),
                        "FromTableID": fk_table,
                        "FromColumnID": f"{fk_table}.{fk_col}",
                        "ToTableID": pk_table,
                        "ToColumnID": f"{pk_table}.{pk_col}",
                        "IsActive": getattr(rel, 'Active', True),
                    }
                    metadata["relationships"].append(rel_data)

        except Exception as e:
            # If Model property fails, try alternative approach via Connections
            try:
                metadata = self._get_metadata_via_connections()
            except Exception as e2:
                raise MetadataError(f"Failed to extract metadata: {e}")

        return metadata

    def _get_metadata_via_connections(self) -> Dict[str, Any]:
        """Alternative method to get metadata via Data Connections."""
        metadata = {
            "platform": "excel_powerpivot",
            "file_path": self.excel_file_path,
            "tables": [],
            "columns": [],
            "measures": [],
            "relationships": [],
        }

        # Get PivotTables to infer model structure
        for sheet in self._workbook.Sheets:
            for pt in sheet.PivotTables():
                # Get cache info
                cache = pt.PivotCache()
                # Try to get connection info
                if hasattr(cache, 'Connection'):
                    conn = cache.Connection
                    # This gives us limited info about the model

        return metadata

    def _execute_query_impl(self, query: str) -> List[Dict[str, Any]]:
        """Execute query - not supported via COM."""
        raise QueryError(
            "Direct query execution not supported for Excel Power Pivot via COM. "
            "Use DAX queries via Excel's CUBE functions instead."
        )

    def _execute_tmsl_impl(self, tmsl_command: Dict[str, Any]) -> Dict[str, Any]:
        """Execute TMSL command - not supported."""
        raise NotImplementedError("TMSL execution not supported for ExcelPowerPivotAdapter")

    def _build_nodes_from_metadata(
        self, metadata: Dict[str, Any]
    ) -> Dict[str, TabularNode]:
        """Build TabularNode objects from Excel Power Pivot metadata."""
        from ..schema.tabular_node import (
            create_column_node,
            create_measure_node,
            create_relationship_node,
            create_table_node,
        )

        nodes = {}
        table_id_map = {}
        column_id_map = {}

        # 1. Tables
        for table_data in metadata.get("tables", []):
            table_name = table_data.get("Name")
            table_id = table_data.get("ID")
            if not table_name:
                continue
            if table_id:
                table_id_map[table_id] = table_name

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

            if not table_name or not column_name:
                continue

            col_key = f"{table_id}.{column_name}"
            column_id_map[col_key] = (table_name, column_name)

            col_type = column_data.get("Type", 1)
            is_calculated = (col_type == 2)
            dtype = str(column_data.get("ExplicitDataType") or "unknown")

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

            if not table_name or not measure_name:
                continue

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

            if not (from_cid and to_cid):
                continue

            # Parse column IDs
            from_parts = from_cid.split('.')
            to_parts = to_cid.split('.')

            if len(from_parts) >= 2 and len(to_parts) >= 2:
                from_table = from_parts[0]
                from_column = from_parts[1]
                to_table = to_parts[0]
                to_column = to_parts[1]
            else:
                from_table = table_id_map.get(from_tid, from_tid)
                to_table = table_id_map.get(to_tid, to_tid)
                from_column = from_cid
                to_column = to_cid

            rel_name = rel_data.get("Name")

            node = create_relationship_node(
                name=rel_name or f"{from_table}_to_{to_table}",
                platform=self.platform,
                location=self.connection_string,
                from_table=from_table,
                from_column=from_column,
                to_table=to_table,
                to_column=to_column,
                relationship_type="single",
                metadata=rel_data,
            )
            nodes[node.id] = node

        return nodes

    def get_excel_info(self) -> Dict[str, Any]:
        """Get information about the Excel file."""
        import os
        from pathlib import Path

        path = Path(self.excel_file_path)
        return {
            "file_path": str(path),
            "file_name": path.name,
            "file_size": os.path.getsize(self.excel_file_path) if path.exists() else 0,
            "exists": path.exists(),
            "last_modified": (
                datetime.fromtimestamp(path.stat().st_mtime).isoformat()
                if path.exists()
                else None
            ),
        }


class MetadataError(Exception):
    """Exception for metadata extraction errors."""
    pass
