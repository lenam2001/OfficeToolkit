"""
Excel COM Client
================
Core COM connection manager for Excel automation.
"""

import os
from typing import Optional, Dict, Any

try:
    import win32com.client as win32
    from win32com.client import constants
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False


class ExcelClient:
    """Manage Excel COM connection and application lifecycle."""
    
    def __init__(self, filepath: Optional[str] = None, visible: bool = True, 
                 display_alerts: bool = False):
        """
        Initialize Excel COM connection.
        
        Args:
            filepath: Path to Excel file to open (optional)
            visible: Whether to show Excel window
            display_alerts: Whether to display Excel alerts
        """
        if not HAS_WIN32:
            raise Exception("pywin32 not installed. Run: pip install pywin32")
        
        try:
            self.app = win32.Dispatch("Excel.Application")
        except Exception as e:
            raise Exception(f"Could not connect to Excel: {e}")
        
        self.app.Visible = visible
        self.app.DisplayAlerts = display_alerts
        self._filepath = filepath
        
        if filepath and os.path.exists(filepath):
            self.wb = self.app.Workbooks.Open(filepath)
        else:
            if self.app.Workbooks.Count > 0:
                self.wb = self.app.ActiveWorkbook
            else:
                raise Exception("No Excel workbook is open and no file path provided")
    
    @property
    def application(self):
        """Get Excel Application object."""
        return self.app
    
    @property
    def workbook(self):
        """Get current Workbook object."""
        return self.wb
    
    @property
    def filepath(self) -> Optional[str]:
        """Get current workbook file path."""
        return self._filepath
    
    def save(self) -> Dict[str, Any]:
        """Save workbook."""
        try:
            self.wb.Save()
            return {"success": True, "message": "Workbook saved"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def close(self, save_changes: bool = True) -> None:
        """Close workbook and Excel application."""
        try:
            if self.wb:
                self.wb.Close(SaveChanges=save_changes)
            if self.app:
                self.app.Quit()
        except Exception as e:
            print(f"Error closing Excel: {e}")
    
    def run_vba(self, macro_name: str) -> Dict[str, Any]:
        """Run VBA macro."""
        try:
            self.app.Run(macro_name)
            return {
                "success": True,
                "message": f"Executed VBA macro '{macro_name}'"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def has_macro(self, macro_name: str) -> bool:
        """Check if a macro exists."""
        try:
            self.app.Run(macro_name)
            return True
        except:
            return False
    
    def refresh_all(self) -> Dict[str, Any]:
        """Refresh all queries and connections."""
        try:
            self.wb.RefreshAll()
            return {
                "success": True,
                "message": "Refreshed all queries and connections"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - ensures resources are cleaned up."""
        self.close(save_changes=True)
        return False
