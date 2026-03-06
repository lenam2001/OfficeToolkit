# src/ontology/parser/dax_parser_service.py
"""
DAX Parser Service for Unified Ontology

Provides semantic parsing of DAX expressions using Tabular Editor 3 .NET DLLs.
This service enables dependency extraction, syntax validation, and AST generation.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class DaxParseError(Exception):
    """Exception raised when DAX parsing fails."""

    message: str
    expression: str | None

    def __init__(self, message: str, expression: str | None = None):
        self.message = message
        self.expression = expression
        super().__init__(f"{message} (Expression: {expression or 'Unknown'})")


class DaxSyntaxError(DaxParseError):
    """Exception raised for DAX syntax errors."""


class DaxTokenType(str, Enum):
    """Types of tokens in DAX expressions."""

    # Basic tokens
    WHITESPACE = "whitespace"
    IDENTIFIER = "identifier"
    COLUMN_NAME = "column_name"
    TABLE_NAME = "table_name"
    MEASURE_NAME = "measure_name"
    FUNCTION = "function"
    NUMBER = "number"
    STRING = "string"
    BOOLEAN = "boolean"
    OPERATOR = "operator"
    LOGICAL = "logical"
    KEYWORD = "keyword"
    PAREN_OPEN = "paren_open"
    PAREN_CLOSE = "paren_close"
    BRACKET_OPEN = "bracket_open"
    BRACKET_CLOSE = "bracket_close"
    COMMA = "comma"
    PERIOD = "period"

    # DAX-specific categories
    AGGREGATION = "aggregation"
    FILTER = "filter"
    TIME_INTELLIGENCE = "time_intelligence"
    RELATIONSHIP = "relationship"
    TABLE_CONSTRUCTOR = "table_constructor"

    # Special
    UNKNOWN = "unknown"


@dataclass
class DaxToken:
    """A token in a DAX expression."""

    type: DaxTokenType
    value: str
    position: int
    length: int

    def to_dict(self) -> dict[str, Any]:
        """Convert token to dictionary."""
        return {
            "type": self.type.value,
            "value": self.value,
            "position": self.position,
            "length": self.length,
        }


@dataclass
class DaxAstNode:
    """A node in the DAX AST."""

    node_type: str
    value: str
    children: list["DaxAstNode"] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert AST node to dictionary."""
        return {
            "node_type": self.node_type,
            "value": self.value,
            "children": [child.to_dict() for child in self.children],
            "metadata": self.metadata,
        }


@dataclass
class DaxParseResult:
    """Result of DAX parsing operation."""

    # Core results
    is_valid: bool = False
    ast: DaxAstNode | None = None
    tokens: list[DaxToken] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    # Dependency analysis
    dependencies: set[str] = field(default_factory=set)
    table_dependencies: set[str] = field(default_factory=set)
    column_dependencies: set[str] = field(default_factory=set)
    measure_dependencies: set[str] = field(default_factory=set)
    function_dependencies: set[str] = field(default_factory=set)

    # Additional metadata
    functions_used: set[str] = field(default_factory=set)
    warnings: list[str] = field(default_factory=list)
    parse_time_ms: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        """Convert parse result to dictionary."""
        return {
            "is_valid": self.is_valid,
            "ast": self.ast.to_dict() if self.ast else None,
            "tokens": [token.to_dict() for token in self.tokens],
            "errors": self.errors,
            "dependencies": list(self.dependencies),
            "table_dependencies": list(self.table_dependencies),
            "column_dependencies": list(self.column_dependencies),
            "measure_dependencies": list(self.measure_dependencies),
            "function_dependencies": list(self.function_dependencies),
            "functions_used": list(self.functions_used),
            "warnings": self.warnings,
            "parse_time_ms": self.parse_time_ms,
        }


class BaseDaxParser(ABC):
    """Abstract base class for DAX parsers."""

    @abstractmethod
    def parse_expression(self, dax_expression: str) -> DaxParseResult:
        """
        Parse DAX expression into AST and extract dependencies.

        Args:
            dax_expression: DAX expression string

        Returns:
            DaxParseResult with parsing results
        """
        pass

    @abstractmethod
    def extract_dependencies(self, dax_expression: str) -> set[str]:
        """
        Extract dependencies from DAX expression without full parsing.

        Args:
            dax_expression: DAX expression string

        Returns:
            Set of dependency identifiers
        """
        pass

    @abstractmethod
    def validate_syntax(self, dax_expression: str) -> tuple[bool, list[str]]:
        """
        Validate DAX syntax without full parsing.

        Args:
            dax_expression: DAX expression string

        Returns:
            Tuple of (is_valid, error_messages)
        """
        pass

    @abstractmethod
    def tokenize(self, dax_expression: str) -> list[DaxToken]:
        """
        Tokenize DAX expression without full parsing.

        Args:
            dax_expression: DAX expression string

        Returns:
            List of tokens
        """
        pass


