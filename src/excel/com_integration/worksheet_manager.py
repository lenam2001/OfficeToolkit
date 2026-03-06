"""
Worksheet Manager
=================
Manage Excel worksheet operations.
"""

from typing import Dict, Any, Optional


class WorksheetManager:
    """Manage worksheet-level operations."""
    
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

    def list_sheets(self) -> Dict[str, Any]:
        """List all worksheets in the workbook."""
        try:
            sheets = []
            for i, sheet in enumerate(self._wb.Sheets, 1):
                sheets.append({
                    "name": sheet.Name,
                    "visible": sheet.Visible == -1,  # xlSheetVisible = -1
                    "index": i
                })

            return {
                "success": True,
                "sheets": sheets,
                "count": len(sheets)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def create_sheet(self, sheet_name: str, position: str = "end") -> Dict[str, Any]:
        """Create a new worksheet."""
        try:
            # Check if sheet already exists
            for sheet in self._wb.Sheets:
                if sheet.Name == sheet_name:
                    return {
                        "success": False, 
                        "error": f"Sheet '{sheet_name}' already exists"
                    }
            
            if position == "end":
                new_sheet = self._wb.Sheets.Add(
                    After=self._wb.Sheets(self._wb.Sheets.Count)
                )
            else:
                new_sheet = self._wb.Sheets.Add(Before=self._wb.Sheets(1))
            
            new_sheet.Name = sheet_name
            
            return {
                "success": True,
                "message": f"Created sheet '{sheet_name}'"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def delete_sheet(self, sheet_name: str) -> Dict[str, Any]:
        """Delete a worksheet."""
        try:
            for sheet in self._wb.Sheets:
                if sheet.Name == sheet_name:
                    sheet.Delete()
                    return {
                        "success": True,
                        "message": f"Deleted sheet '{sheet_name}'"
                    }
            
            return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def rename_sheet(self, old_name: str, new_name: str) -> Dict[str, Any]:
        """Rename a worksheet."""
        try:
            sheet = self._get_sheet(old_name)
            if not sheet:
                return {
                    "success": False, 
                    "error": f"Sheet '{old_name}' not found"
                }
            
            sheet.Name = new_name
            return {
                "success": True,
                "message": f"Renamed sheet '{old_name}' to '{new_name}'"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def hide_sheet(self, sheet_name: str) -> Dict[str, Any]:
        """Hide a worksheet."""
        try:
            sheet = self._get_sheet(sheet_name)
            if not sheet:
                return {
                    "success": False, 
                    "error": f"Sheet '{sheet_name}' not found"
                }
            
            sheet.Visible = 2  # xlSheetVeryHidden
            return {
                "success": True,
                "message": f"Hidden sheet '{sheet_name}'"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def unhide_sheet(self, sheet_name: str) -> Dict[str, Any]:
        """Unhide a worksheet."""
        try:
            sheet = self._get_sheet(sheet_name)
            if not sheet:
                return {
                    "success": False, 
                    "error": f"Sheet '{sheet_name}' not found"
                }
            
            sheet.Visible = -1  # xlSheetVisible
            return {
                "success": True,
                "message": f"Unhidden sheet '{sheet_name}'"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def protect_sheet(self, sheet_name: str, password: str = None,
                     protect_contents: bool = True, 
                     protect_objects: bool = True) -> Dict[str, Any]:
        """Protect worksheet."""
        try:
            sheet = self._get_sheet(sheet_name)
            if not sheet:
                return {
                    "success": False, 
                    "error": f"Sheet '{sheet_name}' not found"
                }
            
            sheet.Protect(
                Password=password, 
                DrawingObjects=protect_objects, 
                Contents=protect_contents, 
                Scenarios=True
            )
            
            return {
                "success": True,
                "message": f"Protected sheet '{sheet_name}'"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def unprotect_sheet(self, sheet_name: str, password: str = None) -> Dict[str, Any]:
        """Unprotect worksheet."""
        try:
            sheet = self._get_sheet(sheet_name)
            if not sheet:
                return {
                    "success": False, 
                    "error": f"Sheet '{sheet_name}' not found"
                }
            
            sheet.Unprotect(Password=password)
            return {
                "success": True,
                "message": f"Unprotected sheet '{sheet_name}'"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def copy_sheet(self, sheet_name: str, new_name: str = None) -> Dict[str, Any]:
        """Copy a worksheet."""
        try:
            sheet = self._get_sheet(sheet_name)
            if not sheet:
                return {
                    "success": False, 
                    "error": f"Sheet '{sheet_name}' not found"
                }
            
            new_sheet = sheet.Copy(After=sheet)
            if new_name:
                new_sheet.Name = new_name
            
            return {
                "success": True,
                "message": f"Copied sheet '{sheet_name}' to '{new_sheet.Name}'"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def move_sheet(self, sheet_name: str, position: int) -> Dict[str, Any]:
        """Move worksheet to position."""
        try:
            sheet = self._get_sheet(sheet_name)
            if not sheet:
                return {
                    "success": False, 
                    "error": f"Sheet '{sheet_name}' not found"
                }
            
            sheet.Move(Before=self._wb.Sheets(position))
            return {
                "success": True,
                "message": f"Moved sheet '{sheet_name}' to position {position}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
