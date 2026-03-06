"""
Excel Priority 8 Handlers: Audit & Tracing
==========================================
Handler functions for Priority 8 Excel tools (formula auditing, error checking).
"""

import json
from typing import Any, Dict

# Import COM integration layer
try:
    from ..com_integration.excel_handler import ExcelHandler
except ImportError:
    from excel.com_integration.excel_handler import ExcelHandler


# Tool handlers for Priority 8 (3 tools)

def handle_audit_trace_precedents(arguments: Dict[str, Any]) -> str:
    """Handle audit_trace_precedents tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.trace_precedents(
            sheet_name=arguments["sheet_name"],
            cell_address=arguments["cell_address"]
        )
        # No save needed for audit tools
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_audit_trace_dependents(arguments: Dict[str, Any]) -> str:
    """Handle audit_trace_dependents tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.trace_dependents(
            sheet_name=arguments["sheet_name"],
            cell_address=arguments["cell_address"]
        )
        # No save needed for audit tools
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_audit_error_check(arguments: Dict[str, Any]) -> str:
    """Handle audit_error_check tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.check_errors(
            sheet_name=arguments["sheet_name"],
            range_address=arguments.get("range_address")
        )
        # No save needed for audit tools
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


# Export mapping for tool name to handler function
PRIORITY_8_HANDLERS = {
    "audit_trace_precedents": handle_audit_trace_precedents,
    "audit_trace_dependents": handle_audit_trace_dependents,
    "audit_error_check": handle_audit_error_check,
}

# Export individual handlers and the mapping
__all__ = [
    "handle_audit_trace_precedents",
    "handle_audit_trace_dependents",
    "handle_audit_error_check",
    "PRIORITY_8_HANDLERS",
]