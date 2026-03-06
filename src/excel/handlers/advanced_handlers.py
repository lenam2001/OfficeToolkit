"""
Excel Priority 7 Handlers: Advanced Features
===========================================
Handler functions for Priority 7 Excel tools (formulas, VBA, analysis, protection, data import).
"""

import json
from typing import Any, Dict

# Import COM integration layer
try:
    from ..com_integration.excel_handler import ExcelHandler
except ImportError:
    from excel.com_integration.excel_handler import ExcelHandler


# Tool handlers for Priority 7 (9 tools)

def handle_set_excel_formula(arguments: Dict[str, Any]) -> str:
    """Handle set_excel_formula tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.set_formula(
            sheet_name=arguments["sheet_name"],
            cell_address=arguments["cell_address"],
            formula=arguments["formula"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_run_excel_vba(arguments: Dict[str, Any]) -> str:
    """Handle run_excel_vba tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.run_vba(arguments["macro_name"])
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_refresh_excel_all(arguments: Dict[str, Any]) -> str:
    """Handle refresh_excel_all tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.refresh_all()
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_import_data(arguments: Dict[str, Any]) -> str:
    """Handle excel_import_data tool call (Power Query version)"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.import_data(
            source_path=arguments["source_path"],
            query_name=arguments.get("query_name"),
            file_type=arguments.get("file_type")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_analysis_data_table(arguments: Dict[str, Any]) -> str:
    """Handle analysis_data_table tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.create_data_table(
            sheet_name=arguments["sheet_name"],
            formula_cell=arguments["formula_cell"],
            input1_cell=arguments["input1_cell"],
            input2_cell=arguments.get("input2_cell"),
            row_values=arguments.get("row_values"),
            column_values=arguments.get("column_values")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_analysis_goal_seek(arguments: Dict[str, Any]) -> str:
    """Handle analysis_goal_seek tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.goal_seek(
            sheet_name=arguments["sheet_name"],
            set_cell=arguments["set_cell"],
            to_value=arguments["to_value"],
            by_changing_cell=arguments["by_changing_cell"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_analysis_solver(arguments: Dict[str, Any]) -> str:
    """Handle analysis_solver tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.run_solver(
            sheet_name=arguments["sheet_name"],
            objective_cell=arguments["objective_cell"],
            objective=arguments.get("objective", "max"),
            by_changing_cells=arguments.get("by_changing_cells"),
            constraints=arguments.get("constraints")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_protect_sheet(arguments: Dict[str, Any]) -> str:
    """Handle excel_protect_sheet tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.protect_sheet(
            sheet_name=arguments["sheet_name"],
            password=arguments.get("password"),
            protect_contents=arguments.get("protect_contents", True),
            protect_objects=arguments.get("protect_objects", True)
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_protect_workbook(arguments: Dict[str, Any]) -> str:
    """Handle excel_protect_workbook tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.protect_workbook(
            password=arguments.get("password"),
            protect_structure=arguments.get("protect_structure", True),
            protect_windows=arguments.get("protect_windows", False)
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_merge_cells(arguments: Dict[str, Any]) -> str:
    """Handle excel_merge_cells tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.merge_cells(
            sheet_name=arguments["sheet_name"],
            range_address=arguments["range_address"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_freeze_panes(arguments: Dict[str, Any]) -> str:
    """Handle excel_freeze_panes tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.freeze_panes(
            sheet_name=arguments["sheet_name"],
            cell_address=arguments["cell_address"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_autofit(arguments: Dict[str, Any]) -> str:
    """Handle excel_autofit tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.autofit(
            sheet_name=arguments["sheet_name"],
            range_address=arguments.get("range_address")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


# Export mapping for tool name to handler function
PRIORITY_7_HANDLERS = {
    "set_excel_formula": handle_set_excel_formula,
    "run_excel_vba": handle_run_excel_vba,
    "refresh_excel_all": handle_refresh_excel_all,
    "excel_import_data": handle_excel_import_data,
    "analysis_data_table": handle_analysis_data_table,
    "analysis_goal_seek": handle_analysis_goal_seek,
    "analysis_solver": handle_analysis_solver,
    "excel_protect_sheet": handle_excel_protect_sheet,
    "excel_protect_workbook": handle_excel_protect_workbook,
    "excel_merge_cells": handle_excel_merge_cells,
    "excel_freeze_panes": handle_excel_freeze_panes,
    "excel_autofit": handle_excel_autofit,
}

# Export individual handlers and the mapping
__all__ = [
    "handle_set_excel_formula",
    "handle_run_excel_vba",
    "handle_refresh_excel_all",
    "handle_excel_import_data",
    "handle_analysis_data_table",
    "handle_analysis_goal_seek",
    "handle_analysis_solver",
    "handle_excel_protect_sheet",
    "handle_excel_protect_workbook",
    "handle_excel_merge_cells",
    "handle_excel_freeze_panes",
    "handle_excel_autofit",
    "PRIORITY_7_HANDLERS",
]