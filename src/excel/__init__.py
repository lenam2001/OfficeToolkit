"""
Excel Automation Domain

This module contains Excel-specific tools, handlers, COM integration,
and utilities for Excel automation.
"""

# Import tool definitions
try:
    from .tools import (
        ALL_EXCEL_TOOLS,
        PRIORITY_1_TOOLS,
        PRIORITY_2_TOOLS,
        PRIORITY_3_TOOLS,
        PRIORITY_4_TOOLS,
        PRIORITY_5_TOOLS,
        PRIORITY_6_TOOLS,
        PRIORITY_7_TOOLS,
        PRIORITY_8_TOOLS,
    )
except ImportError:
    # Fallback for development phase
    ALL_EXCEL_TOOLS = []
    PRIORITY_1_TOOLS = []
    PRIORITY_2_TOOLS = []
    PRIORITY_3_TOOLS = []
    PRIORITY_4_TOOLS = []
    PRIORITY_5_TOOLS = []
    PRIORITY_6_TOOLS = []
    PRIORITY_7_TOOLS = []
    PRIORITY_8_TOOLS = []

# Import handler definitions
try:
    from .handlers import (
        ALL_EXCEL_HANDLERS,
    )
except ImportError:
    # Fallback for development phase
    ALL_EXCEL_HANDLERS = {}

# Export primary interfaces
__all__ = [
    # Tool definitions
    "ALL_EXCEL_TOOLS",
    "PRIORITY_1_TOOLS",
    "PRIORITY_2_TOOLS",
    "PRIORITY_3_TOOLS",
    "PRIORITY_4_TOOLS",
    "PRIORITY_5_TOOLS",
    "PRIORITY_6_TOOLS",
    "PRIORITY_7_TOOLS",
    "PRIORITY_8_TOOLS",
    # Handler mappings
    "ALL_EXCEL_HANDLERS",
]
