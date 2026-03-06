"""
Workbook Manager
================
Manage Excel workbook operations.
"""

from typing import Dict, Any, List
from dataclasses import dataclass
from ..models import WorkbookInfo


@dataclass
class SheetInfo:
    """Information about a worksheet."""
    name: str
    visible: bool
    index: int


class WorkbookManager:
    """Manage workbook-level operations."""
    
    def __init__(self, workbook):
        """
        Initialize with workbook object.
        
        Args:
            workbook: Excel Workbook COM object
        """
        self._wb = workbook
    
    @property
    def workbook(self):
        """Get underlying workbook object."""
        return self._wb
    
    def get_info(self) -> WorkbookInfo:
        """Get workbook information."""
        try:
            return WorkbookInfo(
                name=self._wb.Name,
                full_name=self._wb.FullName,
                path=self._wb.Path,
                sheet_count=self._wb.Sheets.Count,
                saved=self._wb.Saved
            )
        except Exception as e:
            raise Exception(f"Failed to get workbook info: {e}")
    
    def list_sheets(self) -> Dict[str, Any]:
        """List all worksheets."""
        try:
            sheets = []
            for i, sheet in enumerate(self._wb.Sheets, 1):
                sheets.append({
                    "name": sheet.Name,
                    "visible": sheet.Visible,
                    "index": i
                })
            
            return {
                "success": True,
                "sheets": sheets,
                "count": len(sheets)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def protect(self, password: str = None, protect_structure: bool = True, 
                protect_windows: bool = False) -> Dict[str, Any]:
        """Protect workbook structure."""
        try:
            self._wb.Protect(
                Password=password, 
                Structure=protect_structure, 
                Windows=protect_windows
            )
            return {
                "success": True,
                "message": "Workbook protected"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def unprotect(self, password: str = None) -> Dict[str, Any]:
        """Unprotect workbook."""
        try:
            self._wb.Unprotect(Password=password)
            return {
                "success": True,
                "message": "Workbook unprotected"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def export_pdf(self, output_path: str) -> Dict[str, Any]:
        """Export workbook to PDF."""
        try:
            self._wb.ExportAsFixedFormat(
                Type=0,  # xlTypePDF
                Filename=output_path,
                Quality=0  # xlQualityStandard
            )
            return {
                "success": True,
                "message": f"Exported to PDF: {output_path}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def refresh_all_connections(self) -> Dict[str, Any]:
        """Refresh all data connections."""
        try:
            self._wb.RefreshAll()
            return {
                "success": True,
                "message": "All connections refreshed"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def save(self) -> Dict[str, Any]:
        """Save the workbook."""
        try:
            self._wb.Save()
            return {
                "success": True,
                "message": "Workbook saved"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
