"""
Excel Priority 2 Handlers: Visualization & Reporting
===================================================
Handler functions for Priority 2 Excel tools (formatting, charts, validation, etc.).
"""

import json
from typing import Any, Dict

# Import COM integration layer
try:
    from ..com_integration.excel_handler import ExcelHandler
except ImportError:
    from excel.com_integration.excel_handler import ExcelHandler


# Tool handlers for Priority 2 (6 tools)

def handle_excel_conditional_format(arguments: Dict[str, Any]) -> str:
    """Handle excel_conditional_format tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.add_conditional_format(
            sheet_name=arguments["sheet_name"],
            range_address=arguments["range_address"],
            format_type=arguments["format_type"],
            criteria=arguments.get("criteria", {})
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_export_pdf(arguments: Dict[str, Any]) -> str:
    """Handle excel_export_pdf tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.export_pdf(
            output_path=arguments["output_path"],
            sheet_name=arguments.get("sheet_name")
        )
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_create_chart(arguments: Dict[str, Any]) -> str:
    """Handle excel_create_chart tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.create_chart(
            sheet_name=arguments["sheet_name"],
            data_range=arguments["data_range"],
            chart_type=arguments.get("chart_type", "column"),
            chart_title=arguments.get("chart_title", ""),
            dest_cell=arguments.get("dest_cell", "E1")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_format_cell(arguments: Dict[str, Any]) -> str:
    """Handle excel_format_cell tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        
        # Build format options from font_dict, fill_dict, border_dict
        format_options = {}
        
        font_dict = arguments.get("font_dict", {})
        if font_dict:
            if "bold" in font_dict:
                format_options["font_bold"] = font_dict["bold"]
            if "italic" in font_dict:
                format_options["font_italic"] = font_dict["italic"]
            if "size" in font_dict:
                format_options["font_size"] = font_dict["size"]
            if "color" in font_dict:
                format_options["font_color"] = font_dict["color"]
        
        fill_dict = arguments.get("fill_dict", {})
        if fill_dict and "color" in fill_dict:
            format_options["fill_color"] = fill_dict["color"]
        
        result = handler.format_cell(
            sheet_name=arguments["sheet_name"],
            range_address=arguments["range_address"],
            **format_options
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_data_validation(arguments: Dict[str, Any]) -> str:
    """Handle excel_data_validation tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.add_data_validation(
            sheet_name=arguments["sheet_name"],
            range_address=arguments["range_address"],
            validation_type=arguments["validation_type"],
            formula=arguments.get("formula"),
            values=arguments.get("values")
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


def handle_excel_add_comment(arguments: Dict[str, Any]) -> str:
    """Handle excel_add_comment tool call"""
    try:
        handler = ExcelHandler(arguments.get("filepath"))
        result = handler.add_comment(
            sheet_name=arguments["sheet_name"],
            cell_address=arguments["cell_address"],
            comment_text=arguments["comment_text"]
        )
        handler.save()
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)


# Export mapping for tool name to handler function
PRIORITY_2_HANDLERS = {
    "excel_conditional_format": handle_excel_conditional_format,
    "excel_export_pdf": handle_excel_export_pdf,
    "excel_create_chart": handle_excel_create_chart,
    "excel_format_cell": handle_excel_format_cell,
    "excel_data_validation": handle_excel_data_validation,
    "excel_add_comment": handle_excel_add_comment,
}

# Export individual handlers and the mapping
__all__ = [
    "handle_excel_conditional_format",
    "handle_excel_export_pdf",
    "handle_excel_create_chart",
    "handle_excel_format_cell",
    "handle_excel_data_validation",
    "handle_excel_add_comment",
    "PRIORITY_2_HANDLERS",
]