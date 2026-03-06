# src/ontology/parser/__init__.py
"""
DAX Parser Module for Unified Ontology

Provides semantic parsing of DAX expressions using Tabular Editor 3 .NET DLLs.
This module enables dependency extraction, syntax validation, and AST generation.
"""

from .dax_parser_service import (
    BaseDaxParser,
    DaxAstNode,
    DaxParseError,
    DaxParseResult,
    DaxParserService,
    DaxSyntaxError,
    DaxToken,
    DaxTokenType,
    TabularEditorDaxParser,
    get_dax_parser_service,
)
from .dax_validator import DaxValidator

__all__ = [
    # Main service and factory
    "DaxParserService",
    "get_dax_parser_service",
    # Parser implementation
    "BaseDaxParser",
    "TabularEditorDaxParser",
    # Data classes
    "DaxParseResult",
    "DaxAstNode",
    "DaxToken",
    "DaxTokenType",
    # Exceptions
    "DaxParseError",
    "DaxSyntaxError",
    # Validator
    "DaxValidator",
]

__version__ = "0.1.0"
__author__ = "MsOffice Toolkit Team"


# Convenience function for quick parsing
def parse_dax_expression(
    expression: str, parser_type: str = "tabular_editor"
) -> DaxParseResult:
    """
    Convenience function for parsing DAX expressions.

    Args:
        expression: DAX expression string
        parser_type: Parser type (must be "tabular_editor")

    Returns:
        DaxParseResult with parsing results
    """
    parser = get_dax_parser_service(parser_type)
    return parser.parse_expression(expression)


def extract_dax_dependencies(
    expression: str, parser_type: str = "tabular_editor"
) -> set:
    """
    Convenience function for extracting dependencies from DAX expressions.

    Args:
        expression: DAX expression string
        parser_type: Parser type (must be "tabular_editor")

    Returns:
        Set of dependency identifiers
    """
    parser = get_dax_parser_service(parser_type)
    return parser.extract_dependencies(expression)


def validate_dax_syntax(
    expression: str, parser_type: str = "tabular_editor"
) -> tuple[bool, list[str]]:
    """
    Convenience function for validating DAX syntax.

    Args:
        expression: DAX expression string
        parser_type: Parser type (must be "tabular_editor")

    Returns:
        Tuple of (is_valid, error_messages)
    """
    parser = get_dax_parser_service(parser_type)
    return parser.validate_syntax(expression)
