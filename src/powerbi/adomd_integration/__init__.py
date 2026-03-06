"""
Power BI ADOMD Integration Layer
================================
Centralized ADOMD interface for Power BI automation.
Provides connection management, query execution, and TMSL support.
"""

from .client import AdomdClient, HAS_ADOMD
from .connection import ConnectionManager
from .query_builder import QueryBuilder, TMSLBuilder
from .port_detector import PortDetector

__all__ = [
    "AdomdClient",
    "ConnectionManager",
    "QueryBuilder",
    "TMSLBuilder",
    "PortDetector",
    "HAS_ADOMD",
]
