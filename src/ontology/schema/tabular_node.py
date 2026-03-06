# src/ontology/schema/tabular_node.py
"""
Tabular Node Schema for Unified Ontology

Defines the core data structure for representing objects in Power BI and Excel Power Pivot models.
"""

from __future__ import annotations

import json
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Literal, Optional, Union
from uuid import uuid4


class TabularObjectType(str, Enum):
    """Types of objects in Tabular models."""

    TABLE = "table"
    COLUMN = "column"
    MEASURE = "measure"
    RELATIONSHIP = "relationship"
    HIERARCHY = "hierarchy"
    PERSPECTIVE = "perspective"
    CULTURE = "culture"
    KPI = "kpi"
    CALCULATED_COLUMN = "calculated_column"
    CALCULATED_TABLE = "calculated_table"


class TabularPlatform(str, Enum):
    """Supported Tabular platforms."""

    POWERBI = "powerbi"
    EXCEL_POWERPIVOT = "excel_powerpivot"
    SSAS = "ssas"
    AZURE_AS = "azure_as"


class TabularNode:
    """
    Unified representation of any object in a Tabular model.

    This class provides a platform-agnostic schema for semantic understanding
    of Power BI and Excel Power Pivot models.
    """

    def __init__(
        self,
        id: str,
        type: Union[str, TabularObjectType],
        name: str,
        platform: Union[str, TabularPlatform],
        location: str,
        metadata: Optional[Dict[str, Any]] = None,
        dax_expression: Optional[str] = None,
        dependencies: Optional[List[str]] = None,
        description: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
        **extra_fields: Any,
    ) -> None:
        """
        Initialize a TabularNode.

        Args:
            id: Unique identifier (platform:type:name or custom)
            type: Object type (table, column, measure, etc.)
            name: Object name
            platform: Platform (powerbi, excel_powerpivot)
            location: File/workspace path or connection string
            metadata: Platform-specific metadata
            dax_expression: DAX expression for measures/calculated columns
            dependencies: References to other node IDs
            description: Natural language description
            created_at: Creation timestamp
            updated_at: Last update timestamp
            **extra_fields: Additional fields for extensibility
        """
        self.id = id
        self.type = TabularObjectType(type) if isinstance(type, str) else type
        self.name = name
        self.platform = (
            TabularPlatform(platform) if isinstance(platform, str) else platform
        )
        self.location = location
        self.metadata = metadata or {}
        self.dax_expression = dax_expression
        self.dependencies = dependencies or []
        self.description = description
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()
        self.extra_fields = extra_fields

        # Validate required fields
        if not self.id:
            raise ValueError("id is required")
        if not self.name:
            raise ValueError("name is required")
        if not self.location:
            raise ValueError("location is required")

    @classmethod
    def create(
        cls,
        type: Union[str, TabularObjectType],
        name: str,
        platform: Union[str, TabularPlatform],
        location: str,
        **kwargs,
    ) -> TabularNode:
        """
        Create a TabularNode with auto-generated ID.

        Args:
            type: Object type
            name: Object name
            platform: Platform
            location: Location
            **kwargs: Additional fields

        Returns:
            TabularNode instance
        """
        # Generate standard ID format: platform:type:name
        type_str = type.value if isinstance(type, TabularObjectType) else type
        platform_str = (
            platform.value if isinstance(platform, TabularPlatform) else platform
        )
        id = f"{platform_str}:{type_str}:{name}"

        return cls(
            id=id, type=type, name=name, platform=platform, location=location, **kwargs
        )

    @property
    def is_calculation(self) -> bool:
        """Check if node represents a calculation (measure or calculated column)."""
        return self.type in [
            TabularObjectType.MEASURE,
            TabularObjectType.CALCULATED_COLUMN,
            TabularObjectType.CALCULATED_TABLE,
        ]

    @property
    def has_dax(self) -> bool:
        """Check if node has a DAX expression."""
        return bool(self.dax_expression)

    def add_dependency(self, node_id: str) -> None:
        """Add a dependency to another node."""
        if node_id not in self.dependencies:
            self.dependencies.append(node_id)
            self.updated_at = datetime.now()

    def remove_dependency(self, node_id: str) -> bool:
        """Remove a dependency if it exists."""
        if node_id in self.dependencies:
            self.dependencies.remove(node_id)
            self.updated_at = datetime.now()
            return True
        return False

    def update_metadata(self, key: str, value: Any) -> None:
        """Update metadata field."""
        self.metadata[key] = value
        self.updated_at = datetime.now()

    def to_dict(self) -> Dict[str, Any]:
        """Convert node to dictionary for serialization."""
        return {
            "id": self.id,
            "type": self.type.value
            if isinstance(self.type, TabularObjectType)
            else self.type,
            "name": self.name,
            "platform": self.platform.value
            if isinstance(self.platform, TabularPlatform)
            else self.platform,
            "location": self.location,
            "metadata": self.metadata,
            "dax_expression": self.dax_expression,
            "dependencies": self.dependencies,
            "description": self.description,
            "created_at": self.created_at.isoformat()
            if isinstance(self.created_at, datetime)
            else self.created_at,
            "updated_at": self.updated_at.isoformat()
            if isinstance(self.updated_at, datetime)
            else self.updated_at,
            **self.extra_fields,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> TabularNode:
        """Create node from dictionary."""
        # Extract known fields
        known_fields = [
            "id",
            "type",
            "name",
            "platform",
            "location",
            "metadata",
            "dax_expression",
            "dependencies",
            "description",
            "created_at",
            "updated_at",
        ]

        kwargs = {}
        extra_fields = {}

        for key, value in data.items():
            if key in known_fields:
                kwargs[key] = value
            else:
                extra_fields[key] = value

        # Parse datetime fields
        if "created_at" in kwargs and isinstance(kwargs["created_at"], str):
            kwargs["created_at"] = datetime.fromisoformat(kwargs["created_at"])
        if "updated_at" in kwargs and isinstance(kwargs["updated_at"], str):
            kwargs["updated_at"] = datetime.fromisoformat(kwargs["updated_at"])

        # Add extra fields to kwargs
        if extra_fields:
            kwargs.update(extra_fields)

        return cls(**kwargs)

    def to_json(self, indent: Optional[int] = None) -> str:
        """Convert node to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    @classmethod
    def from_json(cls, json_str: str) -> TabularNode:
        """Create node from JSON string."""
        data = json.loads(json_str)
        return cls.from_dict(data)

    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"TabularNode(id={self.id!r}, type={self.type!r}, name={self.name!r}, platform={self.platform!r})"

    def __eq__(self, other: Any) -> bool:
        """Equality comparison based on ID."""
        if not isinstance(other, TabularNode):
            return False
        return self.id == other.id

    def __hash__(self) -> int:
        """Hash based on ID."""
        return hash(self.id)


# Factory functions for common node types
def create_table_node(
    name: str,
    platform: Union[str, TabularPlatform],
    location: str,
    columns: Optional[List[Dict[str, Any]]] = None,
    partitions: Optional[List[Dict[str, Any]]] = None,
    **kwargs,
) -> TabularNode:
    """Create a table node."""
    metadata = kwargs.pop("metadata", {})
    if columns:
        metadata["columns"] = columns
    if partitions:
        metadata["partitions"] = partitions

    return TabularNode.create(
        type=TabularObjectType.TABLE,
        name=name,
        platform=platform,
        location=location,
        metadata=metadata,
        **kwargs,
    )


def create_measure_node(
    name: str,
    platform: Union[str, TabularPlatform],
    location: str,
    dax_expression: str,
    table_name: Optional[str] = None,
    format_string: Optional[str] = None,
    **kwargs,
) -> TabularNode:
    """Create a measure node."""
    metadata = kwargs.pop("metadata", {})
    if table_name:
        metadata["table_name"] = table_name
    if format_string:
        metadata["format_string"] = format_string

    platform_str = platform.value if isinstance(platform, TabularPlatform) else str(platform)
    id_name = f"{table_name}.{name}" if table_name else name
    node_id = f"{platform_str}:{TabularObjectType.MEASURE.value}:{id_name}"

    return TabularNode(
        id=node_id,
        type=TabularObjectType.MEASURE,
        name=name,
        platform=platform,
        location=location,
        dax_expression=dax_expression,
        metadata=metadata,
        **kwargs,
    )


def create_column_node(
    name: str,
    platform: Union[str, TabularPlatform],
    location: str,
    table_name: str,
    data_type: str,
    is_calculated: bool = False,
    dax_expression: Optional[str] = None,
    **kwargs,
) -> TabularNode:
    """Create a column node."""
    node_type = (
        TabularObjectType.CALCULATED_COLUMN
        if is_calculated
        else TabularObjectType.COLUMN
    )

    metadata = kwargs.pop("metadata", {})
    metadata.update(
        {
            "table_name": table_name,
            "data_type": data_type,
            "is_calculated": is_calculated,
        }
    )

    platform_str = platform.value if isinstance(platform, TabularPlatform) else str(platform)
    id_name = f"{table_name}.{name}"
    node_id = f"{platform_str}:{node_type.value}:{id_name}"

    return TabularNode(
        id=node_id,
        type=node_type,
        name=name,
        platform=platform,
        location=location,
        dax_expression=dax_expression,
        metadata=metadata,
        **kwargs,
    )


def create_relationship_node(
    name: str,
    platform: Union[str, TabularPlatform],
    location: str,
    from_table: str,
    from_column: str,
    to_table: str,
    to_column: str,
    relationship_type: str = "single",
    **kwargs,
) -> TabularNode:
    """Create a relationship node."""
    metadata = kwargs.pop("metadata", {})
    metadata.update(
        {
            "from_table": from_table,
            "from_column": from_column,
            "to_table": to_table,
            "to_column": to_column,
            "relationship_type": relationship_type,
        }
    )

    platform_str = platform.value if isinstance(platform, TabularPlatform) else str(platform)
    id_name = f"{name}({from_table}.{from_column}->{to_table}.{to_column})"
    node_id = f"{platform_str}:{TabularObjectType.RELATIONSHIP.value}:{id_name}"

    return TabularNode(
        id=node_id,
        type=TabularObjectType.RELATIONSHIP,
        name=name,
        platform=platform,
        location=location,
        metadata=metadata,
        **kwargs,
    )
