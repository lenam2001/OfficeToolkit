"""
Validation Manager
==================
Manage Data Validation and Conditional Formatting.
"""

from typing import Dict, Any, List, Optional


class ValidationManager:
    """Manage data validation and conditional formatting."""
    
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
    
    def add_data_validation(self, sheet_name: str, range_address: str,
                           validation_type: str, formula: str = None,
                           values: list = None) -> Dict[str, Any]:
        """Add data validation to range."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            target_range = ws.Range(range_address)
            
            # Clear existing validation
            target_range.Validation.Delete()
            
            if validation_type == "list":
                if values:
                    list_str = ",".join(str(v) for v in values)
                    target_range.Validation.Add(
                        Type=3,  # xlValidateList
                        AlertStyle=1,  # xlValidAlertStop
                        Operator=1,  # xlBetween
                        Formula1=list_str
                    )
                elif formula:
                    target_range.Validation.Add(
                        Type=3,
                        AlertStyle=1,
                        Formula1=formula
                    )
            
            elif validation_type == "number":
                target_range.Validation.Add(
                    Type=1,  # xlValidateNumber
                    AlertStyle=1,
                    Formula1=formula
                )
            
            elif validation_type == "date":
                target_range.Validation.Add(
                    Type=4,  # xlValidateDate
                    AlertStyle=1,
                    Formula1=formula
                )
            
            elif validation_type == "custom":
                target_range.Validation.Add(
                    Type=7,  # xlValidateCustom
                    AlertStyle=1,
                    Formula1=formula
                )
            
            return {
                "success": True,
                "message": f"Added {validation_type} validation to {sheet_name}!{range_address}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def clear_validation(self, sheet_name: str, range_address: str) -> Dict[str, Any]:
        """Clear data validation from range."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            target_range = ws.Range(range_address)
            target_range.Validation.Delete()
            
            return {
                "success": True,
                "message": f"Cleared validation from {sheet_name}!{range_address}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def add_conditional_format(self, sheet_name: str, range_address: str,
                              format_type: str, criteria: dict = None) -> Dict[str, Any]:
        """Add conditional formatting to a range."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            target_range = ws.Range(range_address)
            
            if format_type == "color_scale":
                target_range.FormatConditions.AddColorScale(ColorScaleType=2)
                
            elif format_type == "data_bar":
                target_range.FormatConditions.AddDatabar()
                
            elif format_type == "icon_set":
                target_range.FormatConditions.AddIconSetCondition()
                
            elif format_type == "highlight":
                operator = criteria.get("operator", 1)
                value = criteria.get("value", 0)
                color = criteria.get("color", 255)
                
                fc = target_range.FormatConditions.Add(
                    Type=1,  # xlCellValue
                    Operator=operator,
                    Formula1=str(value)
                )
                fc.Interior.Color = color
            
            return {
                "success": True,
                "message": f"Added {format_type} conditional format to {sheet_name}!{range_address}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def clear_conditional_formats(self, sheet_name: str, range_address: str) -> Dict[str, Any]:
        """Clear all conditional formats from range."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            target_range = ws.Range(range_address)
            target_range.FormatConditions.Delete()
            
            return {
                "success": True,
                "message": f"Cleared conditional formats from {sheet_name}!{range_address}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def add_comment(self, sheet_name: str, cell_address: str,
                   comment_text: str) -> Dict[str, Any]:
        """Add comment to cell."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            cell = ws.Range(cell_address)
            
            # Delete existing comment if any
            try:
                cell.Comment.Delete()
            except:
                pass
            
            # Add new comment
            cell.AddComment(Text=comment_text)
            
            return {
                "success": True,
                "message": f"Added comment to {sheet_name}!{cell_address}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def delete_comment(self, sheet_name: str, cell_address: str) -> Dict[str, Any]:
        """Delete comment from cell."""
        try:
            ws = self._get_sheet(sheet_name)
            if not ws:
                return {"success": False, "error": f"Sheet '{sheet_name}' not found"}
            
            cell = ws.Range(cell_address)
            
            try:
                cell.Comment.Delete()
                return {
                    "success": True,
                    "message": f"Deleted comment from {sheet_name}!{cell_address}"
                }
            except:
                return {
                    "success": False,
                    "error": f"No comment found at {sheet_name}!{cell_address}"
                }
        except Exception as e:
            return {"success": False, "error": str(e)}
