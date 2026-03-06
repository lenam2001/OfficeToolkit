"""
Power BI Priority 3: Basic Operations (TMSL Commands)
======================================================
Write operations using TMSL for basic Power BI model operations
"""

from mcp.types import Tool

# Tool definitions for Power BI Priority 3 - Basic TMSL Operations
PRIORITY_3_TOOLS = [
    Tool(
        name="update_dax_measure",
        description="""Update or create a DAX measure using TMSL createOrReplace.

Args:
  table_name: Name of the table containing the measure
  measure_name: Name of the measure to update/create
  dax_expression: New DAX expression for the measure
  format_string: Format string for display (default: "#,##0")
  description: Optional description for the measure

Returns:
  JSON with result of the TMSL operation.""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {"type": "string", "description": "Name of the table"},
                "measure_name": {
                    "type": "string",
                    "description": "Name of the measure",
                },
                "dax_expression": {"type": "string", "description": "DAX expression"},
                "format_string": {
                    "type": "string",
                    "description": "Format string",
                    "default": "#,##0",
                },
                "description": {
                    "type": "string",
                    "description": "Optional description",
                    "default": "",
                },
            },
            "required": ["table_name", "measure_name", "dax_expression"],
        },
    ),
    Tool(
        name="create_calculated_column",
        description="""Create a calculated column in a Power BI table.

Args:
  table_name: Name of the table
  column_name: Name of the new calculated column
  dax_expression: DAX expression for the calculated column

Returns:
  JSON with result of the TMSL operation.""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {"type": "string", "description": "Name of the table"},
                "column_name": {"type": "string", "description": "Name of the column"},
                "dax_expression": {"type": "string", "description": "DAX expression"},
            },
            "required": ["table_name", "column_name", "dax_expression"],
        },
    ),
    Tool(
        name="delete_column",
        description="""Delete a column from a Power BI table.

Args:
  table_name: Name of the table
  column_name: Name of the column to delete

Returns:
  JSON with result of the TMSL operation.""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {"type": "string", "description": "Name of the table"},
                "column_name": {"type": "string", "description": "Name of the column"},
            },
            "required": ["table_name", "column_name"],
        },
    ),
    Tool(
        name="update_calculated_column",
        description="""Update a calculated column in a Power BI table.

Args:
  table_name: Name of the table
  column_name: Name of the calculated column to update
  dax_expression: New DAX expression for the column

Returns:
  JSON with result of the TMSL operation.""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {"type": "string", "description": "Name of the table"},
                "column_name": {"type": "string", "description": "Name of the column"},
                "dax_expression": {"type": "string", "description": "DAX expression"},
            },
            "required": ["table_name", "column_name", "dax_expression"],
        },
    ),
    Tool(
        name="create_relationship",
        description="""Create a relationship between two tables.

Args:
  name: Name of the relationship
  from_table: Source table name
  from_column: Source column name
  to_table: Target table name
  to_column: Target column name

Returns:
  JSON with result of the TMSL operation.""",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Name of the relationship"},
                "from_table": {"type": "string", "description": "Source table name"},
                "from_column": {"type": "string", "description": "Source column name"},
                "to_table": {"type": "string", "description": "Target table name"},
                "to_column": {"type": "string", "description": "Target column name"},
            },
            "required": ["name", "from_table", "from_column", "to_table", "to_column"],
        },
    ),
    Tool(
        name="delete_relationship",
        description="""Delete a relationship from the model.

Args:
  name: Name of the relationship to delete

Returns:
  JSON with result of the TMSL operation.""",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Name of the relationship"}
            },
            "required": ["name"],
        },
    ),
    Tool(
        name="update_relationship",
        description="""Update a relationship between two tables.

Args:
  name: Name of the relationship
  from_table: Source table name
  from_column: Source column name
  to_table: Target table name
  to_column: Target column name

Returns:
  JSON with result of the TMSL operation.""",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Name of the relationship"},
                "from_table": {"type": "string", "description": "Source table name"},
                "from_column": {"type": "string", "description": "Source column name"},
                "to_table": {"type": "string", "description": "Target table name"},
                "to_column": {"type": "string", "description": "Target column name"},
            },
            "required": ["name", "from_table", "from_column", "to_table", "to_column"],
        },
    ),
    Tool(
        name="rename_table",
        description="""Rename a table in the Power BI model.

Args:
  old_name: Current name of the table
  new_name: New name for the table

Returns:
  JSON with result of the TMSL operation.""",
        inputSchema={
            "type": "object",
            "properties": {
                "old_name": {"type": "string", "description": "Current table name"},
                "new_name": {"type": "string", "description": "New table name"},
            },
            "required": ["old_name", "new_name"],
        },
    ),
    Tool(
        name="hide_table",
        description="""Hide or unhide a table in the Power BI model.

Args:
  table_name: Name of the table
  hidden: True to hide, False to unhide (default: True)

Returns:
  JSON with result of the TMSL operation.""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {"type": "string", "description": "Name of the table"},
                "hidden": {
                    "type": "boolean",
                    "description": "True to hide, False to unhide",
                    "default": True,
                },
            },
            "required": ["table_name"],
        },
    ),
    Tool(
        name="hide_column",
        description="""Hide or unhide a column in a table.

Args:
  table_name: Name of the table containing the column
  column_name: Name of the column
  hidden: True to hide, False to unhide (default: True)

Returns:
  JSON with result of the TMSL operation.""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {"type": "string", "description": "Name of the table"},
                "column_name": {"type": "string", "description": "Name of the column"},
                "hidden": {
                    "type": "boolean",
                    "description": "True to hide, False to unhide",
                    "default": True,
                },
            },
            "required": ["table_name", "column_name"],
        },
    ),
    Tool(
        name="refresh_partition",
        description="""Refresh a specific partition in a table.

Args:
  table_name: Name of the table
  partition_name: Name of the partition to refresh

Returns:
  JSON with result of the TMSL operation.""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {"type": "string", "description": "Name of the table"},
                "partition_name": {
                    "type": "string",
                    "description": "Name of the partition",
                },
            },
            "required": ["table_name", "partition_name"],
        },
    ),
    Tool(
        name="refresh_database",
        description="""Refresh the entire Power BI database.

Args:
  (No arguments required)

Returns:
  JSON with result of the TMSL operation.""",
        inputSchema={"type": "object", "properties": {}},
    ),
    Tool(
        name="get_table_dependencies",
        description="""Get dependencies for a table using DISCOVER_CALC_DEPENDENCY DMV.

Args:
  table_name: Name of the table to analyze

Returns:
  JSON with table dependencies grouped by type.""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {"type": "string", "description": "Name of the table"}
            },
            "required": ["table_name"],
        },
    ),
]

# Export for use in parent module
__all__ = ["PRIORITY_3_TOOLS"]
