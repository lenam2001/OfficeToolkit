"""
Excel Priority 3 Handlers: Power Query (M Language)
===================================================
Handler functions for Priority 3 Excel tools (Power Query transformations).
"""

import json
from typing import Any, Dict

# Import COM integration layer
try:
    from ..com_integration.excel_handler import ExcelHandler
except ImportError:
    from excel.com_integration.excel_handler import ExcelHandler


# Tool handlers for Priority 3 (9 tools)

def handle_create_excel_power_query(arguments: Dict[str, Any]) -> str:
    """Handle create_excel_power_query tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.create_power_query(
            query_name=arguments["query_name"],
            m_code=arguments["m_code"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_powerquery_remove_duplicates(arguments: Dict[str, Any]) -> str:
    """Handle powerquery_remove_duplicates tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.powerquery_remove_duplicates(
            query_name=arguments["query_name"],
            column_name=arguments["column_name"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_powerquery_clean_text(arguments: Dict[str, Any]) -> str:
    """Handle powerquery_clean_text tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.powerquery_clean_text(
            query_name=arguments["query_name"],
            column_name=arguments["column_name"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_powerquery_handle_errors(arguments: Dict[str, Any]) -> str:
    """Handle powerquery_handle_errors tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.powerquery_handle_errors(
            query_name=arguments["query_name"],
            replacement_value=arguments.get("replacement_value", "null")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_powerquery_split_column(arguments: Dict[str, Any]) -> str:
    """Handle powerquery_split_column tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.powerquery_split_column(
            query_name=arguments["query_name"],
            column_name=arguments["column_name"],
            delimiter=arguments.get("delimiter", ",")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_powerquery_pivot(arguments: Dict[str, Any]) -> str:
    """Handle powerquery_pivot tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.powerquery_pivot(
            query_name=arguments["query_name"],
            pivot_column=arguments["pivot_column"],
            values_column=arguments["values_column"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_powerquery_unpivot(arguments: Dict[str, Any]) -> str:
    """Handle powerquery_unpivot tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.powerquery_unpivot(
            query_name=arguments["query_name"],
            keep_columns=arguments["keep_columns"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_powerquery_merge(arguments: Dict[str, Any]) -> str:
    """Handle powerquery_merge tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.powerquery_merge(
            left_query=arguments["left_query"],
            right_query=arguments["right_query"],
            left_column=arguments["left_column"],
            right_column=arguments["right_column"],
            join_type=arguments.get("join_type", "inner")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_powerquery_append(arguments: Dict[str, Any]) -> str:
    """Handle powerquery_append tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.powerquery_append(query_names=arguments["query_names"])
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


# Export mapping for tool name to handler function
PRIORITY_3_HANDLERS = {
    "create_excel_power_query": handle_create_excel_power_query,
    "powerquery_remove_duplicates": handle_powerquery_remove_duplicates,
    "powerquery_clean_text": handle_powerquery_clean_text,
    "powerquery_handle_errors": handle_powerquery_handle_errors,
    "powerquery_split_column": handle_powerquery_split_column,
    "powerquery_pivot": handle_powerquery_pivot,
    "powerquery_unpivot": handle_powerquery_unpivot,
    "powerquery_merge": handle_powerquery_merge,
    "powerquery_append": handle_powerquery_append,
}

# Export individual handlers and the mapping
__all__ = [
    "handle_create_excel_power_query",
    "handle_powerquery_remove_duplicates",
    "handle_powerquery_clean_text",
    "handle_powerquery_handle_errors",
    "handle_powerquery_split_column",
    "handle_powerquery_pivot",
    "handle_powerquery_unpivot",
    "handle_powerquery_merge",
    "handle_powerquery_append",
    "PRIORITY_3_HANDLERS",
]