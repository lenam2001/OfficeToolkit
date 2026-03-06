"""
Power BI Handlers Package

This module exports all Power BI handler functions organized by priority.
Import ALL_POWERBI_HANDLERS to get all handler functions for Power BI tools.
"""

# Import handler modules
from .basic_handlers import PRIORITY_3_HANDLERS
from .exploration_handlers import PRIORITY_1_HANDLERS
from .measure_handlers import PRIORITY_2_HANDLERS

# Combine all handler mappings
ALL_POWERBI_HANDLERS = {}
ALL_POWERBI_HANDLERS.update(PRIORITY_1_HANDLERS)
ALL_POWERBI_HANDLERS.update(PRIORITY_2_HANDLERS)
ALL_POWERBI_HANDLERS.update(PRIORITY_3_HANDLERS)

# Export
__all__ = [
    "PRIORITY_1_HANDLERS",
    "PRIORITY_2_HANDLERS",
    "PRIORITY_3_HANDLERS",
    "ALL_POWERBI_HANDLERS",
]
