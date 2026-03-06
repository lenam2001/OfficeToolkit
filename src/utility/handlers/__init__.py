"""
Utility Handlers Package

This module exports all Utility handler functions.
Import ALL_UTILITY_HANDLERS to get all handler functions for Utility tools.
"""

# Import handler modules
from .common_handlers import UTILITY_HANDLERS

# Combine all handler mappings
ALL_UTILITY_HANDLERS = {}
ALL_UTILITY_HANDLERS.update(UTILITY_HANDLERS)

# Export
__all__ = [
    "UTILITY_HANDLERS",
    "ALL_UTILITY_HANDLERS",
]