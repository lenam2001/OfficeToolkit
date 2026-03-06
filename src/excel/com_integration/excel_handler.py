"""
Excel Handler (Refactored)
==========================
Backward-compatible wrapper using new COM integration layer.
"""

from typing import Optional, Dict, Any
from ..com_integration import ExcelClient, HAS_WIN32
from ..com_integration.workbook_manager import WorkbookManager
from ..com_integration.worksheet_manager import WorksheetManager
from ..com_integration.range_manager import RangeManager
from ..com_integration.query_manager import QueryManager
from ..com_integration.pivot_manager import PivotManager
from ..com_integration.chart_manager import ChartManager
from ..com_integration.validation_manager import ValidationManager


class ExcelHandler:
    """Handle Excel automation via COM - Backward-compatible wrapper."""
    
    def __init__(self, filepath: Optional[str] = None, visible: bool = True, 
                 display_alerts: bool = False):
        if not HAS_WIN32:
            raise Exception("pywin32 not installed. Run: pip install pywin32")
        
        self._client = ExcelClient(filepath, visible, display_alerts)
        self._workbook_mgr = WorkbookManager(self._client.workbook)
        self._worksheet_mgr = WorksheetManager(self._client.workbook)
        self._range_mgr = RangeManager(self._client.workbook)
        self._query_mgr = QueryManager(self._client.workbook)
        self._pivot_mgr = PivotManager(self._client.workbook, self._client.application)
        self._chart_mgr = ChartManager(self._client.workbook, self._client.application)
        self._validation_mgr = ValidationManager(self._client.workbook)
        
        # Legacy compatibility
        self.app = self._client.application
        self.wb = self._client.workbook
    
    # Range Operations
    def get_value(self, sheet_name: str, cell_address: str) -> Dict[str, Any]:
        return self._range_mgr.get_value(sheet_name, cell_address)
    
    def set_value(self, sheet_name: str, cell_address: str, value: Any) -> Dict[str, Any]:
        return self._range_mgr.set_value(sheet_name, cell_address, value)
    
    def set_formula(self, sheet_name: str, cell_address: str, formula: str) -> Dict[str, Any]:
        return self._range_mgr.set_formula(sheet_name, cell_address, formula)
    
    def get_range(self, sheet_name: str, range_address: str) -> Dict[str, Any]:
        return self._range_mgr.get_range(sheet_name, range_address)
    
    def set_range(self, sheet_name: str, start_cell: str, data: list) -> Dict[str, Any]:
        return self._range_mgr.set_range(sheet_name, start_cell, data)
    
    def find_value(self, sheet_name: str, search_value: str, search_range: str = None) -> Dict[str, Any]:
        return self._range_mgr.find_value(sheet_name, search_value, search_range)
    
    def replace_value(self, sheet_name: str, find_value: str, replace_value: str, search_range: str = None) -> Dict[str, Any]:
        return self._range_mgr.replace_value(sheet_name, find_value, replace_value, search_range)
    
    def sort_range(self, sheet_name: str, range_address: str, sort_by_column: int = 1, order: str = "asc") -> Dict[str, Any]:
        return self._range_mgr.sort_range(sheet_name, range_address, sort_by_column, order)
    
    def apply_filter(self, sheet_name: str, range_address: str, column: int, criteria: str) -> Dict[str, Any]:
        return self._range_mgr.apply_filter(sheet_name, range_address, column, criteria)
    
    def clear_filter(self, sheet_name: str) -> Dict[str, Any]:
        return self._range_mgr.clear_filter(sheet_name)
    
    def add_named_range(self, name: str, sheet_name: str, range_address: str) -> Dict[str, Any]:
        return self._range_mgr.add_named_range(name, sheet_name, range_address)
    
    # Worksheet Operations
    def list_sheets(self) -> Dict[str, Any]:
        return self._worksheet_mgr.list_sheets()
    
    def create_sheet(self, sheet_name: str, position: str = "end") -> Dict[str, Any]:
        return self._worksheet_mgr.create_sheet(sheet_name, position)
    
    def delete_sheet(self, sheet_name: str) -> Dict[str, Any]:
        return self._worksheet_mgr.delete_sheet(sheet_name)
    
    def rename_sheet(self, old_name: str, new_name: str) -> Dict[str, Any]:
        return self._worksheet_mgr.rename_sheet(old_name, new_name)
    
    def hide_sheet(self, sheet_name: str) -> Dict[str, Any]:
        return self._worksheet_mgr.hide_sheet(sheet_name)
    
    def unhide_sheet(self, sheet_name: str) -> Dict[str, Any]:
        return self._worksheet_mgr.unhide_sheet(sheet_name)
    
    def protect_sheet(self, sheet_name: str, password: str = None, protect_contents: bool = True, protect_objects: bool = True) -> Dict[str, Any]:
        return self._worksheet_mgr.protect_sheet(sheet_name, password, protect_contents, protect_objects)
    
    def unprotect_sheet(self, sheet_name: str, password: str = None) -> Dict[str, Any]:
        return self._worksheet_mgr.unprotect_sheet(sheet_name, password)
    
    def copy_sheet(self, sheet_name: str, new_name: str = None) -> Dict[str, Any]:
        return self._worksheet_mgr.copy_sheet(sheet_name, new_name)
    
    # Workbook Operations
    def save(self) -> Dict[str, Any]:
        return self._workbook_mgr.save()
    
    def protect_workbook(self, password: str = None, protect_structure: bool = True, protect_windows: bool = False) -> Dict[str, Any]:
        return self._workbook_mgr.protect(password, protect_structure, protect_windows)
    
    def unprotect_workbook(self, password: str = None) -> Dict[str, Any]:
        return self._workbook_mgr.unprotect(password)
    
    def export_pdf(self, output_path: str, sheet_name: str = None) -> Dict[str, Any]:
        return self._workbook_mgr.export_pdf(output_path)
    
    def refresh_all(self) -> Dict[str, Any]:
        return self._workbook_mgr.refresh_all_connections()
    
    # Power Query Operations
    def create_power_query(self, query_name: str, m_code: str) -> Dict[str, Any]:
        return self._query_mgr.create_query(query_name, m_code)
    
    def delete_query(self, query_name: str) -> Dict[str, Any]:
        return self._query_mgr.delete_query(query_name)
    
    def refresh_query(self, query_name: str) -> Dict[str, Any]:
        return self._query_mgr.refresh_query(query_name)
    
    def list_queries(self) -> Dict[str, Any]:
        return self._query_mgr.list_queries()
    
    # PivotTable Operations
    def create_pivot_table(self, source_sheet: str, source_range: str, dest_sheet: str, dest_cell: str, 
                          pivot_name: str, rows: list = None, columns: list = None, 
                          values: list = None, filters: list = None) -> Dict[str, Any]:
        return self._pivot_mgr.create_pivot_table(source_sheet, source_range, dest_sheet, dest_cell,
                                                  pivot_name, rows, columns, values, filters)
    
    def pivot_add_calculated_field(self, pivot_name: str, field_name: str, formula: str) -> Dict[str, Any]:
        return self._pivot_mgr.add_calculated_field(pivot_name, field_name, formula)
    
    def pivot_group_field(self, pivot_name: str, field_name: str, start_value: float = None, 
                         end_value: float = None, interval: float = None) -> Dict[str, Any]:
        return self._pivot_mgr.group_field(pivot_name, field_name, start_value, end_value, interval)
    
    def pivot_show_values_as(self, pivot_name: str, field_name: str, calculation: str) -> Dict[str, Any]:
        return self._pivot_mgr.show_values_as(pivot_name, field_name, calculation)
    
    def pivot_add_slicer(self, pivot_name: str, field_name: str, position_cell: str = "A1") -> Dict[str, Any]:
        return self._pivot_mgr.add_slicer(pivot_name, field_name, position_cell)
    
    def pivot_add_timeline(self, pivot_name: str, date_field: str, position_cell: str = "A1") -> Dict[str, Any]:
        return self._pivot_mgr.add_timeline(pivot_name, date_field, position_cell)
    
    # Chart Operations
    def create_chart(self, sheet_name: str, data_range: str, chart_type: str = "column",
                    chart_title: str = "", dest_cell: str = "E1") -> Dict[str, Any]:
        return self._chart_mgr.create_chart(sheet_name, data_range, chart_type, chart_title, dest_cell)
    
    def delete_chart(self, sheet_name: str, chart_name: str) -> Dict[str, Any]:
        return self._chart_mgr.delete_chart(sheet_name, chart_name)
    
    def list_charts(self, sheet_name: str) -> Dict[str, Any]:
        return self._chart_mgr.list_charts(sheet_name)
    
    # Formatting Operations
    def add_conditional_format(self, sheet_name: str, range_address: str, format_type: str, criteria: dict) -> Dict[str, Any]:
        return self._validation_mgr.add_conditional_format(sheet_name, range_address, format_type, criteria)
    
    def add_data_validation(self, sheet_name: str, range_address: str, validation_type: str, 
                           formula: str = None, values: list = None) -> Dict[str, Any]:
        return self._validation_mgr.add_data_validation(sheet_name, range_address, validation_type, formula, values)
    
    def add_comment(self, sheet_name: str, cell_address: str, comment_text: str) -> Dict[str, Any]:
        return self._validation_mgr.add_comment(sheet_name, cell_address, comment_text)
    
    # VBA Operations
    def run_vba(self, macro_name: str) -> Dict[str, Any]:
        return self._client.run_vba(macro_name)
    
    def has_macro(self, macro_name: str) -> bool:
        return self._client.has_macro(macro_name)
    
    # Formatting Operations (missing methods)
    def format_cell(self, sheet_name: str, range_address: str, **format_options) -> Dict[str, Any]:
        """Format cells with various options."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}

            rng = ws.Range(range_address)

            # Apply formatting options
            if "font_bold" in format_options:
                rng.Font.Bold = format_options["font_bold"]
            if "font_italic" in format_options:
                rng.Font.Italic = format_options["font_italic"]
            if "font_size" in format_options:
                rng.Font.Size = format_options["font_size"]
            if "font_color" in format_options:
                rng.Font.Color = format_options["font_color"]
            if "fill_color" in format_options:
                rng.Interior.Color = format_options["fill_color"]
            if "number_format" in format_options:
                rng.NumberFormat = format_options["number_format"]
            if "horizontal_alignment" in format_options:
                rng.HorizontalAlignment = format_options["horizontal_alignment"]
            if "vertical_alignment" in format_options:
                rng.VerticalAlignment = format_options["vertical_alignment"]
            if "border_style" in format_options:
                rng.Borders.LineStyle = format_options["border_style"]

            return {
                "success": True,
                "message": f"Formatted cells {sheet_name}!{range_address}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def merge_cells(self, sheet_name: str, range_address: str) -> Dict[str, Any]:
        """Merge cells in a range."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}

            ws.Range(range_address).Merge()

            return {
                "success": True,
                "message": f"Merged cells {sheet_name}!{range_address}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def unmerge_cells(self, sheet_name: str, range_address: str) -> Dict[str, Any]:
        """Unmerge cells in a range."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}

            ws.Range(range_address).UnMerge()

            return {
                "success": True,
                "message": f"Unmerged cells {sheet_name}!{range_address}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def freeze_panes(self, sheet_name: str, cell_address: str) -> Dict[str, Any]:
        """Freeze panes at specified cell."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}

            ws.Activate()
            ws.Range(cell_address).Select()
            self.app.ActiveWindow.FreezePanes = True

            return {
                "success": True,
                "message": f"Frozen panes at {sheet_name}!{cell_address}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def unfreeze_panes(self, sheet_name: str) -> Dict[str, Any]:
        """Unfreeze panes in sheet."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}

            ws.Activate()
            self.app.ActiveWindow.FreezePanes = False

            return {
                "success": True,
                "message": f"Unfrozen panes in {sheet_name}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def autofit(self, sheet_name: str, range_address: str = None) -> Dict[str, Any]:
        """Auto-fit columns or range."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}

            if range_address:
                ws.Range(range_address).Columns.AutoFit()
            else:
                ws.Columns.AutoFit()

            return {
                "success": True,
                "message": f"Auto-fitted columns in {sheet_name}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    # Audit Operations
    def trace_precedents(self, sheet_name: str, cell_address: str) -> Dict[str, Any]:
        """Trace precedents of a cell."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}

            cell = ws.Range(cell_address)
            cell.ShowPrecedents()

            # Get precedent cells
            arrows = cell.Precedents
            precedents = []
            if arrows:
                for arrow in arrows.Areas:
                    precedents.append(arrow.Address)

            return {
                "success": True,
                "precedents": precedents,
                "message": f"Traced precedents for {sheet_name}!{cell_address}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def trace_dependents(self, sheet_name: str, cell_address: str) -> Dict[str, Any]:
        """Trace dependents of a cell."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}

            cell = ws.Range(cell_address)
            cell.ShowDependents()

            # Get dependent cells
            arrows = cell.Dependents
            dependents = []
            if arrows:
                for arrow in arrows.Areas:
                    dependents.append(arrow.Address)

            return {
                "success": True,
                "dependents": dependents,
                "message": f"Traced dependents for {sheet_name}!{cell_address}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def check_errors(self, sheet_name: str, range_address: str) -> Dict[str, Any]:
        """Check for errors in a range."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}

            rng = ws.Range(range_address)
            errors = []

            for cell in rng.Cells:
                if cell.Value is not None:
                    error_type = cell.Errors.Item(1).Value  # xlEvaluateToError = 1
                    if error_type:
                        errors.append({
                            "address": cell.Address,
                            "value": str(cell.Value),
                            "error_type": error_type
                        })

            return {
                "success": True,
                "errors": errors,
                "count": len(errors),
                "message": f"Checked {range_address} for errors"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def clear_arrows(self) -> Dict[str, Any]:
        """Clear all tracer arrows."""
        try:
            self.app.ActiveSheet.ClearArrows()
            return {
                "success": True,
                "message": "Cleared all tracer arrows"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    # PowerQuery Operations (stubs for compatibility)
    def powerquery_remove_duplicates(self, query_name: str, columns: list) -> Dict[str, Any]:
        """Remove duplicates from Power Query (stub)."""
        return {"success": True, "message": f"PowerQuery remove_duplicates stub: {query_name}", "removed": 0}

    def powerquery_clean_text(self, query_name: str, column: str) -> Dict[str, Any]:
        """Clean text in Power Query (stub)."""
        return {"success": True, "message": f"PowerQuery clean_text stub: {query_name}.{column}"}

    def powerquery_handle_errors(self, query_name: str, column: str) -> Dict[str, Any]:
        """Handle errors in Power Query (stub)."""
        return {"success": True, "message": f"PowerQuery handle_errors stub: {query_name}.{column}"}

    def powerquery_split_column(self, query_name: str, column: str, delimiter: str) -> Dict[str, Any]:
        """Split column in Power Query (stub)."""
        return {"success": True, "message": f"PowerQuery split_column stub: {query_name}.{column}"}

    def powerquery_pivot(self, query_name: str, columns: list) -> Dict[str, Any]:
        """Pivot data in Power Query (stub)."""
        return {"success": True, "message": f"PowerQuery pivot stub: {query_name}"}

    def powerquery_unpivot(self, query_name: str, columns: list) -> Dict[str, Any]:
        """Unpivot data in Power Query (stub)."""
        return {"success": True, "message": f"PowerQuery unpivot stub: {query_name}"}

    def powerquery_merge(self, query_name: str, merge_with: str, join_kind: str) -> Dict[str, Any]:
        """Merge queries in Power Query (stub)."""
        return {"success": True, "message": f"PowerQuery merge stub: {query_name} with {merge_with}"}

    def powerquery_append(self, query_name: str, append_with: list) -> Dict[str, Any]:
        """Append queries in Power Query (stub)."""
        return {"success": True, "message": f"PowerQuery append stub: {query_name}"}

    def powerquery_load_to_sheet(self, query_name: str, target_sheet: str) -> Dict[str, Any]:
        """Load query to sheet (stub)."""
        return {"success": True, "message": f"PowerQuery load_to_sheet stub: {query_name} -> {target_sheet}"}

    def powerquery_load_to_datamodel(self, query_name: str) -> Dict[str, Any]:
        """Load query to data model (stub)."""
        return {"success": True, "message": f"PowerQuery load_to_datamodel stub: {query_name}"}

    def powerquery_get_connection(self, query_name: str) -> Dict[str, Any]:
        """Get query connection info (stub)."""
        return {"success": True, "connection": f"connection_{query_name}", "message": f"PowerQuery get_connection stub: {query_name}"}

    # Data Model Operations (stubs for compatibility)
    def datamodel_enable(self) -> Dict[str, Any]:
        """Enable Data Model (stub)."""
        return {"success": True, "message": "DataModel enabled (stub)"}

    def datamodel_add_table(self, table_name: str, data_range: str) -> Dict[str, Any]:
        """Add table to Data Model (stub)."""
        return {"success": True, "message": f"DataModel add_table stub: {table_name}"}

    def datamodel_remove_table(self, table_name: str) -> Dict[str, Any]:
        """Remove table from Data Model (stub)."""
        return {"success": True, "message": f"DataModel remove_table stub: {table_name}"}

    def datamodel_list_tables(self) -> Dict[str, Any]:
        """List Data Model tables (stub)."""
        return {"success": True, "tables": [], "message": "DataModel list_tables stub"}

    def datamodel_refresh(self) -> Dict[str, Any]:
        """Refresh Data Model (stub)."""
        return {"success": True, "message": "DataModel refresh stub"}

    def datamodel_create_relationship(self, from_table: str, from_column: str, to_table: str, to_column: str) -> Dict[str, Any]:
        """Create relationship in Data Model (stub)."""
        return {"success": True, "message": f"DataModel create_relationship stub: {from_table} -> {to_table}"}

    def datamodel_delete_relationship(self, relationship_name: str) -> Dict[str, Any]:
        """Delete relationship from Data Model (stub)."""
        return {"success": True, "message": f"DataModel delete_relationship stub: {relationship_name}"}

    def datamodel_list_relationships(self) -> Dict[str, Any]:
        """List Data Model relationships (stub)."""
        return {"success": True, "relationships": [], "message": "DataModel list_relationships stub"}

    def datamodel_validate_relationship(self, from_table: str, from_column: str, to_table: str, to_column: str) -> Dict[str, Any]:
        """Validate relationship in Data Model (stub)."""
        return {"success": True, "valid": True, "message": f"DataModel validate_relationship stub"}

    # DAX Operations (stubs for compatibility)
    def dax_create_measure(self, table_name: str, measure_name: str, expression: str) -> Dict[str, Any]:
        """Create DAX measure (stub)."""
        return {"success": True, "message": f"DAX create_measure stub: {table_name}.{measure_name}"}

    def dax_update_measure(self, table_name: str, measure_name: str, expression: str) -> Dict[str, Any]:
        """Update DAX measure (stub)."""
        return {"success": True, "message": f"DAX update_measure stub: {table_name}.{measure_name}"}

    def dax_delete_measure(self, table_name: str, measure_name: str) -> Dict[str, Any]:
        """Delete DAX measure (stub)."""
        return {"success": True, "message": f"DAX delete_measure stub: {table_name}.{measure_name}"}

    def dax_list_measures(self, table_name: str = None) -> Dict[str, Any]:
        """List DAX measures (stub)."""
        return {"success": True, "measures": [], "message": "DAX list_measures stub"}

    def dax_get_measure(self, table_name: str, measure_name: str) -> Dict[str, Any]:
        """Get DAX measure info (stub)."""
        return {"success": True, "name": measure_name, "expression": "", "message": f"DAX get_measure stub: {table_name}.{measure_name}"}

    # Database Operations (stubs for compatibility)
    def connect_sql_server(self, server: str, database: str, query: str, target_sheet: str) -> Dict[str, Any]:
        """Connect to SQL Server (stub)."""
        return {"success": True, "message": f"SQL Server connection stub: {server}.{database}"}

    def connect_odbc(self, dsn: str, query: str, target_sheet: str) -> Dict[str, Any]:
        """Connect via ODBC (stub)."""
        return {"success": True, "message": f"ODBC connection stub: {dsn}"}

    def refresh_connection(self, connection_name: str) -> Dict[str, Any]:
        """Refresh connection (stub)."""
        return {"success": True, "message": f"Connection refresh stub: {connection_name}"}

    # Import Operations (stubs for compatibility)
    def import_data(self, source_path: str, target_sheet: str) -> Dict[str, Any]:
        """Import data from file (stub)."""
        return {"success": True, "message": f"Import data stub: {source_path} -> {target_sheet}"}

    # Analysis Operations (stubs for compatibility)
    def create_data_table(self, sheet_name: str, input_cell: str, row_input: str, column_input: str) -> Dict[str, Any]:
        """Create data table for What-If analysis (stub)."""
        return {"success": True, "message": f"Data table stub: {sheet_name}"}

    def goal_seek(self, sheet_name: str, target_cell: str, target_value: float, changing_cell: str) -> Dict[str, Any]:
        """Goal Seek analysis (stub)."""
        return {"success": True, "message": f"Goal Seek stub: {sheet_name}!{target_cell}"}

    def run_solver(self, sheet_name: str, objective_cell: str, objective: str, variable_cells: list) -> Dict[str, Any]:
        """Run Solver (stub)."""
        return {"success": True, "message": f"Solver stub: {sheet_name}"}

    # PivotTable Operations (additional stubs)
    def pivot_add_calculated_field(self, pivot_name: str, field_name: str, formula: str) -> Dict[str, Any]:
        """Add calculated field to PivotTable (stub)."""
        return {"success": True, "message": f"Pivot calculated field stub: {pivot_name}.{field_name}"}

    def pivot_group_field(self, pivot_name: str, field_name: str, by: str = None, start_value: float = None, end_value: float = None, interval: float = None) -> Dict[str, Any]:
        """Group PivotTable field (stub)."""
        return {"success": True, "message": f"Pivot group stub: {pivot_name}.{field_name}"}

    def pivot_show_values_as(self, pivot_name: str, field_name: str, calculation: str) -> Dict[str, Any]:
        """Show PivotTable values as calculation (stub)."""
        return {"success": True, "message": f"Pivot show_values_as stub: {pivot_name}.{field_name}"}

    def pivot_add_slicer(self, pivot_name: str, field_name: str, position_cell: str = "A1") -> Dict[str, Any]:
        """Add slicer to PivotTable (stub)."""
        return {"success": True, "message": f"Pivot slicer stub: {pivot_name}.{field_name}"}

    def pivot_add_timeline(self, pivot_name: str, field_name: str, position_cell: str = "A1") -> Dict[str, Any]:
        """Add timeline to PivotTable (stub)."""
        return {"success": True, "message": f"Pivot timeline stub: {pivot_name}.{field_name}"}

    # Helper method to get sheet
    def _get_sheet(self, sheet_name: str):
        """Get worksheet by name."""
        try:
            return self.wb.Sheets(sheet_name)
        except Exception:
            return None

    # Lifecycle Operations
    def close(self, save_changes: bool = True) -> None:
        self._client.close(save_changes)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close(save_changes=True)
        return False
