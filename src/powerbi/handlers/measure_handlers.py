"""
Power BI Priority 2: Measure Operations Handlers (TOM)

Handlers for write operations using TOM (Tabular Object Model) via pythonnet.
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
def handle_create_dax_measure(arguments: dict) -> str:
    """Handle create_dax_measure tool call"""
    result = powerbi_handler.create_measure(
        table_name=arguments["table_name"],
        measure_name=arguments["measure_name"],
        dax_expression=arguments["dax_expression"],
        format_string=arguments.get("format_string", "#,##0"),
        description=arguments.get("description", "")
    )
    return json.dumps(result, indent=2, ensure_ascii=False)

def handle_delete_dax_measure(arguments: dict) -> str:
    """Handle delete_dax_measure tool call"""
    result = powerbi_handler.delete_measure(
        table_name=arguments["table_name"],
        measure_name=arguments["measure_name"]
    )
    return json.dumps(result, indent=2, ensure_ascii=False)

# Map tool names to handlers
PRIORITY_2_HANDLERS = {
    "create_dax_measure": handle_create_dax_measure,
    "delete_dax_measure": handle_delete_dax_measure,
}

# Export
__all__ = ["PRIORITY_2_HANDLERS"]