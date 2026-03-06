"""
Excel Priority 6: Database Connectivity
========================================
"""
from mcp.types import Tool

# Tool definitions for Priority 6
PRIORITY_6_TOOLS = [
    Tool(
        name="excel_connect_sql",
        description="""Connect to SQL Server database and import data to Excel.

Args:
  server: SQL Server name or IP address
  database: Database name
  query: SQL query to execute
  destination_sheet: Optional sheet name to load data (creates new sheet if not specified)
  trusted_connection: Use Windows Authentication (default: True)
  username: Optional username for SQL authentication
  password: Optional password for SQL authentication
  filepath: Optional path to Excel file

Returns:
  JSON with success status, row count, and sheet name

Example:
  {
    "server": "localhost",
    "database": "AdventureWorks",
    "query": "SELECT TOP 100 * FROM Sales.Customer",
    "destination_sheet": "Customers",
    "trusted_connection": true
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "server": {"type": "string", "description": "SQL Server name or IP"},
                "database": {"type": "string", "description": "Database name"},
                "query": {"type": "string", "description": "SQL query to execute"},
                "destination_sheet": {"type": "string", "description": "Optional destination sheet name"},
                "trusted_connection": {
                    "type": "boolean",
                    "description": "Use Windows Authentication",
                    "default": True
                },
                "username": {"type": "string", "description": "Optional SQL username"},
                "password": {"type": "string", "description": "Optional SQL password"},
                "filepath": {"type": "string", "description": "Optional Excel file path"}
            },
            "required": ["server", "database", "query"]
        }
    ),
    
    Tool(
        name="excel_connect_odbc",
        description="""Connect to any ODBC data source and import data to Excel.

Args:
  connection_string: ODBC connection string
  query: SQL query to execute
  destination_sheet: Optional sheet name to load data
  filepath: Optional path to Excel file

Returns:
  JSON with success status, row count, and sheet name

Example:
  {
    "connection_string": "Driver={MySQL ODBC 8.0 Driver};Server=localhost;Database=mydb;User=root;Password=pass;",
    "query": "SELECT * FROM products",
    "destination_sheet": "Products"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "connection_string": {
                    "type": "string",
                    "description": "ODBC connection string"
                },
                "query": {"type": "string", "description": "SQL query to execute"},
                "destination_sheet": {"type": "string", "description": "Optional destination sheet name"},
                "filepath": {"type": "string", "description": "Optional Excel file path"}
            },
            "required": ["connection_string", "query"]
        }
    ),
    
    Tool(
        name="excel_refresh_connection",
        description="""Refresh an existing data connection in Excel workbook.

Args:
  connection_name: Name of the connection to refresh (refreshes all if not specified)
  filepath: Optional path to Excel file

Returns:
  JSON with success status and refresh details

Example:
  {
    "connection_name": "SalesData"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "connection_name": {
                    "type": "string",
                    "description": "Optional connection name (refreshes all if not specified)"
                },
                "filepath": {"type": "string", "description": "Optional Excel file path"}
            }
        }
    )
]

# Export for use in parent module
__all__ = ["PRIORITY_6_TOOLS"]
