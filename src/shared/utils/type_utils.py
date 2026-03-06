"""
Type utility functions for MCP server.

Provides type checking, validation, and conversion utilities.
"""

import inspect
import typing
from typing import Any, Callable, Dict, List, Optional, Set, Tuple, Type, Union, get_type_hints


def is_optional_type(type_hint: Any) -> bool:
    """
    Check if a type hint is Optional (i.e., Union[SomeType, None]).
    
    Args:
        type_hint: Type hint to check
    
    Returns:
        True if type is Optional, False otherwise
    """
    origin = getattr(type_hint, "__origin__", None)
    
    if origin is Union:
        args = getattr(type_hint, "__args__", ())
        return type(None) in args
    
    return False


def get_optional_inner_type(type_hint: Any) -> Optional[Any]:
    """
    Get the inner type from an Optional type hint.
    
    Args:
        type_hint: Optional type hint
    
    Returns:
        Inner type if Optional, None otherwise
    """
    if not is_optional_type(type_hint):
        return None
    
    origin = getattr(type_hint, "__origin__", None)
    args = getattr(type_hint, "__args__", ())
    
    if origin is Union:
        # Return the non-None type
        for arg in args:
            if arg is not type(None):
                return arg
    
    return None


def is_list_type(type_hint: Any) -> bool:
    """
    Check if a type hint is List or list.
    
    Args:
        type_hint: Type hint to check
    
    Returns:
        True if type is List, False otherwise
    """
    origin = getattr(type_hint, "__origin__", None)
    
    if origin is list or origin is List:
        return True
    
    return type_hint is list or type_hint is List


def get_list_item_type(type_hint: Any) -> Optional[Any]:
    """
    Get the item type from a List type hint.
    
    Args:
        type_hint: List type hint
    
    Returns:
        Item type if List, None otherwise
    """
    if not is_list_type(type_hint):
        return None
    
    origin = getattr(type_hint, "__origin__", None)
    args = getattr(type_hint, "__args__", ())
    
    if origin is list or origin is List:
        if args:
            return args[0]
    
    return Any


def is_dict_type(type_hint: Any) -> bool:
    """
    Check if a type hint is Dict or dict.
    
    Args:
        type_hint: Type hint to check
    
    Returns:
        True if type is Dict, False otherwise
    """
    origin = getattr(type_hint, "__origin__", None)
    
    if origin is dict or origin is Dict:
        return True
    
    return type_hint is dict or type_hint is Dict


def get_dict_key_value_types(type_hint: Any) -> Tuple[Optional[Any], Optional[Any]]:
    """
    Get key and value types from a Dict type hint.
    
    Args:
        type_hint: Dict type hint
    
    Returns:
        Tuple of (key_type, value_type) if Dict, (None, None) otherwise
    """
    if not is_dict_type(type_hint):
        return None, None
    
    origin = getattr(type_hint, "__origin__", None)
    args = getattr(type_hint, "__args__", ())
    
    if origin is dict or origin is Dict:
        if len(args) >= 2:
            return args[0], args[1]
    
    return Any, Any


def is_union_type(type_hint: Any) -> bool:
    """
    Check if a type hint is a Union.
    
    Args:
        type_hint: Type hint to check
    
    Returns:
        True if type is Union, False otherwise
    """
    origin = getattr(type_hint, "__origin__", None)
    return origin is Union


def get_union_types(type_hint: Any) -> Tuple[Any, ...]:
    """
    Get the types from a Union type hint.
    
    Args:
        type_hint: Union type hint
    
    Returns:
        Tuple of types in the Union
    """
    if not is_union_type(type_hint):
        return (type_hint,)
    
    args = getattr(type_hint, "__args__", ())
    return args


def is_instance(value: Any, type_hint: Any) -> bool:
    """
    Check if a value matches a type hint.
    
    Args:
        value: Value to check
        type_hint: Type hint to check against
    
    Returns:
        True if value matches type hint, False otherwise
    """
    # Handle None separately
    if value is None:
        return is_optional_type(type_hint)
    
    # Handle Union types
    if is_union_type(type_hint):
        union_types = get_union_types(type_hint)
        return any(is_instance(value, t) for t in union_types)
    
    # Handle Optional types
    if is_optional_type(type_hint):
        inner_type = get_optional_inner_type(type_hint)
        if inner_type:
            return is_instance(value, inner_type)
    
    # Handle List types
    if is_list_type(type_hint):
        if not isinstance(value, list):
            return False
        
        item_type = get_list_item_type(type_hint)
        if item_type and item_type is not Any:
            return all(is_instance(item, item_type) for item in value)
        
        return True
    
    # Handle Dict types
    if is_dict_type(type_hint):
        if not isinstance(value, dict):
            return False
        
        key_type, value_type = get_dict_key_value_types(type_hint)
        
        if key_type and key_type is not Any:
            if not all(is_instance(k, key_type) for k in value.keys()):
                return False
        
        if value_type and value_type is not Any:
            if not all(is_instance(v, value_type) for v in value.values()):
                return False
        
        return True
    
    # Handle simple types
    try:
        if type_hint is Any:
            return True
        
        # Handle type aliases and forward references
        if isinstance(type_hint, str):
            # Try to evaluate the string type hint
            try:
                type_hint = eval(type_hint, globals(), locals())
            except Exception:
                # Can't evaluate, assume it's valid
                return True
        
        return isinstance(value, type_hint)
    except (TypeError, AttributeError):
        # Type hint might be a special form we don't handle
        return True


