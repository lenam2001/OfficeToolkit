"""
Power BI Models
===============
Data models for Power BI domain.
"""

from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class DataType(Enum):
    """Data types in Power BI."""
    STRING = "string"
    INT64 = "int64"
    DOUBLE = "double"
    DECIMAL = "decimal"
    BOOLEAN = "boolean"
    DATETIME = "dateTime"
    CURRENCY = "currency"


class RelationshipCardinality(Enum):
    """Relationship cardinality types."""
    ONE_TO_ONE = "oneToOne"
    ONE_TO_MANY = "oneToMany"
    MANY_TO_ONE = "manyToOne"
    MANY_TO_MANY = "manyToMany"


@dataclass
class ConnectionInfo:
    """Power BI connection information."""
    port: int
    server: str = "localhost"
    database: Optional[str] = None
    connected: bool = False
    
    @property
    def connection_string(self) -> str:
        """Get ADOMD connection string."""
        return f"Data Source={self.server}:{self.port};"


@dataclass
class TableInfo:
    """Information about a table in the model."""
    name: str
    description: Optional[str] = None
    is_hidden: bool = False
    row_count: Optional[int] = None
    size_bytes: Optional[int] = None
    columns: List['ColumnInfo'] = None
    
    def __post_init__(self):
        if self.columns is None:
            self.columns = []


@dataclass
class ColumnInfo:
    """Information about a column."""
    name: str
    data_type: str
    is_hidden: bool = False
    is_key: bool = False
    description: Optional[str] = None
    format_string: Optional[str] = None


@dataclass
class MeasureInfo:
    """Information about a measure."""
    name: str
    expression: str
    table_name: str
    format_string: str = "#,##0"
    description: Optional[str] = None
    is_hidden: bool = False
    display_folder: Optional[str] = None
    
    @property
    def dax_reference(self) -> str:
        """Get DAX reference to this measure."""
        return f"[{self.name}]"


@dataclass
class HierarchyInfo:
    """Information about a hierarchy."""
    name: str
    table_name: str
    levels: List[str]
    is_hidden: bool = False
    description: Optional[str] = None


@dataclass
class RelationshipInfo:
    """Information about a relationship."""
    name: str
    from_table: str
    from_column: str
    to_table: str
    to_column: str
    cardinality: str = "oneToMany"
    is_active: bool = True


@dataclass
class PartitionInfo:
    """Information about a table partition."""
    name: str
    table_name: str
    mode: str = "import"
    source_type: Optional[str] = None
    source_expression: Optional[str] = None
    row_count: Optional[int] = None


@dataclass
class ModelInfo:
    """Information about the entire model."""
    name: str
    description: Optional[str] = None
    tables: List[TableInfo] = None
    measures: List[MeasureInfo] = None
    relationships: List[RelationshipInfo] = None
    
    def __post_init__(self):
        if self.tables is None:
            self.tables = []
        if self.measures is None:
            self.measures = []
        if self.relationships is None:
            self.relationships = []
    
    @property
    def table_count(self) -> int:
        """Get number of tables."""
        return len(self.tables)
    
    @property
    def measure_count(self) -> int:
        """Get number of measures."""
        return len(self.measures)


@dataclass
class QueryResult:
    """Result from a DAX query."""
    data: List[Dict[str, Any]]
    columns: List[str]
    row_count: int
    query: Optional[str] = None
    execution_time_ms: Optional[float] = None
    
    def __post_init__(self):
        if self.row_count is None:
            self.row_count = len(self.data)


@dataclass
class TMSLCommand:
    """TMSL command information."""
    command_type: str  # createOrReplace, delete, refresh, etc.
    object_type: str   # measure, table, column, etc.
    object_name: str
    json_command: str
    executed_at: Optional[datetime] = None
    success: Optional[bool] = None
    error_message: Optional[str] = None
