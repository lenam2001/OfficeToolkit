"""
Excel Priority 8: Audit & Tracing
==================================
"""
from mcp.types import Tool

# Tool definitions for Priority 8
PRIORITY_8_TOOLS = [
    Tool(
        name="audit_trace_precedents",
        description="""Trace precedent cells (cells that a formula depends on).

Args:
  sheet_name: Name of the worksheet
  cell_address: Cell address to trace precedents for (e.g., "C5")
  filepath: Optional path to Excel file

Returns:
  JSON with list of precedent cell addresses and their values

Example:
  {
    "sheet_name": "Summary",
    "cell_address": "D10"
  }
  
Returns:
  {
    "success": true,
    "cell": "D10",
    "formula": "=SUM(A1:A5)",
    "precedents": ["A1", "A2", "A3", "A4", "A5"]
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "sheet_name": {"type": "string", "description": "Worksheet name"},
                "cell_address": {"type": "string", "description": "Cell address (e.g., C5)"},
                "filepath": {"type": "string", "description": "Optional Excel file path"}
            },
            "required": ["sheet_name", "cell_address"]
        }
    ),
    
    Tool(
        name="audit_trace_dependents",
        description="""Trace dependent cells (cells that depend on a specific cell).

Args:
  sheet_name: Name of the worksheet
  cell_address: Cell address to trace dependents for (e.g., "A1")
  filepath: Optional path to Excel file

Returns:
  JSON with list of dependent cell addresses

Example:
  {
    "sheet_name": "Data",
    "cell_address": "A1"
  }
  
Returns:
  {
    "success": true,
    "cell": "A1",
    "value": 100,
    "dependents": ["B1", "C5", "Summary!D10"]
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "sheet_name": {"type": "string", "description": "Worksheet name"},
                "cell_address": {"type": "string", "description": "Cell address (e.g., A1)"},
                "filepath": {"type": "string", "description": "Optional Excel file path"}
            },
            "required": ["sheet_name", "cell_address"]
        }
    ),
    
    Tool(
        name="audit_error_check",
        description="""Check for errors in worksheet or range.

Args:
  sheet_name: Name of the worksheet
  range_address: Optional range to check (checks entire sheet if not specified)
  filepath: Optional path to Excel file

Returns:
  JSON with list of cells containing errors and error types

Example:
  {
    "sheet_name": "Calculations",
    "range_address": "A1:Z100"
  }
  
Returns:
  {
    "success": true,
    "error_count": 3,
    "errors": [
      {"cell": "B5", "error": "#DIV/0!", "formula": "=A5/0"},
      {"cell": "D10", "error": "#N/A", "formula": "=VLOOKUP(...)"},
      {"cell": "F15", "error": "#VALUE!", "formula": "=A15+\"text\""}
    ]
  }""",
        inputSchema={
            "type": "object",
            "properties": {
                "sheet_name": {"type": "string", "description": "Worksheet name"},
                "range_address": {
                    "type": "string",
                    "description": "Optional range to check (checks entire sheet if not specified)"
                },
                "filepath": {"type": "string", "description": "Optional Excel file path"}
            },
            "required": ["sheet_name"]
        }
    )
]

# Export for use in parent module
__all__ = ["PRIORITY_8_TOOLS"]
