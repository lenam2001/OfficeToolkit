"""
Power BI Priority 3: Basic Operations Handlers (TMSL Commands)

Handlers for write operations using TMSL for basic Power BI model operations.
"""

import json

# Import PowerBI handler
try:
    from ..powerbi_handler import HAS_NET_LIBS, PowerBIHandler
except ImportError:
    from powerbi.powerbi_handler import HAS_NET_LIBS, PowerBIHandler

# Initialize handler
powerbi_handler = PowerBIHandler()

# Handler functions for Priority 3 tools


def handle_update_dax_measure(arguments: dict) -> str:
    """Handle update_dax_measure tool call"""
    result = powerbi_handler.update_measure(
        table_name=arguments["table_name"],
        measure_name=arguments["measure_name"],
        dax_expression=arguments.get("dax_expression"),
        format_string=arguments.get("format_string"),
        new_name=arguments.get("new_name"),
    )
    return json.dumps(result, indent=2, ensure_ascii=False)


def handle_create_calculated_column(arguments: dict) -> str:
    """Handle create_calculated_column tool call"""
    result = powerbi_handler.create_calculated_column(
        table_name=arguments["table_name"],
        column_name=arguments["column_name"],
        dax_expression=arguments["dax_expression"],
    )
    return json.dumps(result, indent=2, ensure_ascii=False)


def handle_delete_column(arguments: dict) -> str:
    """Handle delete_column tool call"""
    result = powerbi_handler.delete_column(
        table_name=arguments["table_name"], column_name=arguments["column_name"]
    )
    return json.dumps(result, indent=2, ensure_ascii=False)


def handle_update_calculated_column(arguments: dict) -> str:
    """Handle update_calculated_column tool call"""
    result = powerbi_handler.update_calculated_column(
        table_name=arguments["table_name"],
        column_name=arguments["column_name"],
        dax_expression=arguments.get("dax_expression"),
    )
    return json.dumps(result, indent=2, ensure_ascii=False)


def handle_create_relationship(arguments: dict) -> str:
    """Handle create_relationship tool call"""
    result = powerbi_handler.create_relationship(
        from_table=arguments["from_table"],
        from_column=arguments["from_column"],
        to_table=arguments["to_table"],
        to_column=arguments["to_column"],
    )
    return json.dumps(result, indent=2, ensure_ascii=False)


def handle_delete_relationship(arguments: dict) -> str:
    """Handle delete_relationship tool call"""
    result = powerbi_handler.delete_relationship(
        relationship_name=arguments.get("name") or arguments.get("relationship_name", "")
    )
    return json.dumps(result, indent=2, ensure_ascii=False)


def handle_update_relationship(arguments: dict) -> str:
    """Handle update_relationship tool call"""
    result = powerbi_handler.update_relationship(
        relationship_name=arguments.get("name") or arguments.get("relationship_name", ""),
        is_active=arguments.get("is_active"),
        cross_filtering_behavior=arguments.get("cross_filtering_behavior"),
    )
    return json.dumps(result, indent=2, ensure_ascii=False)


def handle_rename_table(arguments: dict) -> str:
    """Handle rename_table tool call"""
    result = powerbi_handler.rename_table(
        old_name=arguments["old_name"], new_name=arguments["new_name"]
    )
    return json.dumps(result, indent=2, ensure_ascii=False)


def handle_hide_table(arguments: dict) -> str:
    """Handle hide_table tool call"""
    result = powerbi_handler.hide_table(
        table_name=arguments["table_name"],
        is_hidden=arguments.get("is_hidden", arguments.get("hidden", True)),
    )
    return json.dumps(result, indent=2, ensure_ascii=False)


def handle_hide_column(arguments: dict) -> str:
    """Handle hide_column tool call"""
    result = powerbi_handler.hide_column(
        table_name=arguments["table_name"],
        column_name=arguments["column_name"],
        is_hidden=arguments.get("is_hidden", arguments.get("hidden", True)),
    )
    return json.dumps(result, indent=2, ensure_ascii=False)


def handle_refresh_partition(arguments: dict) -> str:
    """Handle refresh_partition tool call"""
    result = powerbi_handler.refresh_partition(
        table_name=arguments["table_name"],
        partition_name=arguments.get("partition_name"),  # optional
    )
    return json.dumps(result, indent=2, ensure_ascii=False)


def handle_refresh_database(arguments: dict) -> str:
    """Handle refresh_database tool call"""
    result = powerbi_handler.refresh_database()
    return json.dumps(result, indent=2, ensure_ascii=False)


def handle_get_table_dependencies(arguments: dict) -> str:
    """Handle get_table_dependencies tool call"""
    result = powerbi_handler.get_table_dependencies(table_name=arguments["table_name"])
    return json.dumps(result, indent=2, ensure_ascii=False)


# Map tool names to handlers
PRIORITY_3_HANDLERS = {
    "update_dax_measure": handle_update_dax_measure,
    "create_calculated_column": handle_create_calculated_column,
    "delete_column": handle_delete_column,
    "update_calculated_column": handle_update_calculated_column,
    "create_relationship": handle_create_relationship,
    "delete_relationship": handle_delete_relationship,
    "update_relationship": handle_update_relationship,
    "rename_table": handle_rename_table,
    "hide_table": handle_hide_table,
    "hide_column": handle_hide_column,
    "refresh_partition": handle_refresh_partition,
    "refresh_database": handle_refresh_database,
    "get_table_dependencies": handle_get_table_dependencies,
}

# Export
__all__ = ["PRIORITY_3_HANDLERS"]
