"""
Excel Priority 6 Handlers: Database Connectivity
================================================
Handler functions for Priority 6 Excel tools (SQL, ODBC connections, refresh).
"""

import json
from typing import Any, Dict

# Import COM integration layer
try:
    from ..com_integration.excel_handler import ExcelHandler
except ImportError:
    from excel.com_integration.excel_handler import ExcelHandler


# Tool handlers for Priority 6 (3 tools)

def handle_excel_connect_sql(arguments: Dict[str, Any]) -> str:
    """Handle excel_connect_sql tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.connect_sql_server(
            sheet_name=arguments["sheet_name"],
            connection_string=arguments["connection_string"],
            query=arguments["query"],
            dest_cell=arguments.get("dest_cell", "A1")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_connect_odbc(arguments: Dict[str, Any]) -> str:
    """Handle excel_connect_odbc tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.connect_odbc(
            sheet_name=arguments["sheet_name"],
            dsn=arguments["dsn"],
            query=arguments["query"],
            dest_cell=arguments.get("dest_cell", "A1")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_refresh_connection(arguments: Dict[str, Any]) -> str:
    """Handle excel_refresh_connection tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.refresh_connection(connection_name=arguments["connection_name"])
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


# Export mapping for tool name to handler function
PRIORITY_6_HANDLERS = {
    "excel_connect_sql": handle_excel_connect_sql,
    "excel_connect_odbc": handle_excel_connect_odbc,
    "excel_refresh_connection": handle_excel_refresh_connection,
}

# Export individual handlers and the mapping
__all__ = [
    "handle_excel_connect_sql",
    "handle_excel_connect_odbc",
    "handle_excel_refresh_connection",
    "PRIORITY_6_HANDLERS",
]