class TabularEditorDaxParser(BaseDaxParser):
    """
    DAX parser using Tabular Editor 3's Dax.Tokenizer.dll.
    
    Uses pure tokenization to extract dependencies and build a lightweight AST.
    This avoids the complexity of loading the full Dax.Analyzer.dll which has 
    many dependencies.
    """

    # Mapping based on reverse engineering of Dax.Tokenizer.dll
    TOKEN_MAP = {
        1: DaxTokenType.UNKNOWN,        # COMMENT_DASH (treated as unknown/skip)
        2: DaxTokenType.UNKNOWN,        # COMMENT_BLOCK
        7: DaxTokenType.KEYWORD,        # MEASURE
        15: DaxTokenType.KEYWORD,       # EVALUATE
        20: DaxTokenType.KEYWORD,       # RETURN
        21: DaxTokenType.KEYWORD,       # VAR
        22: DaxTokenType.KEYWORD,       # NOT
        23: DaxTokenType.KEYWORD,       # IN
        104: DaxTokenType.NUMBER,       # INTEGER
        105: DaxTokenType.NUMBER,       # DECIMAL
        107: DaxTokenType.TABLE_NAME,   # QUOTED_TABLE 'Sales'
        108: DaxTokenType.COLUMN_NAME,  # BRACKETED_COLUMN [Amount]
        109: DaxTokenType.IDENTIFIER,   # IDENTIFIER / FUNCTION (Sales, SUM)
        110: DaxTokenType.STRING,       # STRING_LITERAL (inferred)
        111: DaxTokenType.BRACKET_OPEN, # {
        112: DaxTokenType.BRACKET_CLOSE,# }
        113: DaxTokenType.PAREN_OPEN,   # (
        114: DaxTokenType.PAREN_CLOSE,  # )
        115: DaxTokenType.COMMA,        # ,
        117: DaxTokenType.OPERATOR,     # +
        118: DaxTokenType.OPERATOR,     # -
        119: DaxTokenType.OPERATOR,     # *
        120: DaxTokenType.OPERATOR,     # /
        121: DaxTokenType.OPERATOR,     # ^
        122: DaxTokenType.OPERATOR,     # &
        124: DaxTokenType.OPERATOR,     # =
        125: DaxTokenType.OPERATOR,     # <
        126: DaxTokenType.OPERATOR,     # >
        127: DaxTokenType.OPERATOR,     # &&
        128: DaxTokenType.OPERATOR,     # ||
        129: DaxTokenType.OPERATOR,     # <>
        130: DaxTokenType.OPERATOR,     # <=
        131: DaxTokenType.OPERATOR,     # >=
        133: DaxTokenType.PERIOD,       # .
        137: DaxTokenType.BRACKET_OPEN, # [
        138: DaxTokenType.BRACKET_CLOSE,# ]
        139: DaxTokenType.UNKNOWN,      # SEMICOLON
    }

    def __init__(self, dll_path: str | None = None):
        """
        Initialize Tabular Editor parser.

        Args:
            dll_path: Path to Tabular Editor 3 directory containing DLLs
        """
        self._initialized: bool = False
        # Use provided path or default to known TE3 location
        self._dll_path: str = dll_path or r"E:\TabularEditor.3.25.1.x64.Net8"
        self._tokenizer_type: Any = None

    def _initialize(self) -> bool:
        """Initialize .NET dependencies and tokenizer."""
        # Check environment variable first for override
        import os
        from pathlib import Path
        
        # Determine strict path
        te3_path_str = os.environ.get("TE3_PATH", self._dll_path)
        te3_dir = Path(te3_path_str)

        if not te3_dir.exists():
            return False

        if self._initialized:
            return True

        try:
            import clr
            import sys

            # Ensure TE3 dir is in sys.path for dependency resolution
            if str(te3_dir) not in sys.path:
                sys.path.append(str(te3_dir))

            # Load critical DLLs
            dlls_to_load = [
                "Dax.Tokenizer.dll",
                "Dax.Metadata.dll"
            ]

            for dll in dlls_to_load:
                dll_path = te3_dir / dll
                if dll_path.exists():
                    try:
                        clr.AddReference(str(dll_path))
                    except Exception:
                        pass # Might already be loaded

            # Import Tokenizer
            from Dax.Tokenizer import DaxTokenizer
            self._tokenizer_type = DaxTokenizer
            self._initialized = True
            return True

        except Exception as e:
            self._initialized = False
            return False

    def parse_expression(self, dax_expression: str) -> DaxParseResult:
        """Parse using Tabular Editor tokenizer."""
        result = DaxParseResult()

        if not self._initialize():
            result.errors.append("Failed to initialize Tabular Editor parser")
            result.is_valid = False
            return result

        try:
            # Tokenize
            raw_tokens = self._tokenizer_type.Tokenize(dax_expression)
            
            # Convert to our token format
            python_tokens = []
            
            for t in raw_tokens:
                # Map integer type to Enum
                token_type = self.TOKEN_MAP.get(t.Type, DaxTokenType.UNKNOWN)
                text = t.Text
                
                # Check properties via reflection if needed
                start = getattr(t, "StartIndex", 0)
                length = getattr(t, "Length", len(text))
                
                dt = DaxToken(
                    type=token_type,
                    value=text,
                    position=start,
                    length=length
                )
                python_tokens.append(dt)

            result.tokens = python_tokens
            result.is_valid = True
            
            # Extraction of dependencies from tokens
            self._extract_deps_from_tokens(python_tokens, result)
            
            # Build specific AST (lightweight)
            root = DaxAstNode(node_type="root", value="root")
            result.ast = root
            
            return result

        except Exception as e:
            result.errors.append(f"Tabular Editor parse error: {str(e)}")
            result.is_valid = False

        return result

    def _extract_deps_from_tokens(self, tokens: list[DaxToken], result: DaxParseResult) -> None:
        """
        Heuristic extraction of dependencies from token stream.
        """
        for i, token in enumerate(tokens):
            
            # FUNCTION detection (heuristic: Identifier followed by PAREN_OPEN is likely a function)
            if token.type == DaxTokenType.IDENTIFIER:
                 next_token = tokens[i+1] if i < len(tokens)-1 else None
                 if next_token and next_token.type == DaxTokenType.PAREN_OPEN:
                      result.functions_used.add(token.value.upper())
                      token.type = DaxTokenType.FUNCTION
            
            # MEASURE/COLUMN detection
            if token.type == DaxTokenType.COLUMN_NAME: # Generic bracketed [Name]
                # Check previous token
                prev_token = tokens[i-1] if i > 0 else None
                
                is_qualified_column = False
                if prev_token and (prev_token.type == DaxTokenType.TABLE_NAME or prev_token.type == DaxTokenType.IDENTIFIER):
                     # Likely 'Table'[Column] pattern
                     table_name = prev_token.value.strip("'")
                     col_name = token.value.strip("[]")
                     full_ref = f"{table_name}[{col_name}]"
                     
                     result.dependencies.add(full_ref)
                     result.column_dependencies.add(full_ref)
                     result.table_dependencies.add(table_name)
                     is_qualified_column = True
                
                if not is_qualified_column:
                    # Could be [Measure] or [LocalColumn]
                    ref = token.value.strip("[]")
                    result.dependencies.add(ref) 
                    result.measure_dependencies.add(ref)

            # TABLE detection
            if token.type == DaxTokenType.TABLE_NAME:
                # 'Table'
                table_name = token.value.strip("'")
                result.table_dependencies.add(table_name)
                result.dependencies.add(table_name)

    def extract_dependencies(self, dax_expression: str) -> set[str]:
        """Extract dependencies using Lexical analysis."""
        result = self.parse_expression(dax_expression)
        return result.dependencies

    def validate_syntax(self, dax_expression: str) -> tuple[bool, list[str]]:
        """
        Validate syntax using Tokenizer.
        """
        if not self._initialize():
             return False, ["Parser not initialized"]
             
        try:
            tokens = self.tokenize(dax_expression)
            errors = []
            
            # Check basic balance
            balance_map = {
                DaxTokenType.PAREN_OPEN: 1, DaxTokenType.PAREN_CLOSE: -1,
                DaxTokenType.BRACKET_OPEN: 1, DaxTokenType.BRACKET_CLOSE: -1,
                DaxTokenType.BRACKET_OPEN: 1, DaxTokenType.BRACKET_CLOSE: -1 
            }
            
            paren_count = 0
            
            for t in tokens:
                if t.type in [DaxTokenType.PAREN_OPEN, DaxTokenType.PAREN_CLOSE]:
                    paren_count += balance_map.get(t.type, 0)
                    if paren_count < 0:
                        errors.append("Unexpected closing parenthesis")
            
            if paren_count != 0:
                errors.append("Unbalanced parentheses")
                
            return len(errors) == 0, errors
            
        except Exception as e:
            return False, [str(e)]

    def tokenize(self, dax_expression: str) -> list[DaxToken]:
        """Tokenize using Tabular Editor tokenizer."""
        result = self.parse_expression(dax_expression)
        return result.tokens


