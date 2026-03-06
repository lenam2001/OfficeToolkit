"""
Excel Priority 3: Power Query (M Language)
==========================================
"""
from mcp.types import Tool

# Tool definitions for Priority 3
PRIORITY_3_TOOLS = [
    Tool(
        name="create_excel_power_query",
        description="""Create or update a Power Query in Excel.

Args:
  query_name: Name of the query
  m_code: M code for the query
  filepath: Optional path to Excel file (uses active workbook if None)

Returns:
  JSON with success status and message""",
        inputSchema={
            "type": "object",
            "properties": {
                "query_name": {"type": "string", "description": "Name of the query"},
                "m_code": {"type": "string", "description": "M code for the query"},
                "filepath": {"type": "string", "description": "Optional Excel file path", "default": None}
            },
            "required": ["query_name", "m_code"]
        }
    ),
    
    Tool(
        name="powerquery_remove_duplicates",
        description="""Remove duplicate rows from Power Query using M language.

Args:
  query_name: Name of existing Power Query to modify
  columns: Optional list of column names to check for duplicates (checks all columns if not specified)
  filepath: Optional path to Excel file

Returns:
  JSON with success status and updated M code

Example:
  {
    "query_name": "SalesData",
    "columns": ["OrderID", "CustomerID"]
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "query_name": {"type": "string", "description": "Name of existing Power Query"},
                "columns": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional columns to check for duplicates"
                },
                "filepath": {"type": "string", "description": "Optional Excel file path"}
            },
            "required": ["query_name"]
        }
    ),
    
    Tool(
        name="powerquery_clean_text",
        description="""Clean text columns in Power Query (trim, remove special characters, etc.).

Args:
  query_name: Name of existing Power Query
  columns: List of column names to clean
  operations: List of operations: "trim", "upper", "lower", "proper", "remove_special"
  filepath: Optional path to Excel file

Returns:
  JSON with success status and updated M code

Example:
  {
    "query_name": "CustomerData",
    "columns": ["Name", "Address"],
    "operations": ["trim", "proper"]
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "query_name": {"type": "string", "description": "Name of existing Power Query"},
                "columns": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Columns to clean"
                },
                "operations": {
                    "type": "array",
                    "items": {
                        "type": "string",
                        "enum": ["trim", "upper", "lower", "proper", "remove_special"]
                    },
                    "description": "Cleaning operations to apply"
                },
                "filepath": {"type": "string", "description": "Optional Excel file path"}
            },
            "required": ["query_name", "columns", "operations"]
        }
    ),
    
    Tool(
        name="powerquery_handle_errors",
        description="""Add error handling to Power Query columns.

Args:
  query_name: Name of existing Power Query
  columns: List of column names to add error handling
  default_value: Default value to use for errors (null if not specified)
  filepath: Optional path to Excel file

Returns:
  JSON with success status and updated M code

Example:
  {
    "query_name": "SalesData",
    "columns": ["Amount", "Quantity"],
    "default_value": 0
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "query_name": {"type": "string", "description": "Name of existing Power Query"},
                "columns": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Columns to add error handling"
                },
                "default_value": {"description": "Default value for errors"},
                "filepath": {"type": "string", "description": "Optional Excel file path"}
            },
            "required": ["query_name", "columns"]
        }
    ),
    
    Tool(
        name="powerquery_split_column",
        description="""Split column by delimiter in Power Query.

Args:
  query_name: Name of existing Power Query
  column_name: Column to split
  delimiter: Delimiter to split by (e.g., ",", " ", "-")
  new_column_names: Optional list of names for new columns
  filepath: Optional path to Excel file

Returns:
  JSON with success status and updated M code

Example:
  {
    "query_name": "CustomerData",
    "column_name": "FullName",
    "delimiter": " ",
    "new_column_names": ["FirstName", "LastName"]
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "query_name": {"type": "string", "description": "Name of existing Power Query"},
                "column_name": {"type": "string", "description": "Column to split"},
                "delimiter": {"type": "string", "description": "Delimiter character(s)"},
                "new_column_names": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional names for new columns"
                },
                "filepath": {"type": "string", "description": "Optional Excel file path"}
            },
            "required": ["query_name", "column_name", "delimiter"]
        }
    ),
    
    Tool(
        name="powerquery_pivot",
        description="""Pivot data in Power Query (convert rows to columns).

Args:
  query_name: Name of existing Power Query
  values_column: Column containing values to aggregate
  names_column: Column containing names for new columns
  aggregation: Aggregation function: "sum", "count", "average", "min", "max"
  filepath: Optional path to Excel file

Returns:
  JSON with success status and updated M code

Example:
  {
    "query_name": "SalesData",
    "values_column": "Amount",
    "names_column": "Month",
    "aggregation": "sum"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "query_name": {"type": "string", "description": "Name of existing Power Query"},
                "values_column": {"type": "string", "description": "Column with values to aggregate"},
                "names_column": {"type": "string", "description": "Column with names for new columns"},
                "aggregation": {
                    "type": "string",
                    "enum": ["sum", "count", "average", "min", "max"],
                    "description": "Aggregation function",
                    "default": "sum"
                },
                "filepath": {"type": "string", "description": "Optional Excel file path"}
            },
            "required": ["query_name", "values_column", "names_column"]
        }
    ),
    
    Tool(
        name="powerquery_unpivot",
        description="""Unpivot data in Power Query (convert columns to rows).

Args:
  query_name: Name of existing Power Query
  columns_to_unpivot: List of column names to unpivot
  attribute_column_name: Name for the attribute column (default: "Attribute")
  value_column_name: Name for the value column (default: "Value")
  filepath: Optional path to Excel file

Returns:
  JSON with success status and updated M code

Example:
  {
    "query_name": "SalesData",
    "columns_to_unpivot": ["Jan", "Feb", "Mar"],
    "attribute_column_name": "Month",
    "value_column_name": "Sales"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "query_name": {"type": "string", "description": "Name of existing Power Query"},
                "columns_to_unpivot": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Columns to unpivot"
                },
                "attribute_column_name": {
                    "type": "string",
                    "description": "Name for attribute column",
                    "default": "Attribute"
                },
                "value_column_name": {
                    "type": "string",
                    "description": "Name for value column",
                    "default": "Value"
                },
                "filepath": {"type": "string", "description": "Optional Excel file path"}
            },
            "required": ["query_name", "columns_to_unpivot"]
        }
    ),
    
    Tool(
        name="powerquery_merge",
        description="""Merge two Power Queries (similar to SQL JOIN).

Args:
  left_query: Name of left Power Query
  right_query: Name of right Power Query
  left_column: Column name in left query for join
  right_column: Column name in right query for join
  join_type: Type of join: "inner", "left", "right", "full", "anti"
  new_query_name: Name for the merged query
  filepath: Optional path to Excel file

Returns:
  JSON with success status and new query name

Example:
  {
    "left_query": "Orders",
    "right_query": "Customers",
    "left_column": "CustomerID",
    "right_column": "ID",
    "join_type": "left",
    "new_query_name": "OrdersWithCustomers"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "left_query": {"type": "string", "description": "Left query name"},
                "right_query": {"type": "string", "description": "Right query name"},
                "left_column": {"type": "string", "description": "Join column in left query"},
                "right_column": {"type": "string", "description": "Join column in right query"},
                "join_type": {
                    "type": "string",
                    "enum": ["inner", "left", "right", "full", "anti"],
                    "description": "Type of join",
                    "default": "inner"
                },
                "new_query_name": {"type": "string", "description": "Name for merged query"},
                "filepath": {"type": "string", "description": "Optional Excel file path"}
            },
            "required": ["left_query", "right_query", "left_column", "right_column", "new_query_name"]
        }
    ),
    
    Tool(
        name="powerquery_append",
        description="""Append (union) multiple Power Queries vertically.

Args:
  query_names: List of Power Query names to append
  new_query_name: Name for the appended query
  filepath: Optional path to Excel file

Returns:
  JSON with success status and new query name

Example:
  {
    "query_names": ["Sales2023", "Sales2024", "Sales2025"],
    "new_query_name": "AllSales"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "query_names": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of queries to append"
                },
                "new_query_name": {"type": "string", "description": "Name for appended query"},
                "filepath": {"type": "string", "description": "Optional Excel file path"}
            },
            "required": ["query_names", "new_query_name"]
        }
    )
]

# Export for use in parent module
__all__ = ["PRIORITY_3_TOOLS"]
