"""
Excel Priority 7: Advanced Features
===================================
"""
from mcp.types import Tool

# Tool definitions for Priority 7
PRIORITY_7_TOOLS = [
    Tool(
            name="set_excel_formula",
            description="""Set an Excel formula (including Office 365 functions).

    Args:
      sheet_name: Name of the worksheet
      cell_address: Cell address (e.g., "A1")
      formula: Excel formula (e.g., "=XLOOKUP(...)")
      filepath: Optional path to Excel file

    Returns:
      JSON with success status and message""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Name of the worksheet"},
                    "cell_address": {"type": "string", "description": "Cell address (e.g., A1)"},
                    "formula": {"type": "string", "description": "Excel formula"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "cell_address", "formula"]
            }
        ),

    Tool(
            name="run_excel_vba",
            description="""Run a VBA macro in Excel.

    Args:
      macro_name: Name of the VBA macro
      filepath: Optional path to Excel file

    Returns:
      JSON with success status and message""",
            inputSchema={
                "type": "object",
                "properties": {
                    "macro_name": {"type": "string", "description": "Name of the VBA macro"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["macro_name"]
            }
        ),

    Tool(
            name="refresh_excel_all",
            description="""Refresh all queries and connections in Excel.

    Args:
      filepath: Optional path to Excel file

    Returns:
      JSON with success status and message""",
            inputSchema={
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                }
            }
        ),

    Tool(
            name="excel_import_data",
            description="""Import data from various sources using Power Query M language.

    Supported file types: CSV, JSON, Excel (.xlsx, .xls, .xlsm), XML, Text
    Creates a Power Query that can be refreshed and modified in Excel.

    Args:
      source_path: Path to the source data file
      query_name: Optional name for the Power Query (auto-generated if not provided)
      file_type: Optional file type (csv, json, excel, xml, text) - auto-detected from extension if not provided
      filepath: Optional path to target Excel file (uses active workbook if None)

    Returns:
      JSON with success status, query name, and M code for verification

    Example:
      {
        "source_path": "C:\\data\\sales.csv",
        "query_name": "SalesData",
        "file_type": "csv"
      }
    """,
            inputSchema={
                "type": "object",
                "properties": {
                    "source_path": {"type": "string", "description": "Path to the source data file"},
                    "query_name": {"type": "string", "description": "Optional name for the Power Query"},
                    "file_type": {"type": "string", "description": "Optional file type: csv, json, excel, xml, text", "enum": ["csv", "json", "excel", "xml", "text"]},
                    "filepath": {"type": "string", "description": "Optional target Excel file path"}
                },
                "required": ["source_path"]
            }
        ),

    Tool(
            name="analysis_data_table",
            description="""Create a data table (what-if analysis) in Excel.

    Args:
      sheet_name: Name of the worksheet
      formula_cell: Cell containing the formula to analyze
      input1_cell: First input cell to vary
      input2_cell: Optional second input cell to vary
      row_values: Optional list of values for row input cell
      column_values: Optional list of values for column input cell
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Worksheet name"},
                    "formula_cell": {"type": "string", "description": "Cell containing formula"},
                    "input1_cell": {"type": "string", "description": "First input cell"},
                    "input2_cell": {"type": "string", "description": "Optional second input cell"},
                    "row_values": {"type": "array", "items": {"type": "number"}, "description": "Optional row input values"},
                    "column_values": {"type": "array", "items": {"type": "number"}, "description": "Optional column input values"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "formula_cell", "input1_cell"]
            }
        ),

    Tool(
            name="analysis_goal_seek",
            description="""Perform goal seek analysis in Excel.

    Args:
      sheet_name: Name of the worksheet
      set_cell: Cell to set to a specific value
      to_value: Target value
      by_changing_cell: Cell to change to achieve goal
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Worksheet name"},
                    "set_cell": {"type": "string", "description": "Cell to set"},
                    "to_value": {"type": "number", "description": "Target value"},
                    "by_changing_cell": {"type": "string", "description": "Cell to change"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "set_cell", "to_value", "by_changing_cell"]
            }
        ),

    Tool(
            name="analysis_solver",
            description="""Run Excel Solver to optimize a formula.

    Args:
      sheet_name: Name of the worksheet
      objective_cell: Cell containing objective formula
      objective: Optimization goal ("max", "min", "value")
      by_changing_cells: Cells to change (comma-separated or list)
      constraints: Optional list of constraints
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Worksheet name"},
                    "objective_cell": {"type": "string", "description": "Objective cell"},
                    "objective": {"type": "string", "description": "Optimization goal", "enum": ["max", "min", "value"], "default": "max"},
                    "by_changing_cells": {"type": "string", "description": "Cells to change (comma-separated)"},
                    "constraints": {"type": "array", "items": {"type": "string"}, "description": "Optional constraints"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "objective_cell"]
            }
        ),

    Tool(
            name="excel_protect_sheet",
            description="""Protect a worksheet with a password.

    Args:
      sheet_name: Name of the worksheet
      password: Optional password (if empty, protection without password)
      protect_contents: Protect contents (default: True)
      protect_objects: Protect objects (default: True)
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Worksheet name"},
                    "password": {"type": "string", "description": "Optional password"},
                    "protect_contents": {"type": "boolean", "description": "Protect contents", "default": True},
                    "protect_objects": {"type": "boolean", "description": "Protect objects", "default": True},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name"]
            }
        ),

    Tool(
            name="excel_protect_workbook",
            description="""Protect workbook structure or windows.

    Args:
      password: Optional password
      protect_structure: Protect workbook structure (default: True)
      protect_windows: Protect workbook windows (default: False)
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "password": {"type": "string", "description": "Optional password"},
                    "protect_structure": {"type": "boolean", "description": "Protect structure", "default": True},
                    "protect_windows": {"type": "boolean", "description": "Protect windows", "default": False},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                }
            }
        ),

    Tool(
            name="excel_merge_cells",
            description="""Merge cells in a worksheet.

    Args:
      sheet_name: Name of the worksheet
      range_address: Range to merge (e.g., "A1:B2")
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Worksheet name"},
                    "range_address": {"type": "string", "description": "Range to merge"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "range_address"]
            }
        ),

    Tool(
            name="excel_freeze_panes",
            description="""Freeze panes in a worksheet.

    Args:
      sheet_name: Name of the worksheet
      cell_address: Cell address where to freeze (e.g., "B2") - freezes above and left
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Worksheet name"},
                    "cell_address": {"type": "string", "description": "Cell address to freeze"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "cell_address"]
            }
        ),

    Tool(
            name="excel_autofit",
            description="""Autofit column widths and row heights in a range.

    Args:
      sheet_name: Name of the worksheet
      range_address: Optional range to autofit (autofits entire sheet if not specified)
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Worksheet name"},
                    "range_address": {"type": "string", "description": "Optional range to autofit"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name"]
            }
        )
]

# Export for use in parent module
__all__ = ["PRIORITY_7_TOOLS"]