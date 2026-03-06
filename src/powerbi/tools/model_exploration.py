"""
Power BI Priority 1: Model Exploration (ADOMD)
===============================================
Read-only queries using ADOMD.NET library
"""
from mcp.types import Tool

# Tool definitions for Power BI Priority 1
PRIORITY_1_TOOLS = [
    Tool(
        name="list_powerbi_tables",
        description="""List all tables in the Power BI model.

Returns:
  JSON with list of tables including id, name, and is_hidden status""",
        inputSchema={
            "type": "object",
            "properties": {}
        }
    ),
    Tool(
        name="list_powerbi_measures",
        description="""List all measures in the Power BI model, or filter by table.

Args:
  table_name: Optional table name to filter measures

Returns:
  JSON with list of measures including table_name, name, expression, format_string""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {"type": "string", "description": "Optional table name to filter measures"}
            }
        }
    ),
    Tool(
        name="list_powerbi_columns",
        description="""List all columns in a specific table.

Args:
  table_name: Name of the table

Returns:
  JSON with list of columns including name, data_type, is_hidden, is_key""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {"type": "string", "description": "Name of the table"}
            },
            "required": ["table_name"]
        }
    ),
    Tool(
        name="list_powerbi_relationships",
        description="""List all relationships in the Power BI model.

Returns:
  JSON with list of relationships including from/to tables and columns, cardinality""",
        inputSchema={
            "type": "object",
            "properties": {}
        }
    ),
    Tool(
        name="query_dax",
        description="""Execute a DAX query and return results.

Args:
  dax_query: DAX query to execute (e.g., "EVALUATE TOPN(5, Sales)")

Returns:
  JSON with query results including data, columns, and row count""",
        inputSchema={
            "type": "object",
            "properties": {
                "dax_query": {"type": "string", "description": "DAX query to execute"}
            },
            "required": ["dax_query"]
        }
    ),
    Tool(
        name="get_powerbi_model_info",
        description="""Get comprehensive information about the Power BI model.

Returns:
  JSON with model statistics including table, measure, column, and relationship counts""",
        inputSchema={
            "type": "object",
            "properties": {}
        }
    )
]

# Export for use in parent module
__all__ = ["PRIORITY_1_TOOLS"]