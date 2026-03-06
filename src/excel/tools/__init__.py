"""
Excel Tool Definitions

This module exports all Excel tool definitions organized by priority.
Import ALL_EXCEL_TOOLS to get all 68 Excel tools.
"""

from .advanced import PRIORITY_7_TOOLS
from .audit import PRIORITY_8_TOOLS
from .basic_operations import PRIORITY_1_TOOLS
from .database import PRIORITY_6_TOOLS
from .datamodel_dax import DATAMODEL_DAX_TOOLS as PRIORITY_4_TOOLS
from .formatting import PRIORITY_2_TOOLS
from .pivottable import PRIORITY_5_TOOLS
from .powerquery import PRIORITY_3_TOOLS

# Combine all priority tools into a single list
ALL_EXCEL_TOOLS = (
    PRIORITY_1_TOOLS
    + PRIORITY_2_TOOLS
    + PRIORITY_3_TOOLS
    + PRIORITY_4_TOOLS
    + PRIORITY_5_TOOLS
    + PRIORITY_6_TOOLS
    + PRIORITY_7_TOOLS
    + PRIORITY_8_TOOLS
)

# Export individual priorities for fine-grained imports
__all__ = [
    "PRIORITY_1_TOOLS",
    "PRIORITY_2_TOOLS",
    "PRIORITY_3_TOOLS",
    "PRIORITY_4_TOOLS",
    "PRIORITY_5_TOOLS",
    "PRIORITY_6_TOOLS",
    "PRIORITY_7_TOOLS",
    "PRIORITY_8_TOOLS",
    "ALL_EXCEL_TOOLS",
]
