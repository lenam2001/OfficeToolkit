"""
Configuration settings loader.

Supports loading from:
1. Default values (in code)
2. Config file (JSON or YAML)
3. Environment variables (highest priority)
"""

import os
import json
import yaml
from pathlib import Path
from typing import Any, Dict, Optional, Union


class Settings:
    """Central settings manager for the MCP server."""
    
    def __init__(self, config_file: Optional[Union[str, Path]] = None):
        self.config_file = config_file
        self._config: Dict[str, Any] = {}
        self.load()
    
    def load(self) -> None:
        """Load configuration from all sources."""
        # Start with defaults
        self._config = self._get_defaults()
        
        # Load from config file if provided
        if self.config_file and os.path.exists(self.config_file):
            file_config = self._load_config_file(self.config_file)
            self._config = self._deep_merge(self._config, file_config)
        
        # Override with environment variables
        env_config = self._load_from_env()
        self._config = self._deep_merge(self._config, env_config)
    
    def _get_defaults(self) -> Dict[str, Any]:
        """Return default configuration values."""
        return {
            "powerbi": {
                "auto_detect_port": True,
                "connection_timeout": 30,
                "retry_attempts": 3
            },
            "excel": {
                "visible": True,
                "display_alerts": False,
                "default_workbook": None
            },
            "logging": {
                "level": "INFO",
                "file": "logs/mcp_server.log",
                "max_size_mb": 10,
                "backup_count": 5
            },
            "debug": False,
            "test_mode": False
        }
    
    def _load_config_file(self, config_file: Union[str, Path]) -> Dict[str, Any]:
        """Load configuration from JSON or YAML file."""
        config_path = Path(config_file)
        if not config_path.exists():
            return {}
        
        with open(config_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Try JSON first, then YAML
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            try:
                return yaml.safe_load(content) or {}
            except yaml.YAMLError:
                return {}
    
    def _load_from_env(self) -> Dict[str, Any]:
        """Load configuration from environment variables."""
        env_config = {
            "powerbi": {
                "auto_detect_port": self._get_env_bool("POWERBI_AUTO_DETECT_PORT"),
                "connection_timeout": self._get_env_int("POWERBI_CONNECTION_TIMEOUT"),
                "retry_attempts": self._get_env_int("POWERBI_RETRY_ATTEMPTS")
            },
            "excel": {
                "visible": self._get_env_bool("EXCEL_VISIBLE"),
                "display_alerts": self._get_env_bool("EXCEL_DISPLAY_ALERTS"),
                "default_workbook": self._get_env_str("EXCEL_DEFAULT_WORKBOOK", allow_null=True)
            },
            "logging": {
                "level": self._get_env_str("LOG_LEVEL"),
                "file": self._get_env_str("LOG_FILE"),
                "max_size_mb": self._get_env_int("LOG_MAX_SIZE_MB"),
                "backup_count": self._get_env_int("LOG_BACKUP_COUNT")
            },
            "debug": self._get_env_bool("DEBUG"),
            "test_mode": self._get_env_bool("TEST_MODE")
        }
        
        # Remove None values to avoid overwriting existing config
        return self._clean_none_values(env_config)
    
    def _get_env_str(self, key: str, default: Optional[str] = None, allow_null: bool = False) -> Optional[str]:
        """Get string value from environment variable."""
        value = os.getenv(key)
        if value is None:
            return default
        if allow_null and value.lower() == "null":
            return None
        return value
    
    def _get_env_int(self, key: str, default: Optional[int] = None) -> Optional[int]:
        """Get integer value from environment variable."""
        value = os.getenv(key)
        if value is None:
            return default
        try:
            return int(value)
        except (ValueError, TypeError):
            return default
    
    def _get_env_bool(self, key: str, default: Optional[bool] = None) -> Optional[bool]:
        """Get boolean value from environment variable."""
        value = os.getenv(key)
        if value is None:
            return default
        value_lower = value.lower()
        if value_lower in ("true", "1", "yes", "on"):
            return True
        elif value_lower in ("false", "0", "no", "off"):
            return False
        return default
    
    def _deep_merge(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Deep merge two dictionaries."""
        result = base.copy()
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            elif value is not None:
                result[key] = value
        
        return result
    
    def _clean_none_values(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Remove None values from nested dictionary."""
        cleaned = {}
        for key, value in config.items():
            if isinstance(value, dict):
                nested_cleaned = self._clean_none_values(value)
                if nested_cleaned:
                    cleaned[key] = nested_cleaned
            elif value is not None:
                cleaned[key] = value
        return cleaned
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot notation key."""
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def __getitem__(self, key: str) -> Any:
        """Get configuration value using bracket notation."""
        return self.get(key)
    
    def __contains__(self, key: str) -> bool:
        """Check if configuration key exists."""
        return self.get(key) is not None
    
    @property
    def powerbi(self) -> Dict[str, Any]:
        """Get Power BI configuration."""
        return self.get("powerbi", {})
    
    @property
    def excel(self) -> Dict[str, Any]:
        """Get Excel configuration."""
        return self.get("excel", {})
    
    @property
    def logging(self) -> Dict[str, Any]:
        """Get logging configuration."""
        return self.get("logging", {})
    
    def reload(self) -> None:
        """Reload configuration from all sources."""
        self.load()


# Global settings instance
_settings_instance: Optional[Settings] = None


def get_settings(config_file: Optional[Union[str, Path]] = None) -> Settings:
    """Get or create global settings instance."""
    global _settings_instance
    
    if _settings_instance is None:
        if config_file is None:
            # Try to find config file in common locations
            config_paths = [
                Path("config/settings.json"),
                Path("config/settings.yaml"),
                Path("config/settings.yml"),
                Path("settings.json"),
                Path("settings.yaml"),
                Path("settings.yml"),
            ]
            
            for path in config_paths:
                if path.exists():
                    config_file = path
                    break
        
        _settings_instance = Settings(config_file)
    
    return _settings_instance