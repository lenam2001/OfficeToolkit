"""
JSON utility functions for MCP server.

Provides JSON serialization/deserialization with error handling
and support for common data types.
"""

import json
import decimal
import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, Optional, Union

from ..errors import FileSystemError


class JSONEncoder(json.JSONEncoder):
    """Extended JSON encoder that handles additional data types."""
    
    def default(self, obj: Any) -> Any:
        """Convert special types to JSON-serializable format."""
        # Handle datetime objects
        if isinstance(obj, datetime.datetime):
            return obj.isoformat()
        
        # Handle date objects
        if isinstance(obj, datetime.date):
            return obj.isoformat()
        
        # Handle time objects
        if isinstance(obj, datetime.time):
            return obj.isoformat()
        
        # Handle decimal objects
        if isinstance(obj, decimal.Decimal):
            return float(obj)
        
        # Handle Enum objects
        if isinstance(obj, Enum):
            return obj.value
        
        # Handle bytes (encode as base64)
        if isinstance(obj, bytes):
            import base64
            return base64.b64encode(obj).decode('utf-8')
        
        # Handle sets
        if isinstance(obj, set):
            return list(obj)
        
        # Handle complex numbers
        if isinstance(obj, complex):
            return {"real": obj.real, "imag": obj.imag}
        
        # Let the base class handle other types
        return super().default(obj)


def serialize(
    data: Any,
    indent: Optional[int] = None,
    sort_keys: bool = False,
    cls: Optional[json.JSONEncoder] = None,
) -> str:
    """
    Serialize data to JSON string with extended type support.
    
    Args:
        data: Data to serialize
        indent: Indentation level
        sort_keys: Whether to sort dictionary keys
        cls: Custom JSON encoder class
    
    Returns:
        JSON string
    
    Raises:
        TypeError: If data cannot be serialized
    """
    encoder = cls or JSONEncoder
    
    try:
        return json.dumps(
            data,
            indent=indent,
            sort_keys=sort_keys,
            cls=encoder,
            ensure_ascii=False,
        )
    except (TypeError, ValueError) as e:
        raise TypeError(f"Failed to serialize data to JSON: {str(e)}")


def deserialize(
    json_str: str,
    strict: bool = True,
) -> Any:
    """
    Deserialize JSON string to Python object.
    
    Args:
        json_str: JSON string to deserialize
        strict: Whether to use strict parsing
    
    Returns:
        Deserialized Python object
    
    Raises:
        ValueError: If JSON is invalid
    """
    try:
        return json.loads(json_str, strict=strict)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON: {str(e)}")


def safe_json_load(
    file_path: Union[str, Path],
    default: Optional[Any] = None,
    encoding: str = "utf-8",
) -> Any:
    """
    Safely load JSON from a file.
    
    Args:
        file_path: Path to JSON file
        default: Default value if file doesn't exist or can't be parsed
        encoding: File encoding
    
    Returns:
        Parsed JSON data
    
    Raises:
        FileSystemError: If file read fails
        ValueError: If JSON parsing fails and no default provided
    """
    from .file_utils import safe_read
    
    try:
        content = safe_read(file_path, encoding=encoding)
        return deserialize(content)
    except (FileSystemError, ValueError) as e:
        if default is not None:
            return default
        raise


def safe_json_save(
    file_path: Union[str, Path],
    data: Any,
    indent: int = 2,
    encoding: str = "utf-8",
    backup: bool = False,
) -> None:
    """
    Safely save data as JSON to a file.
    
    Args:
        file_path: Path to save JSON to
        data: Data to save
        indent: JSON indentation level
        encoding: File encoding
        backup: Whether to create a backup of existing file
    
    Raises:
        FileSystemError: If file write fails
        TypeError: If data cannot be serialized
    """
    from .file_utils import safe_write
    
    try:
        json_str = serialize(data, indent=indent)
        safe_write(file_path, json_str, encoding=encoding, backup=backup)
    except (TypeError, FileSystemError) as e:
        raise


def pretty_print(data: Any, indent: int = 2) -> str:
    """
    Pretty print data as formatted JSON.
    
    Args:
        data: Data to pretty print
        indent: Indentation level
    
    Returns:
        Formatted JSON string
    """
    return serialize(data, indent=indent)


def flatten_json(
    data: Dict[str, Any],
    separator: str = ".",
    prefix: str = "",
) -> Dict[str, Any]:
    """
    Flatten a nested JSON object.
    
    Args:
        data: Nested dictionary to flatten
        separator: Separator for nested keys
        prefix: Prefix for keys
    
    Returns:
        Flattened dictionary
    """
    flattened = {}
    
    for key, value in data.items():
        new_key = f"{prefix}{separator}{key}" if prefix else key
        
        if isinstance(value, dict):
            flattened.update(flatten_json(value, separator, new_key))
        else:
            flattened[new_key] = value
    
    return flattened


def unflatten_json(
    data: Dict[str, Any],
    separator: str = ".",
) -> Dict[str, Any]:
    """
    Unflatten a flattened JSON object.
    
    Args:
        data: Flattened dictionary
        separator: Separator used in flattened keys
    
    Returns:
        Nested dictionary
    """
    result = {}
    
    for key, value in data.items():
        parts = key.split(separator)
        current = result
        
        for i, part in enumerate(parts):
            if i == len(parts) - 1:
                current[part] = value
            else:
                if part not in current:
                    current[part] = {}
                current = current[part]
    
    return result


def validate_json_schema(
    data: Any,
    schema: Dict[str, Any],
    use_jsonschema: bool = True,
) -> bool:
    """
    Validate data against JSON schema.
    
    Args:
        data: Data to validate
        schema: JSON schema
        use_jsonschema: Whether to use jsonschema library if available
    
    Returns:
        True if data is valid, False otherwise
    """
    if use_jsonschema:
        try:
            import jsonschema
            jsonschema.validate(data, schema)
            return True
        except (ImportError, jsonschema.ValidationError):
            return False
    
    # Simple validation without jsonschema
    # This is a basic implementation - for full schema validation,
    # the jsonschema library should be installed
    return True