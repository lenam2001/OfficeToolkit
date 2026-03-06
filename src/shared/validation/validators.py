"""
Validator utilities for tool parameter validation.

Provides validation functions for checking tool arguments against schemas.
"""

import re
from typing import Any, Dict, List, Optional, Tuple, Union

from .schemas import get_schema, COMMON_SCHEMAS


class ValidationError(Exception):
    """Raised when validation fails."""
    
    def __init__(self, message: str, errors: Optional[List[str]] = None):
        super().__init__(message)
        self.errors = errors or [message]


class Validator:
    """Validator for tool parameters."""
    
    def __init__(self, use_jsonschema: bool = True):
        """
        Initialize validator.
        
        Args:
            use_jsonschema: Whether to use jsonschema library if available
        """
        self.use_jsonschema = use_jsonschema
        self.jsonschema_available = False
        
        if use_jsonschema:
            try:
                import jsonschema
                self.jsonschema = jsonschema
                self.jsonschema_available = True
            except ImportError:
                self.jsonschema_available = False
    
    def validate(self, tool_name: str, arguments: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate tool arguments against schema.
        
        Args:
            tool_name: Name of the tool
            arguments: Arguments to validate
        
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        schema = get_schema(tool_name)
        if not schema:
            # No schema defined for this tool
            return True, []
        
        if self.jsonschema_available:
            return self._validate_with_jsonschema(schema, arguments)
        else:
            return self._validate_manual(schema, arguments)
    
    def _validate_with_jsonschema(self, schema: Dict[str, Any], arguments: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate using jsonschema library."""
        try:
            self.jsonschema.validate(instance=arguments, schema=schema)
            return True, []
        except self.jsonschema.exceptions.ValidationError as e:
            errors = [str(e)]
            return False, errors
        except Exception as e:
            errors = [f"Validation error: {str(e)}"]
            return False, errors
    
    def _validate_manual(self, schema: Dict[str, Any], arguments: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate manually without jsonschema."""
        errors = []
        
        # Check type
        expected_type = schema.get("type")
        if expected_type and not self._check_type(arguments, expected_type):
            errors.append(f"Arguments must be of type {expected_type}")
        
        # Check required properties
        required = schema.get("required", [])
        for prop in required:
            if prop not in arguments:
                errors.append(f"Missing required parameter: {prop}")
        
        # Check properties
        properties = schema.get("properties", {})
        for prop_name, prop_value in arguments.items():
            if prop_name not in properties:
                if schema.get("additionalProperties", True) is False:
                    errors.append(f"Unknown parameter: {prop_name}")
                continue
            
            prop_schema = properties[prop_name]
            prop_errors = self._validate_property(prop_name, prop_value, prop_schema)
            errors.extend(prop_errors)
        
        # Check pattern properties
        pattern_properties = schema.get("patternProperties", {})
        if pattern_properties:
            for prop_name, prop_value in arguments.items():
                for pattern, pattern_schema in pattern_properties.items():
                    if re.match(pattern, prop_name):
                        prop_errors = self._validate_property(prop_name, prop_value, pattern_schema)
                        errors.extend(prop_errors)
        
        return len(errors) == 0, errors
    
    def _validate_property(self, prop_name: str, value: Any, schema: Dict[str, Any]) -> List[str]:
        """Validate a single property against its schema."""
        errors = []
        
        # Check type
        expected_type = schema.get("type")
        if expected_type and not self._check_type(value, expected_type):
            errors.append(f"Parameter '{prop_name}' must be of type {expected_type}")
        
        # Check enum
        enum_values = schema.get("enum")
        if enum_values and value not in enum_values:
            errors.append(f"Parameter '{prop_name}' must be one of {enum_values}")
        
        # Check minimum/maximum for numbers
        if isinstance(value, (int, float)):
            minimum = schema.get("minimum")
            if minimum is not None and value < minimum:
                errors.append(f"Parameter '{prop_name}' must be >= {minimum}")
            
            maximum = schema.get("maximum")
            if maximum is not None and value > maximum:
                errors.append(f"Parameter '{prop_name}' must be <= {maximum}")
        
        # Check minLength/maxLength for strings
        if isinstance(value, str):
            min_length = schema.get("minLength")
            if min_length is not None and len(value) < min_length:
                errors.append(f"Parameter '{prop_name}' must be at least {min_length} characters")
            
            max_length = schema.get("maxLength")
            if max_length is not None and len(value) > max_length:
                errors.append(f"Parameter '{prop_name}' must be at most {max_length} characters")
            
            # Check pattern
            pattern = schema.get("pattern")
            if pattern and not re.match(pattern, value):
                errors.append(f"Parameter '{prop_name}' does not match pattern: {pattern}")
        
        # Check minItems/maxItems for arrays
        if isinstance(value, list):
            min_items = schema.get("minItems")
            if min_items is not None and len(value) < min_items:
                errors.append(f"Parameter '{prop_name}' must have at least {min_items} items")
            
            max_items = schema.get("maxItems")
            if max_items is not None and len(value) > max_items:
                errors.append(f"Parameter '{prop_name}' must have at most {max_items} items")
            
            # Check items schema
            items_schema = schema.get("items")
            if items_schema:
                for i, item in enumerate(value):
                    item_errors = self._validate_property(f"{prop_name}[{i}]", item, items_schema)
                    errors.extend(item_errors)
        
        # Recursively validate objects
        if isinstance(value, dict) and schema.get("type") == "object":
            nested_schema = schema.get("properties", {})
            nested_required = schema.get("required", [])
            additional_props = schema.get("additionalProperties", True)
            
            # Check required nested properties
            for req_prop in nested_required:
                if req_prop not in value:
                    errors.append(f"Missing required nested parameter: {prop_name}.{req_prop}")
            
            # Check nested properties
            for nested_name, nested_value in value.items():
                if nested_name in nested_schema:
                    nested_prop_schema = nested_schema[nested_name]
                    nested_errors = self._validate_property(
                        f"{prop_name}.{nested_name}", nested_value, nested_prop_schema
                    )
                    errors.extend(nested_errors)
                elif additional_props is False:
                    errors.append(f"Unknown nested parameter: {prop_name}.{nested_name}")
        
        return errors
    
    def _check_type(self, value: Any, expected_type: Union[str, List[str]]) -> bool:
        """Check if value matches expected type."""
        if isinstance(expected_type, list):
            return any(self._check_type(value, t) for t in expected_type)
        
        type_map = {
            "string": str,
            "number": (int, float),
            "integer": int,
            "boolean": bool,
            "array": list,
            "object": dict,
            "null": type(None),
        }
        
        if expected_type not in type_map:
            return True  # Unknown type, skip validation
        
        expected_type_class = type_map[expected_type]
        
        if isinstance(expected_type_class, tuple):
            return isinstance(value, expected_type_class)
        return isinstance(value, expected_type_class)


def validate_tool_arguments(tool_name: str, arguments: Dict[str, Any]) -> None:
    """
    Validate tool arguments and raise ValidationError if invalid.
    
    Args:
        tool_name: Name of the tool
        arguments: Arguments to validate
    
    Raises:
        ValidationError: If validation fails
    """
    validator = Validator()
    is_valid, errors = validator.validate(tool_name, arguments)
    
    if not is_valid:
        raise ValidationError(f"Invalid arguments for tool '{tool_name}'", errors)


def validate_required_parameters(tool_name: str, arguments: Dict[str, Any]) -> None:
    """
    Validate only required parameters (simpler validation).
    
    Args:
        tool_name: Name of the tool
        arguments: Arguments to validate
    
    Raises:
        ValidationError: If required parameters are missing
    """
    schema = get_schema(tool_name)
    if not schema:
        return
    
    required = schema.get("required", [])
    missing = [param for param in required if param not in arguments]
    
    if missing:
        raise ValidationError(f"Missing required parameters: {', '.join(missing)}")


# Global validator instance
_validator_instance: Optional[Validator] = None


def get_validator() -> Validator:
    """Get or create global validator instance."""
    global _validator_instance
    
    if _validator_instance is None:
        _validator_instance = Validator()
    
    return _validator_instance