"""
Power BI-specific configuration.

Provides typed access to Power BI configuration settings.
"""

from .settings import get_settings


class PowerBIConfig:
    """Power BI configuration wrapper."""
    
    def __init__(self, settings=None):
        self._settings = settings or get_settings()
    
    @property
    def auto_detect_port(self) -> bool:
        """Whether to auto-detect Power BI Desktop port."""
        return self._settings.get("powerbi.auto_detect_port", True)
    
    @property
    def connection_timeout(self) -> int:
        """Connection timeout in seconds."""
        return self._settings.get("powerbi.connection_timeout", 30)
    
    @property
    def retry_attempts(self) -> int:
        """Number of retry attempts for connections."""
        return self._settings.get("powerbi.retry_attempts", 3)
    
    @property
    def default_port(self) -> int:
        """Default port for Power BI Desktop."""
        return self._settings.get("powerbi.default_port", 5000)
    
    @property
    def adomd_dll_path(self) -> str:
        """Path to ADOMD.NET DLLs."""
        return self._settings.get("powerbi.adomd_dll_path", "libs")
    
    @property
    def tmsl_script_timeout(self) -> int:
        """Timeout for TMSL script execution in seconds."""
        return self._settings.get("powerbi.tmsl_script_timeout", 60)
    
    def get_adomd_dlls(self) -> list[str]:
        """Get list of ADOMD.NET DLL paths."""
        dll_path = self.adomd_dll_path
        return [
            f"{dll_path}/Microsoft.AnalysisServices.AdomdClient.dll",
            f"{dll_path}/Microsoft.AnalysisServices.dll",
            f"{dll_path}/Microsoft.AnalysisServices.Core.dll",
            f"{dll_path}/Microsoft.AnalysisServices.Tabular.dll",
            f"{dll_path}/Antlr4.Runtime.Standard.dll",
        ]
    
    def get_port_range(self) -> tuple[int, int]:
        """Get port range for auto-detection."""
        return (
            self._settings.get("powerbi.port_range_start", 5000),
            self._settings.get("powerbi.port_range_end", 5010)
        )


# Global Power BI config instance
_powerbi_config_instance = None


def get_powerbi_config() -> PowerBIConfig:
    """Get or create global Power BI config instance."""
    global _powerbi_config_instance
    
    if _powerbi_config_instance is None:
        _powerbi_config_instance = PowerBIConfig()
    
    return _powerbi_config_instance