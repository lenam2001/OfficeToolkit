"""
Excel Priority 1: Core Data Operations
======================================
"""
from mcp.types import Tool

# Tool definitions for Priority 1
PRIORITY_1_TOOLS = [
    Tool(
            name="get_excel_value",
            description="""Get value from an Excel cell.

    Args:
      sheet_name: Name of the worksheet
      cell_address: Cell address (e.g., "A1")
      filepath: Optional path to Excel file

    Returns:
      JSON with cell value""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Name of the worksheet"},
                    "cell_address": {"type": "string", "description": "Cell address (e.g., A1)"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "cell_address"]
            }
        ),

    Tool(
            name="set_excel_value",
            description="""Set value in an Excel cell.

    Args:
      sheet_name: Name of the worksheet
      cell_address: Cell address (e.g., "A1")
      value: Value to set
      filepath: Optional path to Excel file

    Returns:
      JSON with success status and message""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Name of the worksheet"},
                    "cell_address": {"type": "string", "description": "Cell address (e.g., A1)"},
                    "value": {"description": "Value to set"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "cell_address", "value"]
            }
        ),

    Tool(
            name="list_excel_sheets",
            description="""List all worksheets in Excel workbook.

    Args:
      filepath: Optional path to Excel file

    Returns:
      JSON with list of sheets""",
            inputSchema={
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                }
            }
        ),

    Tool(
            name="excel_get_range",
            description="""Get values from a range as 2D array.

    Args:
      sheet_name: Name of the worksheet
      range_address: Range address (e.g., "A1:D10")
      filepath: Optional path to Excel file

    Returns:
      JSON with data array, rows, and cols""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Name of the worksheet"},
                    "range_address": {"type": "string", "description": "Range address (e.g., A1:D10)"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "range_address"]
            }
        ),

    Tool(
            name="excel_set_range",
            description="""Set values to a range from 2D array.

    Args:
      sheet_name: Name of the worksheet
      start_cell: Starting cell (e.g., "A1")
      data: 2D array of values
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Name of the worksheet"},
                    "start_cell": {"type": "string", "description": "Starting cell (e.g., A1)"},
                    "data": {"type": "array", "items": {"type": "array"}, "description": "2D array of values"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "start_cell", "data"]
            }
        ),

    Tool(
            name="excel_create_sheet",
            description="""Create a new worksheet.

    Args:
      sheet_name: Name for the new sheet
      position: Where to add ("end" or "start")
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Name for the new sheet"},
                    "position": {"type": "string", "description": "Position: end or start", "default": "end"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name"]
            }
        ),

    Tool(
            name="excel_delete_sheet",
            description="""Delete a worksheet.

    Args:
      sheet_name: Name of the sheet to delete
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Name of the sheet to delete"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name"]
            }
        ),

    Tool(
            name="excel_named_range",
            description="""Create a named range.

    Args:
      name: Name for the range
      sheet_name: Sheet containing the range
      range_address: Range address
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Name for the range"},
                    "sheet_name": {"type": "string", "description": "Sheet containing the range"},
                    "range_address": {"type": "string", "description": "Range address"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["name", "sheet_name", "range_address"]
            }
        ),

    Tool(
            name="excel_find",
            description="""Find value in sheet or range.

    Args:
      sheet_name: Sheet to search in
      search_value: Value to find
      search_range: Optional range to search (searches entire sheet if None)
      filepath: Optional path to Excel file

    Returns:
      JSON with list of cell addresses where value was found""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Sheet to search in"},
                    "search_value": {"type": "string", "description": "Value to find"},
                    "search_range": {"type": "string", "description": "Optional range to search", "default": None},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "search_value"]
            }
        ),

    Tool(
            name="excel_replace",
            description="""Replace values in sheet or range.

    Args:
      sheet_name: Sheet to search in
      find_value: Value to find
      replace_value: Value to replace with
      search_range: Optional range to search (searches entire sheet if None)
      filepath: Optional path to Excel file

    Returns:
      JSON with success status and replacement count""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Sheet to search in"},
                    "find_value": {"type": "string", "description": "Value to find"},
                    "replace_value": {"type": "string", "description": "Value to replace with"},
                    "search_range": {"type": "string", "description": "Optional range to search", "default": None},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "find_value", "replace_value"]
            }
        ),

    Tool(
            name="excel_sort",
            description="""Sort a range by column.

    Args:
      sheet_name: Sheet containing the range
      range_address: Range to sort
      sort_by_column: Column number to sort by (1-indexed)
      order: Sort order ("asc" or "desc")
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Sheet containing the range"},
                    "range_address": {"type": "string", "description": "Range to sort"},
                    "sort_by_column": {"type": "integer", "description": "Column number to sort by (1-indexed)", "default": 1},
                    "order": {"type": "string", "description": "Sort order: asc or desc", "default": "asc"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "range_address"]
            }
        ),

    Tool(
            name="excel_filter",
            description="""Apply AutoFilter to range.

    Args:
      sheet_name: Sheet containing the range
      range_address: Range to filter
      column: Column number to filter (1-indexed)
      criteria: Filter criteria
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Sheet containing the range"},
                    "range_address": {"type": "string", "description": "Range to filter"},
                    "column": {"type": "integer", "description": "Column number to filter (1-indexed)"},
                    "criteria": {"type": "string", "description": "Filter criteria"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "range_address", "column", "criteria"]
            }
        )
]

# Export for use in parent module
__all__ = ["PRIORITY_1_TOOLS"]