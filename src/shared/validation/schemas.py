"""
JSON schemas for tool parameter validation.

Defines schemas for validating tool arguments to ensure
type safety and required parameters.
"""

from typing import Any, Dict, List, Optional, Union

# Base schema types
Schema = Dict[str, Any]

# Common schema definitions
COMMON_SCHEMAS = {
    "file_path": {
        "type": "string",
        "description": "Path to a file",
        "pattern": r"^[a-zA-Z]:\\(?:[^\\/:*?\"<>|\r\n]+\\)*[^\\/:*?\"<>|\r\n]+$|^[\\/].+",
    },
    "workbook_path": {
        "type": "string",
        "description": "Path to an Excel workbook",
        "pattern": r"^.*\.(xlsx|xlsm|xls|xlsb)$",
    },
    "worksheet_name": {
        "type": "string",
        "description": "Name of a worksheet",
        "minLength": 1,
        "maxLength": 31,
    },
    "cell_range": {
        "type": "string",
        "description": "Excel cell range (e.g., A1:B10)",
        "pattern": r"^[A-Z]{1,3}[0-9]{1,7}(:[A-Z]{1,3}[0-9]{1,7})?$",
    },
    "formula": {
        "type": "string",
        "description": "Excel formula",
        "minLength": 1,
    },
    "boolean": {
        "type": "boolean",
        "description": "Boolean value",
    },
    "integer": {
        "type": "integer",
        "description": "Integer value",
    },
    "number": {
        "type": "number",
        "description": "Numeric value",
    },
    "string": {
        "type": "string",
        "description": "String value",
    },
    "array": {
        "type": "array",
        "description": "Array of values",
    },
    "object": {
        "type": "object",
        "description": "Object with key-value pairs",
    },
}

# Excel tool schemas
EXCEL_SCHEMAS = {
    "excel_open_workbook": {
        "type": "object",
        "required": ["file_path"],
        "properties": {
            "file_path": COMMON_SCHEMAS["workbook_path"],
            "visible": COMMON_SCHEMAS["boolean"],
            "read_only": COMMON_SCHEMAS["boolean"],
        },
        "additionalProperties": False,
    },
    "excel_read_cell": {
        "type": "object",
        "required": ["workbook_path", "worksheet_name", "cell_address"],
        "properties": {
            "workbook_path": COMMON_SCHEMAS["workbook_path"],
            "worksheet_name": COMMON_SCHEMAS["worksheet_name"],
            "cell_address": {
                "type": "string",
                "description": "Cell address (e.g., A1)",
                "pattern": r"^[A-Z]{1,3}[0-9]{1,7}$",
            },
        },
        "additionalProperties": False,
    },
    "excel_write_cell": {
        "type": "object",
        "required": ["workbook_path", "worksheet_name", "cell_address", "value"],
        "properties": {
            "workbook_path": COMMON_SCHEMAS["workbook_path"],
            "worksheet_name": COMMON_SCHEMAS["worksheet_name"],
            "cell_address": {
                "type": "string",
                "description": "Cell address (e.g., A1)",
                "pattern": r"^[A-Z]{1,3}[0-9]{1,7}$",
            },
            "value": {
                "type": ["string", "number", "boolean", "null"],
                "description": "Value to write",
            },
        },
        "additionalProperties": False,
    },
}

# Power BI tool schemas
POWERBI_SCHEMAS = {
    "powerbi_get_model_info": {
        "type": "object",
        "properties": {
            "port": {
                "type": "integer",
                "description": "Power BI Desktop port",
                "minimum": 1,
                "maximum": 65535,
            },
        },
        "additionalProperties": False,
    },
    "powerbi_execute_dax": {
        "type": "object",
        "required": ["port", "dax_query"],
        "properties": {
            "port": {
                "type": "integer",
                "description": "Power BI Desktop port",
                "minimum": 1,
                "maximum": 65535,
            },
            "dax_query": {
                "type": "string",
                "description": "DAX query to execute",
                "minLength": 1,
            },
        },
        "additionalProperties": False,
    },
}

# Utility tool schemas
UTILITY_SCHEMAS = {
    "utility_echo": {
        "type": "object",
        "required": ["message"],
        "properties": {
            "message": COMMON_SCHEMAS["string"],
        },
        "additionalProperties": False,
    },
}

# Combine all schemas
ALL_SCHEMAS = {**EXCEL_SCHEMAS, **POWERBI_SCHEMAS, **UTILITY_SCHEMAS}


def get_schema(tool_name: str) -> Optional[Schema]:
    """
    Get schema for a tool by name.
    
    Args:
        tool_name: Name of the tool
    
    Returns:
        Schema dictionary or None if not found
    """
    return ALL_SCHEMAS.get(tool_name)


def validate_schema_exists(tool_name: str) -> bool:
    """
    Check if a schema exists for a tool.
    
    Args:
        tool_name: Name of the tool
    
    Returns:
        True if schema exists, False otherwise
    """
    return tool_name in ALL_SCHEMAS


def get_required_parameters(tool_name: str) -> List[str]:
    """
    Get required parameters for a tool.
    
    Args:
        tool_name: Name of the tool
    
    Returns:
        List of required parameter names
    """
    schema = get_schema(tool_name)
    if not schema:
        return []
    
    return schema.get("required", [])


def get_parameter_description(tool_name: str, param_name: str) -> Optional[str]:
    """
    Get description for a tool parameter.
    
    Args:
        tool_name: Name of the tool
        param_name: Name of the parameter
    
    Returns:
        Parameter description or None if not found
    """
    schema = get_schema(tool_name)
    if not schema:
        return None
    
    properties = schema.get("properties", {})
    param_schema = properties.get(param_name, {})
    
    return param_schema.get("description")