"""
Excel Priority 4 Handlers: Data Model & DAX (PowerPivot)
========================================================
Handler functions for Priority 4 Excel tools (Data Model management, relationships, DAX measures, query loading).
"""

import json
from typing import Any, Dict

# Import COM integration layer
try:
    from ..com_integration.excel_handler import ExcelHandler
except ImportError:
    from excel.com_integration.excel_handler import ExcelHandler


# Tool handlers for Priority 4 (17 tools)

# 4A. Data Model Management

def handle_datamodel_enable(arguments: Dict[str, Any]) -> str:
    """Handle datamodel_enable tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.datamodel_enable()
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_datamodel_add_table(arguments: Dict[str, Any]) -> str:
    """Handle datamodel_add_table tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.datamodel_add_table(
            sheet_name=arguments["sheet_name"],
            table_name=arguments["table_name"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_datamodel_remove_table(arguments: Dict[str, Any]) -> str:
    """Handle datamodel_remove_table tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.datamodel_remove_table(
            table_name=arguments["table_name"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_datamodel_list_tables(arguments: Dict[str, Any]) -> str:
    """Handle datamodel_list_tables tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.datamodel_list_tables()
        # No save for read-only operations
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_datamodel_refresh(arguments: Dict[str, Any]) -> str:
    """Handle datamodel_refresh tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.datamodel_refresh()
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


# 4B. Relationships

def handle_datamodel_create_relationship(arguments: Dict[str, Any]) -> str:
    """Handle datamodel_create_relationship tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.datamodel_create_relationship(
            from_table=arguments["from_table"],
            from_column=arguments["from_column"],
            to_table=arguments["to_table"],
            to_column=arguments["to_column"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_datamodel_delete_relationship(arguments: Dict[str, Any]) -> str:
    """Handle datamodel_delete_relationship tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.datamodel_delete_relationship(
            from_table=arguments["from_table"],
            from_column=arguments["from_column"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_datamodel_list_relationships(arguments: Dict[str, Any]) -> str:
    """Handle datamodel_list_relationships tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.datamodel_list_relationships()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_datamodel_validate_relationship(arguments: Dict[str, Any]) -> str:
    """Handle datamodel_validate_relationship tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.datamodel_validate_relationship(
            from_table=arguments["from_table"],
            from_column=arguments["from_column"],
            to_table=arguments["to_table"],
            to_column=arguments["to_column"]
        )
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


# 4C. DAX Measures

def handle_dax_create_measure(arguments: Dict[str, Any]) -> str:
    """Handle dax_create_measure tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.dax_create_measure(
            table_name=arguments["table_name"],
            measure_name=arguments["measure_name"],
            formula=arguments["formula"],
            description=arguments.get("description", ""),
            format_string=arguments.get("format_string", "")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_dax_update_measure(arguments: Dict[str, Any]) -> str:
    """Handle dax_update_measure tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.dax_update_measure(
            table_name=arguments["table_name"],
            measure_name=arguments["measure_name"],
            formula=arguments["formula"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_dax_delete_measure(arguments: Dict[str, Any]) -> str:
    """Handle dax_delete_measure tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.dax_delete_measure(
            table_name=arguments["table_name"],
            measure_name=arguments["measure_name"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_dax_list_measures(arguments: Dict[str, Any]) -> str:
    """Handle dax_list_measures tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.dax_list_measures(
            table_name=arguments.get("table_name")
        )
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_dax_get_measure(arguments: Dict[str, Any]) -> str:
    """Handle dax_get_measure tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.dax_get_measure(
            table_name=arguments["table_name"],
            measure_name=arguments["measure_name"]
        )
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


# 4D. Query Loading

def handle_powerquery_load_to_sheet(arguments: Dict[str, Any]) -> str:
    """Handle powerquery_load_to_sheet tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.powerquery_load_to_sheet(
            query_name=arguments["query_name"],
            sheet_name=arguments["sheet_name"],
            cell_address=arguments.get("cell_address", "A1")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_powerquery_load_to_datamodel(arguments: Dict[str, Any]) -> str:
    """Handle powerquery_load_to_datamodel tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.powerquery_load_to_datamodel(
            query_name=arguments["query_name"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_powerquery_get_connection(arguments: Dict[str, Any]) -> str:
    """Handle powerquery_get_connection tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.powerquery_get_connection(
            query_name=arguments["query_name"]
        )
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


# Export mapping for tool name to handler function
PRIORITY_4_HANDLERS = {
    # Data Model Management
    "datamodel_enable": handle_datamodel_enable,
    "datamodel_add_table": handle_datamodel_add_table,
    "datamodel_remove_table": handle_datamodel_remove_table,
    "datamodel_list_tables": handle_datamodel_list_tables,
    "datamodel_refresh": handle_datamodel_refresh,
    # Relationships
    "datamodel_create_relationship": handle_datamodel_create_relationship,
    "datamodel_delete_relationship": handle_datamodel_delete_relationship,
    "datamodel_list_relationships": handle_datamodel_list_relationships,
    "datamodel_validate_relationship": handle_datamodel_validate_relationship,
    # DAX Measures
    "dax_create_measure": handle_dax_create_measure,
    "dax_update_measure": handle_dax_update_measure,
    "dax_delete_measure": handle_dax_delete_measure,
    "dax_list_measures": handle_dax_list_measures,
    "dax_get_measure": handle_dax_get_measure,
    # Query Loading
    "powerquery_load_to_sheet": handle_powerquery_load_to_sheet,
    "powerquery_load_to_datamodel": handle_powerquery_load_to_datamodel,
    "powerquery_get_connection": handle_powerquery_get_connection,
}

# Export individual handlers and the mapping
__all__ = [
    # Data Model Management
    "handle_datamodel_enable",
    "handle_datamodel_add_table",
    "handle_datamodel_remove_table",
    "handle_datamodel_list_tables",
    "handle_datamodel_refresh",
    # Relationships
    "handle_datamodel_create_relationship",
    "handle_datamodel_delete_relationship",
    "handle_datamodel_list_relationships",
    "handle_datamodel_validate_relationship",
    # DAX Measures
    "handle_dax_create_measure",
    "handle_dax_update_measure",
    "handle_dax_delete_measure",
    "handle_dax_list_measures",
    "handle_dax_get_measure",
    # Query Loading
    "handle_powerquery_load_to_sheet",
    "handle_powerquery_load_to_datamodel",
    "handle_powerquery_get_connection",
    "PRIORITY_4_HANDLERS",
]