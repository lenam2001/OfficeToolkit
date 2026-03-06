"""
Excel Priority 1 Handlers: Core Data Operations
===============================================
Handler functions for Priority 1 Excel tools (basic operations).
"""

import json
from typing import Any, Dict

# Import COM integration layer
try:
    from ..com_integration.excel_handler import ExcelHandler
except ImportError:
    # Fallback to legacy location
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    try:
        from excel.com_integration.excel_handler import ExcelHandler
    except ImportError:
        ExcelHandler = None


# Tool handlers for Priority 1 (12 tools)


def handle_get_excel_value(arguments: Dict[str, Any]) -> str:
    """Handle get_excel_value tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.get_value(
            sheet_name=arguments["sheet_name"], cell_address=arguments["cell_address"]
        )
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_set_excel_value(arguments: Dict[str, Any]) -> str:
    """Handle set_excel_value tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.set_value(
            sheet_name=arguments["sheet_name"],
            cell_address=arguments["cell_address"],
            value=arguments["value"],
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_list_excel_sheets(arguments: Dict[str, Any]) -> str:
    """Handle list_excel_sheets tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.list_sheets()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_get_range(arguments: Dict[str, Any]) -> str:
    """Handle excel_get_range tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.get_range(
            sheet_name=arguments["sheet_name"], range_address=arguments["range_address"]
        )
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_set_range(arguments: Dict[str, Any]) -> str:
    """Handle excel_set_range tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.set_range(
            sheet_name=arguments["sheet_name"],
            start_cell=arguments["start_cell"],
            data=arguments["data"],
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_create_sheet(arguments: Dict[str, Any]) -> str:
    """Handle excel_create_sheet tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.create_sheet(
            sheet_name=arguments["sheet_name"],
            position=arguments.get("position", "end"),
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_delete_sheet(arguments: Dict[str, Any]) -> str:
    """Handle excel_delete_sheet tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.delete_sheet(sheet_name=arguments["sheet_name"])
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_named_range(arguments: Dict[str, Any]) -> str:
    """Handle excel_named_range tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.add_named_range(
            name=arguments["name"],
            sheet_name=arguments["sheet_name"],
            range_address=arguments["range_address"],
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_find(arguments: Dict[str, Any]) -> str:
    """Handle excel_find tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.find_value(
            sheet_name=arguments["sheet_name"],
            search_value=arguments["search_value"],
            search_range=arguments.get("search_range"),
        )
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_replace(arguments: Dict[str, Any]) -> str:
    """Handle excel_replace tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.replace_value(
            sheet_name=arguments["sheet_name"],
            find_value=arguments["find_value"],
            replace_value=arguments["replace_value"],
            search_range=arguments.get("search_range"),
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_sort(arguments: Dict[str, Any]) -> str:
    """Handle excel_sort tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.sort_range(
            sheet_name=arguments["sheet_name"],
            range_address=arguments["range_address"],
            sort_by_column=arguments.get("sort_by_column", 1),
            order=arguments.get("order", "asc"),
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_filter(arguments: Dict[str, Any]) -> str:
    """Handle excel_filter tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.apply_filter(
            sheet_name=arguments["sheet_name"],
            range_address=arguments["range_address"],
            column=arguments["column"],
            criteria=arguments["criteria"],
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


# Export mapping for tool name to handler function
PRIORITY_1_HANDLERS = {
    "get_excel_value": handle_get_excel_value,
    "set_excel_value": handle_set_excel_value,
    "list_excel_sheets": handle_list_excel_sheets,
    "excel_get_range": handle_excel_get_range,
    "excel_set_range": handle_excel_set_range,
    "excel_create_sheet": handle_excel_create_sheet,
    "excel_delete_sheet": handle_excel_delete_sheet,
    "excel_named_range": handle_excel_named_range,
    "excel_find": handle_excel_find,
    "excel_replace": handle_excel_replace,
    "excel_sort": handle_excel_sort,
    "excel_filter": handle_excel_filter,
}

# Export individual handlers and the mapping
__all__ = [
    "handle_get_excel_value",
    "handle_set_excel_value",
    "handle_list_excel_sheets",
    "handle_excel_get_range",
    "handle_excel_set_range",
    "handle_excel_create_sheet",
    "handle_excel_delete_sheet",
    "handle_excel_named_range",
    "handle_excel_find",
    "handle_excel_replace",
    "handle_excel_sort",
    "handle_excel_filter",
    "PRIORITY_1_HANDLERS",
]
