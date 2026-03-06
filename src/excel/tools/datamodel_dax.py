"""
Excel Priority 4: Data Model & DAX (PowerPivot)
================================================
Tools for Excel Data Model and DAX measure management via COM automation.

This priority includes:
- 4A. Data Model Management (5 tools)
- 4B. Relationships (4 tools)
- 4C. DAX Measures (5 tools)
- 4D. Query Loading (3 tools)

Total: 17 tools
"""
from mcp.types import Tool

# ========================================
# 4A. DATA MODEL MANAGEMENT
# ========================================

DATAMODEL_MANAGEMENT_TOOLS = [
    Tool(
        name="datamodel_enable",
        description="""Enable Data Model in Excel workbook.

The Data Model is automatically available in Excel 2013+ when accessed via COM.
This tool simply verifies the Model object is accessible.

Args:
  filepath: Optional path to Excel file (uses active workbook if not provided)

Returns:
  JSON with success status and model name

Example:
  {
    "filepath": "C:\\\\data\\\\workbook.xlsx"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            }
        }
    ),

    Tool(
        name="datamodel_add_table",
        description="""Add Excel ListObject table to Data Model.

The table must already exist as a ListObject (formatted table) in a worksheet.
This tool adds it to the Data Model for use in relationships and DAX measures.

Args:
  sheet_name: Name of worksheet containing the table
  table_name: Name of the ListObject table to add
  filepath: Optional path to Excel file

Returns:
  JSON with success status, table name, and whether it already existed

Example:
  {
    "sheet_name": "Sheet1",
    "table_name": "FinancialData",
    "filepath": "C:\\\\data\\\\workbook.xlsx"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "sheet_name": {
                    "type": "string",
                    "description": "Worksheet name containing the table"
                },
                "table_name": {
                    "type": "string",
                    "description": "Name of ListObject table to add to Data Model"
                },
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            },
            "required": ["sheet_name", "table_name"]
        }
    ),

    Tool(
        name="datamodel_remove_table",
        description="""Remove table from Data Model.

This removes the table from the Data Model but does NOT delete it from the worksheet.
Any relationships involving this table will also be deleted.

Args:
  table_name: Name of the table to remove from Data Model
  filepath: Optional path to Excel file

Returns:
  JSON with success status

Example:
  {
    "table_name": "FinancialData"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {
                    "type": "string",
                    "description": "Name of table to remove from Data Model"
                },
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            },
            "required": ["table_name"]
        }
    ),

    Tool(
        name="datamodel_list_tables",
        description="""List all tables in the Data Model.

Returns information about each table including its name and source connection.

Args:
  filepath: Optional path to Excel file

Returns:
  JSON with array of tables, each containing:
  - name: Table name
  - source: Source connection name or "Direct" for worksheet tables

Example:
  {
    "filepath": "C:\\\\data\\\\workbook.xlsx"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            }
        }
    ),

    Tool(
        name="datamodel_refresh",
        description="""Refresh the Data Model.

This refreshes all tables in the Data Model, updating data from their sources.
For worksheet tables, this re-reads the current data.
For Power Query tables, this re-executes the queries.

Args:
  filepath: Optional path to Excel file

Returns:
  JSON with success status

Example:
  {
    "filepath": "C:\\\\data\\\\workbook.xlsx"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            }
        }
    ),
]

# ========================================
# 4B. RELATIONSHIPS
# ========================================

RELATIONSHIP_TOOLS = [
    Tool(
        name="datamodel_create_relationship",
        description="""Create relationship between two tables in Data Model.

Creates a one-to-many relationship between tables. The relationship automatically
determines cardinality based on the data.

Args:
  from_table: Name of the foreign key table (many side)
  from_column: Name of the column in foreign key table
  to_table: Name of the primary key table (one side)
  to_column: Name of the column in primary key table
  filepath: Optional path to Excel file

Returns:
  JSON with success status, relationship details, and whether it already existed

Example:
  {
    "from_table": "FinancialData",
    "from_column": "Date",
    "to_table": "DimDate",
    "to_column": "Date"
  }

Notes:
  - Both tables must exist in Data Model
  - Column data types must match
  - Duplicate relationships are detected and skipped""",
        inputSchema={
            "type": "object",
            "properties": {
                "from_table": {
                    "type": "string",
                    "description": "Foreign key table name (many side)"
                },
                "from_column": {
                    "type": "string",
                    "description": "Foreign key column name"
                },
                "to_table": {
                    "type": "string",
                    "description": "Primary key table name (one side)"
                },
                "to_column": {
                    "type": "string",
                    "description": "Primary key column name"
                },
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            },
            "required": ["from_table", "from_column", "to_table", "to_column"]
        }
    ),

    Tool(
        name="datamodel_delete_relationship",
        description="""Delete relationship from Data Model.

Deletes the relationship identified by the foreign key table and column.

Args:
  from_table: Name of the foreign key table
  from_column: Name of the foreign key column
  filepath: Optional path to Excel file

Returns:
  JSON with success status

Example:
  {
    "from_table": "FinancialData",
    "from_column": "Date"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "from_table": {
                    "type": "string",
                    "description": "Foreign key table name"
                },
                "from_column": {
                    "type": "string",
                    "description": "Foreign key column name"
                },
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            },
            "required": ["from_table", "from_column"]
        }
    ),

    Tool(
        name="datamodel_list_relationships",
        description="""List all relationships in the Data Model.

Returns detailed information about each relationship.

Args:
  filepath: Optional path to Excel file

Returns:
  JSON with array of relationships, each containing:
  - from_table: Foreign key table name
  - from_column: Foreign key column name
  - to_table: Primary key table name
  - to_column: Primary key column name
  - active: Whether relationship is active (True/False)

Example:
  {
    "filepath": "C:\\\\data\\\\workbook.xlsx"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            }
        }
    ),

    Tool(
        name="datamodel_validate_relationship",
        description="""Validate if a relationship can be created.

Checks if both tables and columns exist before attempting to create the relationship.
Useful for validation before actual creation.

Args:
  from_table: Name of the foreign key table
  from_column: Name of the foreign key column
  to_table: Name of the primary key table
  to_column: Name of the primary key column
  filepath: Optional path to Excel file

Returns:
  JSON with success status, valid flag, and validation message

Example:
  {
    "from_table": "FinancialData",
    "from_column": "Date",
    "to_table": "DimDate",
    "to_column": "Date"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "from_table": {
                    "type": "string",
                    "description": "Foreign key table name"
                },
                "from_column": {
                    "type": "string",
                    "description": "Foreign key column name"
                },
                "to_table": {
                    "type": "string",
                    "description": "Primary key table name"
                },
                "to_column": {
                    "type": "string",
                    "description": "Primary key column name"
                },
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            },
            "required": ["from_table", "from_column", "to_table", "to_column"]
        }
    ),
]

