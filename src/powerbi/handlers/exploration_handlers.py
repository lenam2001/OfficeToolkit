"""
Power BI Priority 1: Model Exploration Handlers (ADOMD)

Handlers for read-only queries using ADOMD.NET library.
"""

import json

# Import PowerBI handler
try:
    from ..powerbi_handler import HAS_NET_LIBS, PowerBIHandler
except ImportError:
    from powerbi.powerbi_handler import HAS_NET_LIBS, PowerBIHandler

# Initialize handler
powerbi_handler = PowerBIHandler()

# Handler functions
def handle_list_powerbi_tables(arguments: dict) -> str:
    """Handle list_powerbi_tables tool call"""
    result = powerbi_handler.list_tables()
    return json.dumps(result, indent=2, ensure_ascii=False)

def handle_list_powerbi_measures(arguments: dict) -> str:
    """Handle list_powerbi_measures tool call"""
    result = powerbi_handler.list_measures(arguments.get("table_name"))
    return json.dumps(result, indent=2, ensure_ascii=False)

def handle_list_powerbi_columns(arguments: dict) -> str:
    """Handle list_powerbi_columns tool call"""
    result = powerbi_handler.list_columns(arguments["table_name"])
    return json.dumps(result, indent=2, ensure_ascii=False)

def handle_list_powerbi_relationships(arguments: dict) -> str:
    """Handle list_powerbi_relationships tool call"""
    result = powerbi_handler.list_relationships()
    return json.dumps(result, indent=2, ensure_ascii=False)

def handle_query_dax(arguments: dict) -> str:
    """Handle query_dax tool call"""
    result = powerbi_handler.query_dax(arguments["dax_query"])
    return json.dumps(result, indent=2, ensure_ascii=False)

def handle_get_powerbi_model_info(arguments: dict) -> str:
    """Handle get_powerbi_model_info tool call"""
    result = powerbi_handler.get_model_info()
    return json.dumps(result, indent=2, ensure_ascii=False)

# Map tool names to handlers
PRIORITY_1_HANDLERS = {
    "list_powerbi_tables": handle_list_powerbi_tables,
    "list_powerbi_measures": handle_list_powerbi_measures,
    "list_powerbi_columns": handle_list_powerbi_columns,
    "list_powerbi_relationships": handle_list_powerbi_relationships,
    "query_dax": handle_query_dax,
    "get_powerbi_model_info": handle_get_powerbi_model_info,
}

# Export
__all__ = ["PRIORITY_1_HANDLERS"]