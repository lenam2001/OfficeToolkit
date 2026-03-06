"""
Power BI Priority 2: Measure Operations (TOM)
==============================================
Write operations using TOM (Tabular Object Model) via pythonnet
"""
from mcp.types import Tool

# Tool definitions for Power BI Priority 2
PRIORITY_2_TOOLS = [
    Tool(
        name="create_dax_measure",
        description="""Create or update a DAX measure in Power BI Desktop using TMSL.

Args:
  table_name: Name of the table
  measure_name: Name of the measure
  dax_expression: DAX expression
  format_string: Format string (default: "#,##0")
  description: Optional description

Returns:
  JSON with result of the TMSL operation.""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {"type": "string", "description": "Name of the table"},
                "measure_name": {"type": "string", "description": "Name of the measure"},
                "dax_expression": {"type": "string", "description": "DAX expression"},
                "format_string": {"type": "string", "description": "Format string", "default": "#,##0"},
                "description": {"type": "string", "description": "Optional description", "default": ""}
            },
            "required": ["table_name", "measure_name", "dax_expression"]
        }
    ),
    Tool(
        name="delete_dax_measure",
        description="""Delete a DAX measure from Power BI Desktop using TMSL.

Args:
  table_name: Name of the table
  measure_name: Name of the measure to delete

Returns:
  JSON with result of the TMSL operation.""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {"type": "string", "description": "Name of the table"},
                "measure_name": {"type": "string", "description": "Name of the measure"}
            },
            "required": ["table_name", "measure_name"]
        }
    )
]

# Export for use in parent module
__all__ = ["PRIORITY_2_TOOLS"]