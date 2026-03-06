"""
Excel Priority 2: Visualization & Reporting
==========================================
"""
from mcp.types import Tool

# Tool definitions for Priority 2
PRIORITY_2_TOOLS = [
    Tool(
            name="excel_conditional_format",
            description="""Add conditional formatting to a range.

    Args:
      sheet_name: Name of the worksheet
      range_address: Range to format
      format_type: Type (color_scale, data_bar, icon_set, highlight)
      criteria: Dict with operator, value, color for highlight type
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Name of the worksheet"},
                    "range_address": {"type": "string", "description": "Range to format"},
                    "format_type": {"type": "string", "description": "Type: color_scale, data_bar, icon_set, highlight"},
                    "criteria": {"type": "object", "description": "Criteria for highlight type"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "range_address", "format_type"]
            }
        ),

    Tool(
            name="excel_export_pdf",
            description="""Export workbook or sheet to PDF.

    Args:
      output_path: Path for the PDF file
      sheet_name: Optional sheet to export (whole workbook if None)
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "output_path": {"type": "string", "description": "Path for the PDF file"},
                    "sheet_name": {"type": "string", "description": "Optional sheet to export", "default": None},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["output_path"]
            }
        ),

    Tool(
            name="excel_create_chart",
            description="""Create a chart.

    Args:
      sheet_name: Sheet containing data
      data_range: Range of source data
      chart_type: Type (column, bar, line, pie, area)
      chart_title: Optional title
      dest_cell: Where to place the chart
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Sheet containing data"},
                    "data_range": {"type": "string", "description": "Range of source data"},
                    "chart_type": {"type": "string", "description": "Type: column, bar, line, pie, area", "default": "column"},
                    "chart_title": {"type": "string", "description": "Optional title", "default": ""},
                    "dest_cell": {"type": "string", "description": "Where to place the chart", "default": "E1"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "data_range"]
            }
        ),

    Tool(
            name="excel_format_cell",
            description="""Format cell or range (font, fill, borders).

    Args:
      sheet_name: Sheet containing the range
      range_address: Range to format
      font_dict: Optional font settings {bold, size, color, name}
      fill_dict: Optional fill settings {color}
      border_dict: Optional border settings {style, color}
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Sheet containing the range"},
                    "range_address": {"type": "string", "description": "Range to format"},
                    "font_dict": {"type": "object", "description": "Font settings", "default": {}},
                    "fill_dict": {"type": "object", "description": "Fill settings", "default": {}},
                    "border_dict": {"type": "object", "description": "Border settings", "default": {}},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "range_address"]
            }
        ),

    Tool(
            name="excel_data_validation",
            description="""Add data validation to range.

    Args:
      sheet_name: Sheet containing the range
      range_address: Range to add validation to
      validation_type: Type (list, number, date, custom)
      formula: Formula for validation (optional if values provided)
      values: List of values for list validation
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Sheet containing the range"},
                    "range_address": {"type": "string", "description": "Range to add validation to"},
                    "validation_type": {"type": "string", "description": "Type: list, number, date, custom"},
                    "formula": {"type": "string", "description": "Formula for validation", "default": None},
                    "values": {"type": "array", "items": {"type": "string"}, "description": "List of values", "default": None},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "range_address", "validation_type"]
            }
        ),

    Tool(
            name="excel_add_comment",
            description="""Add comment to cell.

    Args:
      sheet_name: Sheet containing the cell
      cell_address: Cell address
      comment_text: Comment text
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_name": {"type": "string", "description": "Sheet containing the cell"},
                    "cell_address": {"type": "string", "description": "Cell address"},
                    "comment_text": {"type": "string", "description": "Comment text"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["sheet_name", "cell_address", "comment_text"]
            }
        )
]

# Export for use in parent module
__all__ = ["PRIORITY_2_TOOLS"]