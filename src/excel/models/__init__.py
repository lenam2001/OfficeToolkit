"""
Excel Models
============
Data models for Excel domain.
"""

from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from datetime import datetime


@dataclass
class WorkbookInfo:
    """Information about an Excel workbook."""
    name: str
    full_name: str
    path: str
    sheet_count: int
    saved: bool


@dataclass
class WorksheetInfo:
    """Information about a worksheet."""
    name: str
    index: int
    visible: bool
    used_range: Optional[str] = None
    row_count: Optional[int] = None
    col_count: Optional[int] = None


@dataclass
class CellValue:
    """Value and metadata for a cell."""
    address: str
    sheet: str
    value: Any
    formula: Optional[str] = None
    data_type: Optional[str] = None


@dataclass
class RangeData:
    """Data from a range of cells."""
    sheet: str
    address: str
    data: List[List[Any]]
    rows: int
    cols: int


@dataclass
class QueryInfo:
    """Information about a Power Query."""
    name: str
    formula: str
    description: Optional[str] = None
    created: Optional[datetime] = None
    modified: Optional[datetime] = None


@dataclass
class PivotTableInfo:
    """Information about a PivotTable."""
    name: str
    sheet: str
    source_range: str
    row_fields: List[str]
    column_fields: List[str]
    data_fields: List[Dict[str, Any]]
    filter_fields: List[str]


@dataclass
class ChartInfo:
    """Information about a chart."""
    name: str
    sheet: str
    chart_type: str
    data_range: Optional[str] = None
    title: Optional[str] = None


@dataclass
class NamedRange:
    """Named range definition."""
    name: str
    sheet: str
    range_address: str
    refers_to: str


@dataclass
class DataValidation:
    """Data validation rule."""
    type: str
    formula1: Optional[str] = None
    formula2: Optional[str] = None
    allow_blank: bool = True
    show_input: bool = True
    show_error: bool = True
    input_title: Optional[str] = None
    input_message: Optional[str] = None
    error_title: Optional[str] = None
    error_message: Optional[str] = None


@dataclass
class ConditionalFormat:
    """Conditional formatting rule."""
    type: str
    priority: int
    formula: Optional[str] = None
    color_scale: Optional[Dict[str, Any]] = None
    data_bar: Optional[Dict[str, Any]] = None
    icon_set: Optional[Dict[str, Any]] = None


@dataclass
class Comment:
    """Cell comment."""
    cell_address: str
    sheet: str
    text: str
    author: Optional[str] = None
    created: Optional[datetime] = None


@dataclass
class CellFormat:
    """Cell formatting properties."""
    font_name: Optional[str] = None
    font_size: Optional[float] = None
    font_bold: Optional[bool] = None
    font_italic: Optional[bool] = None
    font_color: Optional[int] = None
    fill_color: Optional[int] = None
    border_style: Optional[int] = None
    border_color: Optional[int] = None
    number_format: Optional[str] = None
    horizontal_alignment: Optional[str] = None
    vertical_alignment: Optional[str] = None
