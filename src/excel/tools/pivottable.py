"""
Excel Priority 5: PivotTable Enhancements
=========================================
"""
from mcp.types import Tool

# Tool definitions for Priority 5
PRIORITY_5_TOOLS = [
    Tool(
            name="create_pivot_table",
            description="""Create a PivotTable in Excel.

    Args:
      source_sheet: Name of the sheet containing source data
      source_range: Range of source data (e.g., "A1:D100")
      dest_sheet: Name of the sheet to create PivotTable in
      dest_cell: Starting cell for PivotTable
      pivot_name: Name of the PivotTable
      rows: List of column names for Rows
      columns: List of column names for Columns
      values: List of column names or objects {"field": "Name", "function": "sum/count"}
      filters: List of column names for Filters
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "source_sheet": {"type": "string", "description": "Source sheet name"},
                    "source_range": {"type": "string", "description": "Source range (e.g., A1:D100)"},
                    "dest_sheet": {"type": "string", "description": "Destination sheet name"},
                    "dest_cell": {"type": "string", "description": "Destination cell (e.g., A1)"},
                    "pivot_name": {"type": "string", "description": "PivotTable name"},
                    "rows": {"type": "array", "items": {"type": "string"}, "description": "Rows fields"},
                    "columns": {"type": "array", "items": {"type": "string"}, "description": "Columns fields"},
                    "values": {"type": "array", "items": {"type": "object"}, "description": "Values fields"},
                    "filters": {"type": "array", "items": {"type": "string"}, "description": "Filters fields"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["source_sheet", "source_range", "dest_sheet", "pivot_name"]
            }
        ),
    Tool(
            name="pivot_calculated_field",
            description="""Add a calculated field to a PivotTable.

    Args:
      pivot_name: Name of the PivotTable
      field_name: Name of the calculated field
      formula: Formula for the calculated field (e.g., "=Sales * 1.1")
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "pivot_name": {"type": "string", "description": "PivotTable name"},
                    "field_name": {"type": "string", "description": "Calculated field name"},
                    "formula": {"type": "string", "description": "Formula for calculated field"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["pivot_name", "field_name", "formula"]
            }
        ),
    Tool(
            name="pivot_group",
            description="""Group items in a PivotTable field.

    Args:
      pivot_name: Name of the PivotTable
      field_name: Name of the field to group
      start_value: Optional starting value for grouping
      end_value: Optional ending value for grouping
      interval: Optional grouping interval
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "pivot_name": {"type": "string", "description": "PivotTable name"},
                    "field_name": {"type": "string", "description": "Field name to group"},
                    "start_value": {"type": "number", "description": "Optional starting value"},
                    "end_value": {"type": "number", "description": "Optional ending value"},
                    "interval": {"type": "number", "description": "Optional grouping interval"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["pivot_name", "field_name"]
            }
        ),
    Tool(
            name="pivot_show_values_as",
            description="""Change how values are displayed in a PivotTable (e.g., % of total).

    Args:
      pivot_name: Name of the PivotTable
      field_name: Name of the value field
      calculation: Calculation type (e.g., "percentOfRowTotal", "percentOfColumnTotal")
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "pivot_name": {"type": "string", "description": "PivotTable name"},
                    "field_name": {"type": "string", "description": "Value field name"},
                    "calculation": {"type": "string", "description": "Calculation type"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["pivot_name", "field_name", "calculation"]
            }
        ),
    Tool(
            name="pivot_add_slicer",
            description="""Add a slicer to a PivotTable.

    Args:
      pivot_name: Name of the PivotTable
      field_name: Name of the field to create slicer for
      position_cell: Optional cell where slicer should be placed (default: "A1")
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "pivot_name": {"type": "string", "description": "PivotTable name"},
                    "field_name": {"type": "string", "description": "Field name for slicer"},
                    "position_cell": {"type": "string", "description": "Optional cell position", "default": "A1"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["pivot_name", "field_name"]
            }
        ),
    Tool(
            name="pivot_add_timeline",
            description="""Add a timeline slicer to a PivotTable (for date fields).

    Args:
      pivot_name: Name of the PivotTable
      date_field: Name of the date field
      position_cell: Optional cell where timeline should be placed (default: "A1")
      filepath: Optional path to Excel file

    Returns:
      JSON with success status""",
            inputSchema={
                "type": "object",
                "properties": {
                    "pivot_name": {"type": "string", "description": "PivotTable name"},
                    "date_field": {"type": "string", "description": "Date field name"},
                    "position_cell": {"type": "string", "description": "Optional cell position", "default": "A1"},
                    "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
                },
                "required": ["pivot_name", "date_field"]
            }
        )
]

# Export for use in parent module
__all__ = ["PRIORITY_5_TOOLS"]
