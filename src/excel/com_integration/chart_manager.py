"""
Chart Manager
=============
Manage Chart operations.
"""

from typing import Dict, Any, Optional


class ChartManager:
    """Manage Chart operations."""
    
    def __init__(self, workbook, app):
        """
        Initialize with workbook and app objects.
        
        Args:
            workbook: Excel Workbook COM object
            app: Excel Application COM object
        """
        self._wb = workbook
        self._app = app
    
    def create_chart(self, sheet_name: str, data_range: str, 
                    chart_type: str = "column", chart_title: str = "", 
                    dest_cell: str = "E1") -> Dict[str, Any]:
        """Create a chart."""
        try:
            ws = self._wb.Sheets(sheet_name)
            src_range = ws.Range(data_range)
            
            # Chart type mapping
            chart_types = {
                "column": -4100,
                "bar": 57,
                "line": 4,
                "pie": 5,
                "area": 1,
            }
            
            chart_obj = ws.Shapes.AddChart2(
                Style=-1,
                XlChartType=chart_types.get(chart_type, -4100)
            )
            
            chart_obj.Chart.SetSourceData(src_range)
            
            if chart_title:
                chart_obj.Chart.HasTitle = True
                chart_obj.Chart.ChartTitle.Text = chart_title
            
            # Position chart
            dest_range = ws.Range(dest_cell)
            chart_obj.Left = dest_range.Left
            chart_obj.Top = dest_range.Top
            
            return {
                "success": True,
                "message": f"Created {chart_type} chart in {sheet_name}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def delete_chart(self, sheet_name: str, chart_name: str) -> Dict[str, Any]:
        """Delete a chart."""
        try:
            ws = self._wb.Sheets(sheet_name)
            for shape in ws.Shapes:
                if shape.Name == chart_name:
                    shape.Delete()
                    return {
                        "success": True,
                        "message": f"Deleted chart '{chart_name}' from {sheet_name}"
                    }
            return {"success": False, "error": f"Chart '{chart_name}' not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def list_charts(self, sheet_name: str) -> Dict[str, Any]:
        """List all charts in a sheet."""
        try:
            ws = self._wb.Sheets(sheet_name)
            charts = []
            for shape in ws.Shapes:
                if shape.Type == 3:  # msoChart
                    charts.append({
                        "name": shape.Name,
                        "chart_type": shape.Chart.ChartType,
                        "top": shape.Top,
                        "left": shape.Left,
                        "width": shape.Width,
                        "height": shape.Height
                    })
            
            return {
                "success": True,
                "charts": charts,
                "count": len(charts)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
