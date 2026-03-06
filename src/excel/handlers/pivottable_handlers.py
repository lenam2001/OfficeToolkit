"""
Excel Priority 5 Handlers: PivotTable Enhancements
==================================================
Handler functions for Priority 5 Excel tools (PivotTable creation and manipulation).
"""

import json
from typing import Any, Dict

# Import COM integration layer
try:
    from ..com_integration.excel_handler import ExcelHandler
except ImportError:
    from excel.com_integration.excel_handler import ExcelHandler


# Tool handlers for Priority 5 (6 tools)

def handle_create_pivot_table(arguments: Dict[str, Any]) -> str:
    """Handle create_pivot_table tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.create_pivot_table(
            source_sheet=arguments["source_sheet"],
            source_range=arguments["source_range"],
            dest_sheet=arguments["dest_sheet"],
            dest_cell=arguments.get("dest_cell", "A1"),
            pivot_name=arguments["pivot_name"],
            rows=arguments.get("rows"),
            columns=arguments.get("columns"),
            values=arguments.get("values"),
            filters=arguments.get("filters")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_pivot_calculated_field(arguments: Dict[str, Any]) -> str:
    """Handle pivot_calculated_field tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.pivot_add_calculated_field(
            pivot_name=arguments["pivot_name"],
            field_name=arguments["field_name"],
            formula=arguments["formula"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_pivot_group(arguments: Dict[str, Any]) -> str:
    """Handle pivot_group tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.pivot_group_field(
            pivot_name=arguments["pivot_name"],
            field_name=arguments["field_name"],
            start_value=arguments.get("start_value"),
            end_value=arguments.get("end_value"),
            interval=arguments.get("interval")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_pivot_show_values_as(arguments: Dict[str, Any]) -> str:
    """Handle pivot_show_values_as tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.pivot_show_values_as(
            pivot_name=arguments["pivot_name"],
            field_name=arguments["field_name"],
            calculation=arguments["calculation"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_pivot_add_slicer(arguments: Dict[str, Any]) -> str:
    """Handle pivot_add_slicer tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.pivot_add_slicer(
            pivot_name=arguments["pivot_name"],
            field_name=arguments["field_name"],
            position_cell=arguments.get("position_cell", "A1")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_pivot_add_timeline(arguments: Dict[str, Any]) -> str:
    """Handle pivot_add_timeline tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.pivot_add_timeline(
            pivot_name=arguments["pivot_name"],
            date_field=arguments["date_field"],
            position_cell=arguments.get("position_cell", "A1")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


# Export mapping for tool name to handler function
PRIORITY_5_HANDLERS = {
    "create_pivot_table": handle_create_pivot_table,
    "pivot_calculated_field": handle_pivot_calculated_field,
    "pivot_group": handle_pivot_group,
    "pivot_show_values_as": handle_pivot_show_values_as,
    "pivot_add_slicer": handle_pivot_add_slicer,
    "pivot_add_timeline": handle_pivot_add_timeline,
}

# Export individual handlers and the mapping
__all__ = [
    "handle_create_pivot_table",
    "handle_pivot_calculated_field",
    "handle_pivot_group",
    "handle_pivot_show_values_as",
    "handle_pivot_add_slicer",
    "handle_pivot_add_timeline",
    "PRIORITY_5_HANDLERS",
]