# ========================================
# 4C. DAX MEASURES
# ========================================

DAX_MEASURE_TOOLS = [
    Tool(
        name="dax_create_measure",
        description="""Create DAX measure in Data Model table.

Creates a new calculated measure using DAX (Data Analysis Expressions).
If a measure with the same name exists, it will be deleted and recreated.

Args:
  table_name: Name of table to add measure to
  measure_name: Name for the new measure
  formula: DAX formula (must start with =)
  description: Optional description of the measure
  format_string: Optional format string (e.g., "$#,##0.00", "0.00%")
  filepath: Optional path to Excel file

Returns:
  JSON with success status, measure name, and formula

Example - Currency Total:
  {
    "table_name": "FinancialData",
    "measure_name": "Total Sales",
    "formula": "=SUM(FinancialData[Sales])",
    "description": "Sum of all sales",
    "format_string": "$#,##0.00"
  }

Example - Percentage:
  {
    "table_name": "FinancialData",
    "measure_name": "Growth Rate",
    "formula": "=DIVIDE([Current Sales], [Prior Sales], 0) - 1",
    "format_string": "0.00%"
  }

Common Format Strings:
  - Currency: "$#,##0.00"
  - Percentage: "0.00%"
  - Number: "#,##0"
  - 2 decimals: "#,##0.00"
  - Integer: "#,##0\"""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {
                    "type": "string",
                    "description": "Table name to add measure to"
                },
                "measure_name": {
                    "type": "string",
                    "description": "Name for the new measure"
                },
                "formula": {
                    "type": "string",
                    "description": "DAX formula (must start with =)"
                },
                "description": {
                    "type": "string",
                    "description": "Optional description of the measure"
                },
                "format_string": {
                    "type": "string",
                    "description": "Optional format string for display"
                },
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            },
            "required": ["table_name", "measure_name", "formula"]
        }
    ),

    Tool(
        name="dax_update_measure",
        description="""Update existing DAX measure formula.

Changes the formula of an existing measure without changing its description or format.

Args:
  table_name: Name of table containing the measure
  measure_name: Name of the measure to update
  formula: New DAX formula
  filepath: Optional path to Excel file

Returns:
  JSON with success status and new formula

Example:
  {
    "table_name": "FinancialData",
    "measure_name": "Total Sales",
    "formula": "=SUMX(FinancialData, [Quantity] * [Price])"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {
                    "type": "string",
                    "description": "Table name containing the measure"
                },
                "measure_name": {
                    "type": "string",
                    "description": "Name of measure to update"
                },
                "formula": {
                    "type": "string",
                    "description": "New DAX formula"
                },
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            },
            "required": ["table_name", "measure_name", "formula"]
        }
    ),

    Tool(
        name="dax_delete_measure",
        description="""Delete DAX measure from table.

Permanently removes a measure from the Data Model.

Args:
  table_name: Name of table containing the measure
  measure_name: Name of the measure to delete
  filepath: Optional path to Excel file

Returns:
  JSON with success status

Example:
  {
    "table_name": "FinancialData",
    "measure_name": "Total Sales"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {
                    "type": "string",
                    "description": "Table name containing the measure"
                },
                "measure_name": {
                    "type": "string",
                    "description": "Name of measure to delete"
                },
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            },
            "required": ["table_name", "measure_name"]
        }
    ),

    Tool(
        name="dax_list_measures",
        description="""List all DAX measures in Data Model.

Returns all measures, optionally filtered by table name.

Args:
  table_name: Optional table name to filter measures (if not provided, returns all)
  filepath: Optional path to Excel file

Returns:
  JSON with array of measures, each containing:
  - table: Table name
  - name: Measure name
  - formula: DAX formula
  - description: Measure description
  - format: Format string

Example - All measures:
  {
    "filepath": "C:\\\\data\\\\workbook.xlsx"
  }

Example - Measures from specific table:
  {
    "table_name": "FinancialData"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {
                    "type": "string",
                    "description": "Optional table name to filter measures"
                },
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            }
        }
    ),

    Tool(
        name="dax_get_measure",
        description="""Get details of a specific DAX measure.

Returns complete information about a single measure.

Args:
  table_name: Name of table containing the measure
  measure_name: Name of the measure
  filepath: Optional path to Excel file

Returns:
  JSON with measure details:
  - name: Measure name
  - formula: DAX formula
  - description: Measure description
  - format: Format string
  - table: Table name

Example:
  {
    "table_name": "FinancialData",
    "measure_name": "Total Sales"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "table_name": {
                    "type": "string",
                    "description": "Table name containing the measure"
                },
                "measure_name": {
                    "type": "string",
                    "description": "Name of measure to retrieve"
                },
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            },
            "required": ["table_name", "measure_name"]
        }
    ),
]

# ========================================
# 4D. QUERY LOADING
# ========================================

QUERY_LOADING_TOOLS = [
    Tool(
        name="powerquery_load_to_sheet",
        description="""Load Power Query results to worksheet.

Creates a QueryTable that loads Power Query data into a worksheet starting at
the specified cell address.

Args:
  query_name: Name of existing Power Query
  sheet_name: Name of worksheet to load data into
  cell_address: Starting cell address (default: "A1")
  filepath: Optional path to Excel file

Returns:
  JSON with success status, query name, and destination

Example:
  {
    "query_name": "Query_SalesData",
    "sheet_name": "DataSheet",
    "cell_address": "A1"
  }

Notes:
  - Query must already exist in the workbook
  - Data will overwrite existing content at the destination
  - QueryTable can be refreshed later""",
        inputSchema={
            "type": "object",
            "properties": {
                "query_name": {
                    "type": "string",
                    "description": "Name of Power Query to load"
                },
                "sheet_name": {
                    "type": "string",
                    "description": "Worksheet name to load data into"
                },
                "cell_address": {
                    "type": "string",
                    "description": "Starting cell address",
                    "default": "A1"
                },
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            },
            "required": ["query_name", "sheet_name"]
        }
    ),

    Tool(
        name="powerquery_load_to_datamodel",
        description="""Load Power Query to Data Model only (connection-only query).

Creates a connection that loads query data directly into the Data Model
WITHOUT creating a worksheet table. This is the preferred method for
large datasets used in PivotTables and DAX calculations.

Args:
  query_name: Name of existing Power Query
  filepath: Optional path to Excel file

Returns:
  JSON with success status, query name, and connection name

Example:
  {
    "query_name": "Query_FinancialData",
    "filepath": "C:\\\\data\\\\workbook.xlsx"
  }

Benefits:
  - Saves memory (no worksheet copy)
  - Faster refresh
  - Better performance with large datasets
  - Data available in Data Model for PivotTables/DAX

Notes:
  - Query must already exist
  - Data won't be visible in worksheet
  - Access via Power Pivot or PivotTable
  - Connection name will be "Query - {query_name}\"""",
        inputSchema={
            "type": "object",
            "properties": {
                "query_name": {
                    "type": "string",
                    "description": "Name of Power Query to load to Data Model"
                },
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            },
            "required": ["query_name"]
        }
    ),

    Tool(
        name="powerquery_get_connection",
        description="""Get Power Query connection information.

Returns details about a Power Query connection, including whether it
loads to the Data Model or a worksheet.

Args:
  query_name: Name of Power Query
  filepath: Optional path to Excel file

Returns:
  JSON with connection details:
  - name: Connection name
  - description: Connection description
  - type: Connection type
  - in_model: Whether data is loaded to Data Model

Example:
  {
    "query_name": "Query_FinancialData"
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "query_name": {
                    "type": "string",
                    "description": "Name of Power Query"
                },
                "filepath": {
                    "type": "string",
                    "description": "Optional path to Excel file"
                }
            },
            "required": ["query_name"]
        }
    ),
]

# ========================================
# COMBINE ALL PRIORITY 4 TOOLS
# ========================================

DATAMODEL_DAX_TOOLS = (
    DATAMODEL_MANAGEMENT_TOOLS +
    RELATIONSHIP_TOOLS +
    DAX_MEASURE_TOOLS +
    QUERY_LOADING_TOOLS
)

# Export for use in parent module
__all__ = ['DATAMODEL_DAX_TOOLS']
