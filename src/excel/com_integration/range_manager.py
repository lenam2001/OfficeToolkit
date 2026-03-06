"""
Range Manager
=============
Manage Excel range/cell operations.
"""

from typing import Dict, Any, List, Optional, Union


class RangeManager:
    """Manage range and cell operations."""
    
    def __init__(self, workbook):
        """
        Initialize with workbook object.
        
        Args:
            workbook: Excel Workbook COM object
        """
        self._wb = workbook
    
    def _get_sheet(self, sheet_name: str):
        """Get worksheet by name."""
        try:
            return self._wb.Sheets(sheet_name)
        except Exception:
            return None
    
    def get_value(self, sheet_name: str, cell_address: str) -> Dict[str, Any]:
        """Get cell value."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            value = ws.Range(cell_address).Value
            
            return {
                "success": True,
                "value": value,
                "sheet": sheet_name,
                "cell": cell_address
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def set_value(self, sheet_name: str, cell_address: str, 
                 value: Any) -> Dict[str, Any]:
        """Set cell value."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            ws.Range(cell_address).Value = value
            
            return {
                "success": True,
                "message": f"Set value in {sheet_name}!{cell_address}",
                "value": value
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def set_formula(self, sheet_name: str, cell_address: str, 
                   formula: str) -> Dict[str, Any]:
        """Set Excel formula."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            ws.Range(cell_address).Formula = formula
            
            return {
                "success": True,
                "message": f"Set formula in {sheet_name}!{cell_address}",
                "formula": formula
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_range(self, sheet_name: str, range_address: str) -> Dict[str, Any]:
        """Get values from a range as 2D array."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            data = ws.Range(range_address).Value
            
            # Convert to list of lists if it's a tuple
            if isinstance(data, tuple):
                data = [list(row) if isinstance(row, tuple) else [row] for row in data]
            elif data is not None:
                data = [[data]]
            else:
                data = []
            
            return {
                "success": True,
                "data": data,
                "rows": len(data),
                "cols": len(data[0]) if data else 0
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def set_range(self, sheet_name: str, start_cell: str, 
                 data: List[List[Any]]) -> Dict[str, Any]:
        """Set values to a range from 2D array."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            rows = len(data)
            cols = len(data[0]) if data else 0
            
            # Calculate end cell
            start_range = ws.Range(start_cell)
            end_range = start_range.Offset(rows - 1, cols - 1)
            target_range = ws.Range(start_range, end_range)
            
            target_range.Value = data
            
            return {
                "success": True,
                "message": f"Set {rows}x{cols} data starting at {sheet_name}!{start_cell}",
                "rows": rows,
                "cols": cols
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def add_named_range(self, name: str, sheet_name: str, 
                       range_address: str) -> Dict[str, Any]:
        """Create a named range."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            ref_range = ws.Range(range_address)
            
            # Check if name already exists and delete it
            try:
                self._wb.Names(name).Delete()
            except:
                pass
            
            self._wb.Names.Add(Name=name, RefersTo=ref_range)
            
            return {
                "success": True,
                "message": f"Created named range '{name}' -> {sheet_name}!{range_address}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def find_value(self, sheet_name: str, search_value: str, 
                  search_range: str = None) -> Dict[str, Any]:
        """Find value in sheet or range."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            if search_range:
                search_area = ws.Range(search_range)
            else:
                search_area = ws.UsedRange
            
            matches = []
            first_cell = search_area.Find(
                What=search_value, 
                LookIn=-4163  # xlValues
            )
            
            if first_cell:
                first_address = first_cell.Address
                matches.append(first_address)
                
                # Find all occurrences
                while True:
                    next_cell = search_area.FindNext(After=first_cell)
                    if not next_cell or next_cell.Address == first_address:
                        break
                    matches.append(next_cell.Address)
                    first_cell = next_cell
            
            return {
                "success": True,
                "matches": matches,
                "count": len(matches)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def replace_value(self, sheet_name: str, find_value: str, 
                     replace_value: str, search_range: str = None) -> Dict[str, Any]:
        """Replace values in sheet or range."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            if search_range:
                target_range = ws.Range(search_range)
            else:
                target_range = ws.UsedRange
            
            # Replace all occurrences
            result = target_range.Replace(
                What=find_value,
                Replacement=replace_value,
                LookAt=2,  # xlPart
                SearchOrder=1,  # xlByRows
                MatchCase=False
            )
            
            return {
                "success": True,
                "message": f"Replaced '{find_value}' with '{replace_value}'",
                "replaced": result
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def sort_range(self, sheet_name: str, range_address: str,
                  sort_by_column: int = 1, order: str = "asc") -> Dict[str, Any]:
        """Sort a range by column."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            target_range = ws.Range(range_address)
            
            # Get the column to sort by (1-indexed)
            first_cell = target_range.Cells(1, sort_by_column)
            
            sort_order = 1 if order == "asc" else 2  # xlAscending=1, xlDescending=2
            
            target_range.Sort(
                Key1=first_cell,
                Order1=sort_order,
                Header=1,  # xlYes (has header row)
                Orientation=1  # xlTopToBottom
            )
            
            return {
                "success": True,
                "message": f"Sorted {sheet_name}!{range_address} by column {sort_by_column} ({order})"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def apply_filter(self, sheet_name: str, range_address: str,
                    column: int, criteria: str) -> Dict[str, Any]:
        """Apply AutoFilter to range."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            target_range = ws.Range(range_address)
            
            # Enable AutoFilter if not already enabled
            if not ws.AutoFilterMode:
                target_range.AutoFilter()
            
            # Apply filter to specific column
            target_range.AutoFilter(Field=column, Criteria1=criteria)
            
            return {
                "success": True,
                "message": f"Applied filter to column {column}: {criteria}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def clear_filter(self, sheet_name: str) -> Dict[str, Any]:
        """Clear all filters from sheet."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            if ws.AutoFilterMode:
                ws.AutoFilterMode = False
            
            return {
                "success": True,
                "message": f"Cleared all filters from '{sheet_name}'"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
