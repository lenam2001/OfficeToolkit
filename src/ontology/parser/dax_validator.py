# src/ontology/parser/dax_validator.py
"""
DAX Validator for Unified Ontology

Provides comprehensive validation of DAX expressions including:
1. Syntax validation
2. Semantic validation (dependencies, circular references)
3. Best practice checking
4. Performance analysis
5. Integration with ontology graph
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple, Union

from .dax_parser_service import (
    DaxParseResult,
    DaxParserService,
    DaxToken,
    DaxTokenType,
    get_dax_parser_service,
)


class ValidationSeverity(str, Enum):
    """Severity levels for validation issues."""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"
    SUGGESTION = "suggestion"


class ValidationCategory(str, Enum):
    """Categories of validation issues."""

    SYNTAX = "syntax"
    SEMANTIC = "semantic"
    PERFORMANCE = "performance"
    BEST_PRACTICE = "best_practice"
    SECURITY = "security"
    MAINTAINABILITY = "maintainability"


@dataclass
class ValidationIssue:
    """A validation issue found in a DAX expression."""

    severity: ValidationSeverity
    category: ValidationCategory
    message: str
    code: str
    line: Optional[int] = None
    column: Optional[int] = None
    length: Optional[int] = None
    suggestion: Optional[str] = None
    context: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "severity": self.severity.value,
            "category": self.category.value,
            "message": self.message,
            "code": self.code,
            "line": self.line,
            "column": self.column,
            "length": self.length,
            "suggestion": self.suggestion,
            "context": self.context,
            "metadata": self.metadata,
        }


@dataclass
class ValidationResult:
    """Result of DAX validation."""

    is_valid: bool
    issues: List[ValidationIssue] = field(default_factory=list)
    parse_result: Optional[DaxParseResult] = None
    stats: Dict[str, Any] = field(default_factory=dict)

    def add_issue(
        self,
        severity: ValidationSeverity,
        category: ValidationCategory,
        message: str,
        code: str,
        **kwargs,
    ) -> None:
        """Add a validation issue."""
        issue = ValidationIssue(
            severity=severity,
            category=category,
            message=message,
            code=code,
            **kwargs,
        )
        self.issues.append(issue)

        # Update validity based on error severity
        if severity == ValidationSeverity.ERROR:
            self.is_valid = False

    def get_issues_by_severity(
        self, severity: ValidationSeverity
    ) -> List[ValidationIssue]:
        """Get issues filtered by severity."""
        return [issue for issue in self.issues if issue.severity == severity]

    def get_issues_by_category(
        self, category: ValidationCategory
    ) -> List[ValidationIssue]:
        """Get issues filtered by category."""
        return [issue for issue in self.issues if issue.category == category]

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "is_valid": self.is_valid,
            "issues": [issue.to_dict() for issue in self.issues],
            "parse_result": self.parse_result.to_dict() if self.parse_result else None,
            "stats": self.stats,
        }

    @property
    def has_errors(self) -> bool:
        """Check if there are any errors."""
        return any(issue.severity == ValidationSeverity.ERROR for issue in self.issues)

    @property
    def has_warnings(self) -> bool:
        """Check if there are any warnings."""
        return any(
            issue.severity == ValidationSeverity.WARNING for issue in self.issues
        )


class DaxValidator:
    """
    Comprehensive DAX expression validator.

    Provides syntax, semantic, and best practice validation for DAX expressions.
    """

    # Common DAX anti-patterns and best practices
    BEST_PRACTICE_RULES = {
        # Performance rules
        "DAX001": {
            "severity": ValidationSeverity.WARNING,
            "category": ValidationCategory.PERFORMANCE,
            "message": "Avoid using FILTER inside CALCULATE when possible",
            "pattern": r"CALCULATE\s*\([^)]*\bFILTER\s*\(",
            "suggestion": "Consider moving FILTER to the filter arguments of CALCULATE",
        },
        "DAX002": {
            "severity": ValidationSeverity.WARNING,
            "category": ValidationCategory.PERFORMANCE,
            "message": "Using VALUES with a column that has many unique values can be slow",
            "pattern": r"\bVALUES\s*\(\s*\[[^\]]+\]\s*\)",
            "suggestion": "Consider using DISTINCT or evaluate if VALUES is necessary",
        },
        "DAX003": {
            "severity": ValidationSeverity.WARNING,
            "category": ValidationCategory.PERFORMANCE,
            "message": "Avoid nested iterators (X functions) when possible",
            "pattern": r"\b(SUMX|AVERAGEX|COUNTX|MAXX|MINX)\s*\([^)]*\b(SUMX|AVERAGEX|COUNTX|MAXX|MINX)\s*\(",
            "suggestion": "Consider restructuring to reduce iterator nesting",
        },
        # Best practice rules
        "DAX101": {
            "severity": ValidationSeverity.INFO,
            "category": ValidationCategory.BEST_PRACTICE,
            "message": "Consider adding a measure description",
            "condition": lambda expr, ctx: ctx.get("is_measure", False),
            "suggestion": "Add a description to the measure for better documentation",
        },
        "DAX102": {
            "severity": ValidationSeverity.WARNING,
            "category": ValidationCategory.BEST_PRACTICE,
            "message": "Avoid hardcoded values in calculations",
            "pattern": r"\b\d+(?:\.\d+)?\b",
            "suggestion": "Consider creating a parameter table for configurable values",
        },
        "DAX103": {
            "severity": ValidationSeverity.INFO,
            "category": ValidationCategory.BEST_PRACTICE,
            "message": "Consider using time intelligence functions for date calculations",
            "pattern": r"DATEADD|DATESYTD|DATESQTD|DATESMTD|SAMEPERIODLASTYEAR",
            "condition": lambda expr, ctx: "date" in expr.lower(),
            "suggestion": "Use built-in time intelligence functions for better performance",
        },
        # Syntax patterns
        "DAX201": {
            "severity": ValidationSeverity.ERROR,
            "category": ValidationCategory.SYNTAX,
            "message": "Unbalanced parentheses",
            "condition": lambda expr, ctx: expr.count("(") != expr.count(")"),
        },
        "DAX202": {
            "severity": ValidationSeverity.ERROR,
            "category": ValidationCategory.SYNTAX,
            "message": "Unbalanced brackets",
            "condition": lambda expr, ctx: expr.count("[") != expr.count("]"),
        },
        # Semantic patterns
        "DAX301": {
            "severity": ValidationSeverity.WARNING,
            "category": ValidationCategory.SEMANTIC,
            "message": "Potential circular dependency detected",
            "condition": lambda expr, ctx: ctx.get("has_circular_dependency", False),
            "suggestion": "Review dependencies to avoid circular references",
        },
        "DAX302": {
            "severity": ValidationSeverity.WARNING,
            "category": ValidationCategory.SEMANTIC,
            "message": "Missing table reference in column name",
            "pattern": r"\b\[[^\]]+\]\b(?!\.)",
            "condition": lambda expr, ctx: not ctx.get("is_in_table_context", False),
            "suggestion": "Consider using fully qualified column names: [Table].[Column]",
        },
    }

    def __init__(self, parser_service: Optional[DaxParserService] = None):
        """
        Initialize DAX validator.

        Args:
            parser_service: Optional DaxParserService instance (uses default if None)
        """
        self.parser_service = parser_service or get_dax_parser_service()
        self._compiled_patterns = {
            code: re.compile(rule["pattern"], re.IGNORECASE | re.DOTALL)
            for code, rule in self.BEST_PRACTICE_RULES.items()
            if "pattern" in rule
        }

    def validate(
        self,
        dax_expression: str,
        context: Optional[Dict[str, Any]] = None,
        validate_syntax: bool = True,
        validate_semantic: bool = True,
        validate_best_practice: bool = True,
    ) -> ValidationResult:
        """
        Validate a DAX expression.

        Args:
            dax_expression: DAX expression to validate
            context: Additional context for validation (e.g., table context, measure info)
            validate_syntax: Whether to validate syntax
            validate_semantic: Whether to validate semantic rules
            validate_best_practice: Whether to check best practices

        Returns:
            ValidationResult with all issues found
        """
        result = ValidationResult(is_valid=True)
        ctx = context or {}

        # Add expression to context
        ctx["expression"] = dax_expression
        ctx["expression_length"] = len(dax_expression)

        # Parse the expression first
        parse_result = self.parser_service.parse_expression(dax_expression)
        result.parse_result = parse_result

        # Add parse errors as validation issues
        for error in parse_result.errors:
            result.add_issue(
                severity=ValidationSeverity.ERROR,
                category=ValidationCategory.SYNTAX,
                message=error,
                code="PARSE_ERROR",
            )

        # Syntax validation
        if validate_syntax:
            self._validate_syntax(dax_expression, result, ctx)

        # Semantic validation
        if validate_semantic and parse_result.is_valid:
            self._validate_semantic(dax_expression, parse_result, result, ctx)

        # Best practice validation
        if validate_best_practice:
            self._validate_best_practices(dax_expression, result, ctx)

        # Collect statistics
        self._collect_statistics(dax_expression, parse_result, result, ctx)

        return result

    def _validate_syntax(
        self, expression: str, result: ValidationResult, context: Dict[str, Any]
    ) -> None:
        """Perform syntax validation."""
        # Check for common syntax issues using regex patterns
        for code, rule in self.BEST_PRACTICE_RULES.items():
            if rule["category"] == ValidationCategory.SYNTAX:
                condition = rule.get("condition")
                if condition and condition(expression, context):
                    result.add_issue(
                        severity=rule["severity"],
                        category=rule["category"],
                        message=rule["message"],
                        code=code,
                        suggestion=rule.get("suggestion"),
                    )

        # Additional syntax checks
        # Check for missing commas between function arguments
        # This is a simplified check - real parser would do better
        function_pattern = r"\b[A-Z][A-Z0-9_]*\s*\("
        functions = re.findall(function_pattern, expression, re.IGNORECASE)
        for func_match in functions:
            func_name = re.match(r"([A-Z][A-Z0-9_]*)", func_match, re.IGNORECASE)
            if func_name:
                func = func_name.group(1).upper()
                # Some functions should have specific patterns
                if func == "IF" and "IF(" in expression:
                    # Check for IF(condition, value_if_true, value_if_false) pattern
                    pass

    def _validate_semantic(
        self,
        expression: str,
        parse_result: DaxParseResult,
        result: ValidationResult,
        context: Dict[str, Any],
    ) -> None:
        """Perform semantic validation."""
        # Check for potential circular dependencies
        dependencies = parse_result.dependencies
        if dependencies:
            # Simple check: self-reference
            if context.get("measure_name") in dependencies:
                result.add_issue(
                    severity=ValidationSeverity.ERROR,
                    category=ValidationCategory.SEMANTIC,
                    message=f"Measure references itself: {context.get('measure_name')}",
                    code="SELF_REFERENCE",
                    suggestion="Remove self-reference to avoid circular dependency",
                )

        # Check for missing dependencies
        known_objects = context.get("known_objects", set())
        if known_objects:
            missing_deps = dependencies - known_objects
            if missing_deps:
                result.add_issue(
                    severity=ValidationSeverity.WARNING,
                    category=ValidationCategory.SEMANTIC,
                    message=f"Potential missing objects referenced: {', '.join(missing_deps)}",
                    code="MISSING_DEPENDENCY",
                    suggestion="Verify that all referenced objects exist in the model",
                )

        # Check for ambiguous column references
        column_deps = parse_result.column_dependencies
        for col_dep in column_deps:
            if "." not in col_dep and not context.get("is_in_table_context", False):
                result.add_issue(
                    severity=ValidationSeverity.WARNING,
                    category=ValidationCategory.SEMANTIC,
                    message=f"Column reference without table: [{col_dep}]",
                    code="AMBIGUOUS_COLUMN",
                    suggestion=f"Use fully qualified name: [Table].[{col_dep}]",
                )

        # Check for expensive functions in large contexts
        expensive_functions = {"VALUES", "DISTINCT", "FILTER", "ALL", "ALLEXCEPT"}
        used_expensive_funcs = parse_result.functions_used.intersection(
            expensive_functions
        )
        if used_expensive_funcs and context.get("is_large_table", False):
            result.add_issue(
                severity=ValidationSeverity.WARNING,
                category=ValidationCategory.PERFORMANCE,
                message=f"Expensive functions on large table: {', '.join(used_expensive_funcs)}",
                code="EXPENSIVE_FUNCTION",
                suggestion="Consider performance implications on large tables",
            )

    def _validate_best_practices(
        self, expression: str, result: ValidationResult, context: Dict[str, Any]
    ) -> None:
        """Check for best practice violations."""
        for code, rule in self.BEST_PRACTICE_RULES.items():
            # Skip if not a best practice or performance rule
            if rule["category"] not in [
                ValidationCategory.BEST_PRACTICE,
                ValidationCategory.PERFORMANCE,
            ]:
                continue

            # Check pattern-based rules
            if "pattern" in rule:
                pattern = self._compiled_patterns[code]
                if pattern.search(expression):
                    result.add_issue(
                        severity=rule["severity"],
                        category=rule["category"],
                        message=rule["message"],
                        code=code,
                        suggestion=rule.get("suggestion"),
                    )

            # Check condition-based rules
            elif "condition" in rule:
                condition = rule["condition"]
                if condition(expression, context):
                    result.add_issue(
                        severity=rule["severity"],
                        category=rule["category"],
                        message=rule["message"],
                        code=code,
                        suggestion=rule.get("suggestion"),
                    )

        # Additional best practice checks
        self._check_naming_conventions(expression, result, context)
        self._check_formatting(expression, result, context)
        self._check_complexity(expression, result, context)

    def _check_naming_conventions(
        self, expression: str, result: ValidationResult, context: Dict[str, Any]
    ) -> None:
        """Check naming conventions in DAX expressions."""
        # Look for measure names that don't follow conventions
        measure_name = context.get("measure_name", "")
        if measure_name:
            # Check for spaces in measure names
            if " " in measure_name:
                result.add_issue(
                    severity=ValidationSeverity.INFO,
                    category=ValidationCategory.BEST_PRACTICE,
                    message=f"Measure name contains spaces: '{measure_name}'",
                    code="NAMING_SPACES",
                    suggestion="Consider using CamelCase or underscores instead of spaces",
                )

            # Check for special characters
            if re.search(r"[^a-zA-Z0-9_\[\] ]", measure_name):
                result.add_issue(
                    severity=ValidationSeverity.WARNING,
                    category=ValidationCategory.BEST_PRACTICE,
                    message=f"Measure name contains special characters: '{measure_name}'",
                    code="NAMING_SPECIAL_CHARS",
                    suggestion="Avoid special characters in measure names",
                )

    def _check_formatting(
        self, expression: str, result: ValidationResult, context: Dict[str, Any]
    ) -> None:
        """Check DAX formatting issues."""
        # Check for inconsistent spacing
        if re.search(r"\)[a-zA-Z0-9_\]\)]", expression):
            result.add_issue(
                severity=ValidationSeverity.INFO,
                category=ValidationCategory.BEST_PRACTICE,
                message="Missing space after closing parenthesis",
                code="FORMATTING_SPACE",
                suggestion="Add a space after closing parentheses for better readability",
            )

        # Check for overly long lines
        lines = expression.split("\n")
        for i, line in enumerate(lines):
            if len(line) > 100:  # Arbitrary limit
                result.add_issue(
                    severity=ValidationSeverity.INFO,
                    category=ValidationCategory.MAINTAINABILITY,
                    message=f"Line {i + 1} is too long ({len(line)} characters)",
                    code="FORMATTING_LINE_LENGTH",
                    suggestion="Break long lines for better readability",
                    line=i + 1,
                )

    def _check_complexity(
        self, expression: str, result: ValidationResult, context: Dict[str, Any]
    ) -> None:
        """Check expression complexity."""
        # Count nested parentheses depth
        max_depth = 0
        current_depth = 0

        for char in expression:
            if char == "(":
                current_depth += 1
                max_depth = max(max_depth, current_depth)
            elif char == ")":
                current_depth -= 1

        if max_depth > 5:
            result.add_issue(
                severity=ValidationSeverity.WARNING,
                category=ValidationCategory.MAINTAINABILITY,
                message=f"High nesting depth ({max_depth} levels)",
                code="COMPLEXITY_NESTING",
                suggestion="Consider breaking complex expressions into smaller measures",
            )

        # Count number of function calls
        function_count = len(re.findall(r"\b[A-Z][A-Z0-9_]*\s*\(", expression))
        if function_count > 10:
            result.add_issue(
                severity=ValidationSeverity.INFO,
                category=ValidationCategory.MAINTAINABILITY,
                message=f"Many function calls ({function_count})",
                code="COMPLEXITY_FUNCTIONS",
                suggestion="Consider if expression can be simplified",
            )

    def _collect_statistics(
        self,
        expression: str,
        parse_result: DaxParseResult,
        result: ValidationResult,
        context: Dict[str, Any],
    ) -> None:
        """Collect statistics about the DAX expression."""
        stats = {
            "length": len(expression),
            "line_count": expression.count("\n") + 1,
            "function_count": len(parse_result.functions_used),
            "dependency_count": len(parse_result.dependencies),
            "table_dependency_count": len(parse_result.table_dependencies),
            "column_dependency_count": len(parse_result.column_dependencies),
            "measure_dependency_count": len(parse_result.measure_dependencies),
            "token_count": len(parse_result.tokens) if parse_result.tokens else 0,
        }

        # Calculate complexity metrics
        # 1. Nesting depth
        max_depth = 0
        current_depth = 0
        for char in expression:
            if char == "(":
                current_depth += 1
                max_depth = max(max_depth, current_depth)
            elif char == ")":
                current_depth -= 1
        stats["max_nesting_depth"] = max_depth

        # 2. Operator count
        operators = ["+", "-", "*", "/", "=", "<", ">", "<=", ">=", "<>"]
        op_count = sum(expression.count(op) for op in operators)
        stats["operator_count"] = op_count

        # 3. Comment detection (simplified)
        stats["has_comments"] = "//" in expression or "/*" in expression

        result.stats = stats

    def validate_measure(
        self,
        measure_name: str,
        dax_expression: str,
        table_name: Optional[str] = None,
        **kwargs,
    ) -> ValidationResult:
        """
        Validate a DAX measure with additional context.

        Args:
            measure_name: Name of the measure
            dax_expression: DAX expression
            table_name: Optional table name for context
            **kwargs: Additional validation options

        Returns:
            ValidationResult
        """
        context = {
            "is_measure": True,
            "measure_name": measure_name,
            "table_name": table_name,
            "is_in_table_context": table_name is not None,
        }
        return self.validate(dax_expression, context=context, **kwargs)

    def validate_calculated_column(
        self,
        column_name: str,
        dax_expression: str,
        table_name: str,
        **kwargs,
    ) -> ValidationResult:
        """
        Validate a DAX calculated column with table context.

        Args:
            column_name: Name of the calculated column
            dax_expression: DAX expression
            table_name: Table name (required for calculated columns)
            **kwargs: Additional validation options

        Returns:
            ValidationResult
        """
        context = {
            "is_calculated_column": True,
            "column_name": column_name,
            "table_name": table_name,
            "is_in_table_context": True,
        }
        return self.validate(dax_expression, context=context, **kwargs)

    def get_validation_rules(self) -> Dict[str, Dict[str, Any]]:
        """Get all validation rules."""
        return self.BEST_PRACTICE_RULES.copy()

    def add_custom_rule(
        self,
        code: str,
        severity: ValidationSeverity,
        category: ValidationCategory,
        message: str,
        pattern: Optional[str] = None,
        condition: Optional[callable] = None,
        suggestion: Optional[str] = None,
    ) -> None:
        """
        Add a custom validation rule.

        Args:
            code: Unique rule code
            severity: Rule severity
            category: Rule category
            message: Rule message
            pattern: Optional regex pattern for pattern-based rules
            condition: Optional callable for condition-based rules
            suggestion: Optional suggestion for fixing the issue

        Raises:
            ValueError: If code already exists or neither pattern nor condition provided
        """
        if code in self.BEST_PRACTICE_RULES:
            raise ValueError(f"Rule code {code} already exists")

        if not pattern and not condition:
            raise ValueError("Either pattern or condition must be provided")

        rule = {
            "severity": severity,
            "category": category,
            "message": message,
            "suggestion": suggestion,
        }

        if pattern:
            rule["pattern"] = pattern
            self._compiled_patterns[code] = re.compile(
                pattern, re.IGNORECASE | re.DOTALL
            )

        if condition:
            rule["condition"] = condition

        self.BEST_PRACTICE_RULES[code] = rule


# Factory function for easy access
_dax_validator_instance = None


def get_dax_validator(
    parser_service: Optional[DaxParserService] = None,
) -> DaxValidator:
    """
    Get singleton instance of DaxValidator.

    Args:
        parser_service: Optional DaxParserService instance

    Returns:
        DaxValidator instance
    """
    global _dax_validator_instance

    if _dax_validator_instance is None:
        _dax_validator_instance = DaxValidator(parser_service)

    return _dax_validator_instance


# Convenience functions
def validate_dax_expression(
    expression: str,
    context: Optional[Dict[str, Any]] = None,
    **kwargs,
) -> ValidationResult:
    """
    Convenience function for validating DAX expressions.

    Args:
        expression: DAX expression to validate
        context: Optional validation context
        **kwargs: Additional validation options

    Returns:
        ValidationResult
    """
    validator = get_dax_validator()
    return validator.validate(expression, context=context, **kwargs)
