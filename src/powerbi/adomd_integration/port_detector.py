"""
Port Detector
=============
Detect Power BI Desktop port automatically.
"""

import psutil
from typing import Optional


class PortDetector:
    """Detect Power BI Desktop port by finding msmdsrv.exe process."""
    
    @staticmethod
    def detect_port() -> Optional[int]:
        """
        Detect Power BI Desktop port.
        
        Returns:
            Port number if found, None otherwise
        """
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                if proc.info['name'] and 'msmdsrv.exe' in proc.info['name'].lower():
                    try:
                        for conn in proc.net_connections():
                            if conn.status == 'LISTEN' and conn.laddr.port > 0:
                                return conn.laddr.port
                    except (psutil.AccessDenied, psutil.NoSuchProcess):
                        continue
        except Exception as e:
            print(f"Error detecting port: {e}")
        return None
    
    @staticmethod
    def is_powerbi_running() -> bool:
        """
        Check if Power BI Desktop is running.
        
        Returns:
            True if Power BI Desktop process found
        """
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                if proc.info['name'] and 'msmdsrv.exe' in proc.info['name'].lower():
                    return True
        except Exception:
            pass
        return False
