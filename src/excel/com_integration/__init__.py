"""
Excel COM Integration Layer
============================
Centralized COM interface for Excel automation.
Provides the ExcelHandler class that abstracts all COM operations.
"""

from .excel_client import ExcelClient, HAS_WIN32
from .workbook_manager import WorkbookManager
from .worksheet_manager import WorksheetManager
from .range_manager import RangeManager
from .query_manager import QueryManager
from .pivot_manager import PivotManager
from .chart_manager import ChartManager
from .validation_manager import ValidationManager
from .excel_handler import ExcelHandler

__all__ = [
    "ExcelClient",
    "WorkbookManager", 
    "WorksheetManager",
    "RangeManager",
    "QueryManager",
    "PivotManager",
    "ChartManager",
    "ValidationManager",
    "ExcelHandler",
    "HAS_WIN32",
]
