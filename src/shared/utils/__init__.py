"""
Utility functions for MCP server.

Provides common utilities for file operations, JSON handling,
type checking, and other shared functionality.
"""

from .file_utils import (
    ensure_directory_exists,
    ensure_parent_exists,
    safe_write,
    safe_read,
    get_absolute_path,
    find_file,
    create_temp_file,
    normalize_path,
    path_exists,
    get_file_size,
)
from .json_utils import (
    JSONEncoder,
    serialize,
    deserialize,
    safe_json_load,
    safe_json_save,
    pretty_print,
    flatten_json,
    unflatten_json,
    validate_json_schema,
)
from .type_utils import (
    is_optional_type,
    get_optional_inner_type,
    is_list_type,
    get_list_item_type,
    is_dict_type,
    get_dict_key_value_types,
    is_union_type,
    get_union_types,
    is_instance,
    validate_type,
    get_function_type_hints,
    coerce_to_type,
    get_type_name,
)

__all__ = [
    # File utilities
    "ensure_directory_exists",
    "ensure_parent_exists",
    "safe_write",
    "safe_read",
    "get_absolute_path",
    "find_file",
    "create_temp_file",
    "normalize_path",
    "path_exists",
    "get_file_size",
    
    # JSON utilities
    "JSONEncoder",
    "serialize",
    "deserialize",
    "safe_json_load",
    "safe_json_save",
    "pretty_print",
    "flatten_json",
    "unflatten_json",
    "validate_json_schema",
    
    # Type utilities
    "is_optional_type",
    "get_optional_inner_type",
    "is_list_type",
    "get_list_item_type",
    "is_dict_type",
    "get_dict_key_value_types",
    "is_union_type",
    "get_union_types",
    "is_instance",
    "validate_type",
    "get_function_type_hints",
    "coerce_to_type",
    "get_type_name",
]