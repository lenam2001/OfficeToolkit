# src/ontology/schema/__init__.py
"""
Tabular Schema Module for Unified Ontology

Provides core data structures for representing Tabular models in a platform-agnostic way.
Includes node definitions, graph structures, and factory functions for creating
Tabular objects from Power BI and Excel Power Pivot metadata.
"""

from .tabular_graph import TabularGraph
from .tabular_node import (
    TabularNode,
    TabularObjectType,
    TabularPlatform,
    create_column_node,
    create_measure_node,
    create_relationship_node,
    create_table_node,
)

__all__ = [
    # Main classes
    "TabularNode",
    "TabularGraph",
    # Enums
    "TabularObjectType",
    "TabularPlatform",
    # Factory functions
    "create_table_node",
    "create_measure_node",
    "create_column_node",
    "create_relationship_node",
]

__version__ = "0.1.0"
__author__ = "MsOffice Toolkit Team"


def create_standard_node_id(
    platform: TabularPlatform, object_type: TabularObjectType, name: str
) -> str:
    """
    Create a standard node ID in the format: platform:type:name

    Args:
        platform: Platform enum value
        object_type: Object type enum value
        name: Object name

    Returns:
        Standardized node ID string
    """
    return f"{platform.value}:{object_type.value}:{name}"


def parse_node_id(node_id: str) -> tuple[str, str, str]:
    """
    Parse a standard node ID into its components.

    Args:
        node_id: Node ID in format platform:type:name

    Returns:
        Tuple of (platform, type, name)

    Raises:
        ValueError: If node_id doesn't match expected format
    """
    if not node_id or node_id.count(":") != 2:
        raise ValueError(
            f"Invalid node_id format: {node_id}. Expected format: platform:type:name"
        )

    platform_str, type_str, name = node_id.split(":", 2)
    return platform_str, type_str, name


def get_node_type_description(node_type: TabularObjectType) -> str:
    """
    Get human-readable description for a node type.

    Args:
        node_type: TabularObjectType enum value

    Returns:
        Description string
    """
    descriptions = {
        TabularObjectType.TABLE: "Table",
        TabularObjectType.COLUMN: "Column",
        TabularObjectType.MEASURE: "Measure",
        TabularObjectType.RELATIONSHIP: "Relationship",
        TabularObjectType.HIERARCHY: "Hierarchy",
        TabularObjectType.PERSPECTIVE: "Perspective",
        TabularObjectType.CULTURE: "Culture",
        TabularObjectType.KPI: "KPI",
        TabularObjectType.CALCULATED_COLUMN: "Calculated Column",
        TabularObjectType.CALCULATED_TABLE: "Calculated Table",
    }
    return descriptions.get(node_type, str(node_type.value).replace("_", " ").title())
