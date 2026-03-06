"""
Excel Handlers Package

This module exports all Excel handler functions organized by priority.
Import ALL_EXCEL_HANDLERS to get all handler functions for Excel tools.
"""

# Import handler modules
from .basic_handlers import PRIORITY_1_HANDLERS
from .formatting_handlers import PRIORITY_2_HANDLERS
from .powerquery_handlers import PRIORITY_3_HANDLERS
from .datamodel_handlers import PRIORITY_4_HANDLERS
from .pivottable_handlers import PRIORITY_5_HANDLERS
from .database_handlers import PRIORITY_6_HANDLERS
from .advanced_handlers import PRIORITY_7_HANDLERS
from .audit_handlers import PRIORITY_8_HANDLERS

# Combine all handler mappings
ALL_EXCEL_HANDLERS = {}
ALL_EXCEL_HANDLERS.update(PRIORITY_1_HANDLERS)
ALL_EXCEL_HANDLERS.update(PRIORITY_2_HANDLERS)
ALL_EXCEL_HANDLERS.update(PRIORITY_3_HANDLERS)
ALL_EXCEL_HANDLERS.update(PRIORITY_4_HANDLERS)
ALL_EXCEL_HANDLERS.update(PRIORITY_5_HANDLERS)
ALL_EXCEL_HANDLERS.update(PRIORITY_6_HANDLERS)
ALL_EXCEL_HANDLERS.update(PRIORITY_7_HANDLERS)
ALL_EXCEL_HANDLERS.update(PRIORITY_8_HANDLERS)

# Export
__all__ = [
    "PRIORITY_1_HANDLERS",
    "PRIORITY_2_HANDLERS",
    "PRIORITY_3_HANDLERS",
    "PRIORITY_4_HANDLERS",
    "PRIORITY_5_HANDLERS",
    "PRIORITY_6_HANDLERS",
    "PRIORITY_7_HANDLERS",
    "PRIORITY_8_HANDLERS",
    "ALL_EXCEL_HANDLERS",
]
