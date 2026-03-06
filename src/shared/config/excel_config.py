"""
Excel-specific configuration.

Provides typed access to Excel configuration settings.
"""

from typing import Optional
from .settings import get_settings


class ExcelConfig:
    """Excel configuration wrapper."""
    
    def __init__(self, settings=None):
        self._settings = settings or get_settings()
    
    @property
    def visible(self) -> bool:
        """Whether Excel should be visible during automation."""
        return self._settings.get("excel.visible", True)
    
    @property
    def display_alerts(self) -> bool:
        """Whether Excel should display alerts."""
        return self._settings.get("excel.display_alerts", False)
    
    @property
    def default_workbook(self) -> Optional[str]:
        """Default workbook path for operations."""
        value = self._settings.get("excel.default_workbook")
        return value if value != "null" else None
    
    @property
    def com_timeout(self) -> int:
        """COM operation timeout in seconds."""
        return self._settings.get("excel.com_timeout", 30)
    
    @property
    def auto_quit(self) -> bool:
        """Whether to automatically quit Excel after operations."""
        return self._settings.get("excel.auto_quit", True)
    
    @property
    def save_changes(self) -> bool:
        """Whether to save changes to workbooks."""
        return self._settings.get("excel.save_changes", True)
    
    def get_workbook_path(self, workbook: Optional[str] = None) -> Optional[str]:
        """Get workbook path, using default if not provided."""
        if workbook:
            return workbook
        return self.default_workbook


# Global Excel config instance
_excel_config_instance: Optional[ExcelConfig] = None


def get_excel_config() -> ExcelConfig:
    """Get or create global Excel config instance."""
    global _excel_config_instance
    
    if _excel_config_instance is None:
        _excel_config_instance = ExcelConfig()
    
    return _excel_config_instance