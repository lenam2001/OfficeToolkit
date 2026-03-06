# src/ontology/adapters/__init__.py
"""
Tabular Model Adapters Module for Unified Ontology

Provides platform-specific adapters for connecting to and interacting with
Tabular models (Power BI, Excel Power Pivot, SSAS, Azure AS).
"""

# Re-export TabularPlatform from schema module for convenience
from ..schema.tabular_node import TabularPlatform
from .excel_powerpivot_adapter import ExcelPowerPivotAdapter
from .tabular_adapter import (
    AdapterError,
    ConnectionError,
    ConnectionState,
    MetadataError,
    PowerBIAdapter,
    QueryError,
    TabularAdapter,
    create_adapter,
)

__all__ = [
    # Abstract base class
    "TabularAdapter",
    # Concrete implementations
    "PowerBIAdapter",
    "ExcelPowerPivotAdapter",
    # Factory function
    "create_adapter",
    # Exceptions
    "AdapterError",
    "ConnectionError",
    "MetadataError",
    "QueryError",
    # Enums
    "ConnectionState",
    "TabularPlatform",
]

__version__ = "0.1.0"
__author__ = "MsOffice Toolkit Team"


def get_available_adapters() -> list[str]:
    """
    Get list of available adapter types.

    Returns:
        List of adapter type names
    """
    return ["powerbi", "excel_powerpivot"]


def create_adapter_by_platform(
    platform: str,
    connection_info: dict,
    **kwargs,
) -> TabularAdapter:
    """
    Create adapter by platform name with dictionary configuration.

    Args:
        platform: Platform name ("powerbi", "excel_powerpivot")
        connection_info: Dictionary with connection details
        **kwargs: Additional adapter-specific arguments

    Returns:
        TabularAdapter instance

    Raises:
        ValueError: If platform is not supported
    """
    # Convert string platform to enum if needed
    from ..schema.tabular_node import TabularPlatform

    try:
        platform_enum = TabularPlatform(platform)
    except ValueError:
        raise ValueError(
            f"Unsupported platform: {platform}. "
            f"Supported platforms: {[p.value for p in TabularPlatform]}"
        )

    return create_adapter(platform_enum, connection_info, **kwargs)


# Convenience function for quick testing
def test_adapter_connection(
    platform: str,
    connection_info: dict,
    **kwargs,
) -> tuple[bool, str, dict]:
    """
    Test adapter connection with detailed results.

    Args:
        platform: Platform name
        connection_info: Connection details
        **kwargs: Additional adapter arguments

    Returns:
        Tuple of (success, message, details)
    """
    try:
        adapter = create_adapter_by_platform(platform, connection_info, **kwargs)
        success, error_message = adapter.test_connection()

        if success:
            # Get model info if connection successful
            model_info = adapter.get_model_info()
            return True, "Connection successful", model_info
        else:
            return False, f"Connection failed: {error_message}", {}

    except Exception as e:
        return False, f"Adapter creation failed: {str(e)}", {}