class DaxParserService:
    """
    Main DAX parser service using Tabular Editor 3 .NET DLLs.

    This service provides a unified interface for DAX parsing
    using the Tabular Editor 3 library.
    """

    def __init__(self, preferred_parser: str = "tabular_editor"):
        """
        Initialize DAX parser service.

        Args:
            preferred_parser: Must be "tabular_editor" (only parser available)
        """
        self.preferred_parser: str = preferred_parser
        self._parsers: dict[str, TabularEditorDaxParser] = {}
        self._active_parser: TabularEditorDaxParser | None = None

        # Initialize available parsers
        self._init_parsers()

    def _init_parsers(self) -> None:
        """Initialize Tabular Editor parser implementation."""
        # Only try to initialize Tabular Editor parser
        try:
            te_parser = TabularEditorDaxParser()
            if te_parser._initialize():  # Try initialization
                self._parsers["tabular_editor"] = te_parser
                self._active_parser = te_parser
        except Exception:
            # If Tabular Editor fails, no parser will be available
            self._active_parser = None

    def get_available_parsers(self) -> list[str]:
        """Get list of available parser implementations."""
        return list(self._parsers.keys())

    def set_active_parser(self, parser_name: str) -> bool:
        """
        Set active parser implementation.
        """
        if parser_name in self._parsers:
            self._active_parser = self._parsers[parser_name]
            self.preferred_parser = parser_name
            return True
        return False

    def parse_expression(self, dax_expression: str) -> DaxParseResult:
        """
        Parse DAX expression using active parser.
        """
        if not self._active_parser:
            result = DaxParseResult()
            result.errors.append("No parser available")
            result.is_valid = False
            return result

        return self._active_parser.parse_expression(dax_expression)

    def extract_dependencies(self, dax_expression: str) -> set[str]:
        """
        Extract dependencies using active parser.
        """
        if not self._active_parser:
            return set()

        return self._active_parser.extract_dependencies(dax_expression)

    def validate_syntax(self, dax_expression: str) -> tuple[bool, list[str]]:
        """
        Validate DAX syntax using active parser.
        """
        if not self._active_parser:
            return False, ["No parser available"]

        return self._active_parser.validate_syntax(dax_expression)

    def tokenize(self, dax_expression: str) -> list[DaxToken]:
        """
        Tokenize DAX expression using active parser.
        """
        if not self._active_parser:
            return []

        return self._active_parser.tokenize(dax_expression)

    def get_parser_info(self) -> dict[str, Any]:
        """Get information about the current parser."""
        if not self._active_parser:
            return {
                "active_parser": None,
                "available_parsers": self.get_available_parsers(),
            }

        parser_type = type(self._active_parser).__name__
        return {
            "active_parser": parser_type,
            "preferred_parser": self.preferred_parser,
            "available_parsers": self.get_available_parsers(),
        }


# Factory function for easy access
_dax_parser_service_instance = None


def get_dax_parser_service(preferred_parser: str = "auto") -> DaxParserService:
    """
    Get singleton instance of DaxParserService.
    """
    global _dax_parser_service_instance

    if _dax_parser_service_instance is None:
        _dax_parser_service_instance = DaxParserService(preferred_parser)
    elif preferred_parser != "auto":
        _dax_parser_service_instance.set_active_parser(preferred_parser)

    return _dax_parser_service_instance
