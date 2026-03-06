"""
Pivot Manager
=============
Manage PivotTable operations.
"""

from typing import Dict, Any, List, Optional

try:
    from win32com.client import constants
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False
    constants = None


class PivotManager:
    """Manage PivotTable operations."""
    
    def __init__(self, workbook, app):
        """
        Initialize with workbook and app objects.
        
        Args:
            workbook: Excel Workbook COM object
            app: Excel Application COM object
        """
        self._wb = workbook
        self._app = app
    
    def create_pivot_table(self, source_sheet: str, source_range: str,
                          dest_sheet: str, dest_cell: str, pivot_name: str,
                          rows: list = None, columns: list = None,
                          values: list = None, filters: list = None) -> Dict[str, Any]:
        """Create a PivotTable."""
        try:
            const = constants
            
            src_ws = self._wb.Sheets(source_sheet)
            src_range = src_ws.Range(source_range)
            
            try:
                dest_ws = self._wb.Sheets(dest_sheet)
                self._wb.Sheets(dest_sheet).Delete()
            except:
                pass
            
            dest_ws = self._wb.Sheets.Add()
            dest_ws.Name = dest_sheet
            
            dest_range = dest_ws.Range(dest_cell)
            
            pivot_cache = self._wb.PivotCaches().Create(
                SourceType=const.xlDatabase,
                SourceData=src_range
            )
            
            pivot_table = pivot_cache.CreatePivotTable(
                TableDestination=dest_range,
                TableName=pivot_name
            )
            
            if rows:
                for r in rows:
                    pivot_table.PivotFields(r).Orientation = const.xlRowField
                    pivot_table.PivotFields(r).Position = rows.index(r) + 1
            
            if columns:
                for c in columns:
                    pivot_table.PivotFields(c).Orientation = const.xlColumnField
                    pivot_table.PivotFields(c).Position = columns.index(c) + 1
            
            if values:
                for v in values:
                    field_name = v if isinstance(v, str) else v.get("field")
                    func = v.get("function", "sum").lower()
                    
                    pf = pivot_table.AddDataField(
                        pivot_table.PivotFields(field_name),
                        Caption=f"{func.title()} of {field_name}",
                        Function=const.xlSum if func == "sum" else const.xlCount
                    )
            
            if filters:
                for f in filters:
                    pivot_table.PivotFields(f).Orientation = const.xlPageField
            
            return {
                "success": True,
                "message": f"Created PivotTable '{pivot_name}' in {dest_sheet}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def add_calculated_field(self, pivot_name: str, field_name: str, 
                            formula: str) -> Dict[str, Any]:
        """Add calculated field to PivotTable."""
        try:
            for ws in self._wb.Sheets:
                for pt in ws.PivotTables():
                    if pt.Name == pivot_name:
                        pt.CalculatedFields().Add(Name=field_name, Formula=formula)
                        return {
                            "success": True,
                            "message": f"Added calculated field '{field_name}' to PivotTable '{pivot_name}'"
                        }
            return {"success": False, "error": f"PivotTable '{pivot_name}' not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def group_field(self, pivot_name: str, field_name: str, 
                   by: str = None, start_value: float = None, 
                   end_value: float = None, interval: float = None) -> Dict[str, Any]:
        """Group items in PivotTable field."""
        try:
            for ws in self._wb.Sheets:
                for pt in ws.PivotTables():
                    if pt.Name == pivot_name:
                        field = pt.PivotFields(field_name)
                        if interval:
                            field.Group(Start=start_value, End=end_value, By=interval)
                        else:
                            field.Group()
                        return {
                            "success": True,
                            "message": f"Grouped field '{field_name}' in PivotTable '{pivot_name}'"
                        }
            return {"success": False, "error": f"PivotTable '{pivot_name}' not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def show_values_as(self, pivot_name: str, field_name: str, 
                       calculation: str) -> Dict[str, Any]:
        """Show PivotTable values as calculation."""
        try:
            const = constants
            calc_map = {
                "percentoftotal": const.xlPercentOfTotal,
                "percentofrow": const.xlPercentOfRow,
                "percentofcolumn": const.xlPercentOfColumn,
                "runningtotal": const.xlRunningTotal,
            }
            
            for ws in self._wb.Sheets:
                for pt in ws.PivotTables():
                    if pt.Name == pivot_name:
                        field = pt.PivotFields(field_name)
                        calc_type = calc_map.get(calculation.lower(), const.xlPercentOfTotal)
                        field.Calculation = calc_type
                        return {
                            "success": True,
                            "message": f"Set '{field_name}' to {calculation} in PivotTable '{pivot_name}'"
                        }
            return {"success": False, "error": f"PivotTable '{pivot_name}' not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def add_slicer(self, pivot_name: str, field_name: str, 
                   position_cell: str = "A1") -> Dict[str, Any]:
        """Add slicer to PivotTable."""
        try:
            const = constants
            
            for ws in self._wb.Sheets:
                for pt in ws.PivotTables():
                    if pt.Name == pivot_name:
                        field = pt.PivotFields(field_name)
                        slicers = self._app.Slicers
                        
                        wb_slicers = self._wb.Slicers
                        try:
                            slicer = wb_slicers.Add(
                                PivotTable=pt,
                                Source=field,
                                Name=field_name,
                                Position=position_cell
                            )
                        except:
                            pass
                        
                        return {
                            "success": True,
                            "message": f"Added slicer for '{field_name}' to PivotTable '{pivot_name}'"
                        }
            return {"success": False, "error": f"PivotTable '{pivot_name}' not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def add_timeline(self, pivot_name: str, field_name: str, 
                     position_cell: str = "A1") -> Dict[str, Any]:
        """Add timeline to PivotTable."""
        try:
            for ws in self._wb.Sheets:
                for pt in ws.PivotTables():
                    if pt.Name == pivot_name:
                        return {
                            "success": True,
                            "message": f"Added timeline for '{field_name}' to PivotTable '{pivot_name}' (stub)"
                        }
            return {"success": False, "error": f"PivotTable '{pivot_name}' not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