def validate_type(value: Any, type_hint: Any, name: str = "value") -> None:
    """
    Validate that a value matches a type hint, raising TypeError if not.
    
    Args:
        value: Value to validate
        type_hint: Type hint to validate against
        name: Name of the value for error message
    
    Raises:
        TypeError: If value doesn't match type hint
    """
    if not is_instance(value, type_hint):
        raise TypeError(f"{name} must be of type {type_hint}, got {type(value)}")


def get_function_type_hints(func: Callable) -> Dict[str, Any]:
    """
    Get type hints for a function's parameters and return type.
    
    Args:
        func: Function to get type hints for
    
    Returns:
        Dictionary of parameter names to type hints, with "__return__" key for return type
    """
    try:
        type_hints = get_type_hints(func)
    except (NameError, AttributeError):
        # Fallback for functions without type hints
        type_hints = {}
    
    # Get return type hint
    return_type = type_hints.get("return", Any)
    
    # Remove return type from parameter hints
    param_hints = {k: v for k, v in type_hints.items() if k != "return"}
    
    # Add return type with special key
    param_hints["__return__"] = return_type
    
    return param_hints


def coerce_to_type(value: Any, target_type: Any) -> Any:
    """
    Attempt to coerce a value to a target type.
    
    Args:
        value: Value to coerce
        target_type: Target type
    
    Returns:
        Coerced value
    
    Raises:
        ValueError: If coercion fails
    """
    # If already the right type, return as-is
    if is_instance(value, target_type):
        return value
    
    # Handle None
    if value is None:
        if is_optional_type(target_type):
            return None
        raise ValueError(f"Cannot coerce None to non-Optional type {target_type}")
    
    # Handle string conversions
    if target_type is str:
        return str(value)
    
    # Handle integer conversions
    if target_type is int:
        try:
            return int(value)
        except (ValueError, TypeError):
            raise ValueError(f"Cannot coerce {value!r} to int")
    
    # Handle float conversions
    if target_type is float:
        try:
            return float(value)
        except (ValueError, TypeError):
            raise ValueError(f"Cannot coerce {value!r} to float")
    
    # Handle boolean conversions
    if target_type is bool:
        if isinstance(value, str):
            value_lower = value.lower()
            if value_lower in ("true", "1", "yes", "on", "y"):
                return True
            elif value_lower in ("false", "0", "no", "off", "n"):
                return False
        
        try:
            return bool(value)
        except (ValueError, TypeError):
            raise ValueError(f"Cannot coerce {value!r} to bool")
    
    # Handle list conversions
    if is_list_type(target_type):
        if not isinstance(value, list):
            # Try to convert single value to list
            value = [value]
        
        item_type = get_list_item_type(target_type)
        if item_type and item_type is not Any:
            return [coerce_to_type(item, item_type) for item in value]
        
        return value
    
    # Handle dict conversions
    if is_dict_type(target_type):
        if not isinstance(value, dict):
            raise ValueError(f"Cannot coerce {type(value)} to dict")
        
        key_type, value_type = get_dict_key_value_types(target_type)
        
        result = {}
        for k, v in value.items():
            coerced_key = coerce_to_type(k, key_type) if key_type and key_type is not Any else k
            coerced_value = coerce_to_type(v, value_type) if value_type and value_type is not Any else v
            result[coerced_key] = coerced_value
        
        return result
    
    # For other types, try direct instantiation
    try:
        return target_type(value)
    except (TypeError, ValueError):
        raise ValueError(f"Cannot coerce {value!r} to {target_type}")


def get_type_name(type_hint: Any) -> str:
    """
    Get a human-readable name for a type hint.
    
    Args:
        type_hint: Type hint
    
    Returns:
        Human-readable type name
    """
    if type_hint is Any:
        return "Any"
    
    if type_hint is type(None):
        return "None"
    
    if isinstance(type_hint, type):
        return type_hint.__name__
    
    # Handle generic types
    origin = getattr(type_hint, "__origin__", None)
    args = getattr(type_hint, "__args__", ())
    
    if origin is Union:
        type_names = [get_type_name(arg) for arg in args]
        return f"Union[{', '.join(type_names)}]"
    
    if origin is list or origin is List:
        if args:
            item_type = get_type_name(args[0])
            return f"List[{item_type}]"
        return "List"
    
    if origin is dict or origin is Dict:
        if len(args) >= 2:
            key_type = get_type_name(args[0])
            value_type = get_type_name(args[1])
            return f"Dict[{key_type}, {value_type}]"
        return "Dict"
    
    if origin:
        return str(type_hint)
    
    return str(type_hint)