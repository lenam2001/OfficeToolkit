"""
Power BI TOM Integration Layer
==============================
Tabular Object Model (TOM) interface for Power BI automation.
Provides write operations via Microsoft.AnalysisServices.Tabular
"""

import sys
from pathlib import Path

# Load TOM DLLs from analysis-services folder
try:
    import clr
    
    libs_dir = Path(__file__).parent.parent.parent.parent / "libs"
    as_dir = libs_dir / "analysis-services"
    
    # Add to path
    sys.path.append(str(libs_dir))
    sys.path.append(str(as_dir))
    
    # Load required DLLs in order
    tom_dlls = [
        "Microsoft.AnalysisServices.Core.dll",
        "Microsoft.AnalysisServices.dll", 
        "Microsoft.AnalysisServices.Runtime.Core.dll",
        "Microsoft.AnalysisServices.Runtime.Windows.dll",
        "Microsoft.AnalysisServices.Tabular.dll",
        "Microsoft.AnalysisServices.Tabular.Json.dll"
    ]
    
    for dll in tom_dlls:
        dll_path = as_dir / dll
        if dll_path.exists():
            clr.AddReference(str(dll_path))
    
    # Import TOM namespaces
    from Microsoft.AnalysisServices.Tabular import (
        Server,
        Database,
        Model,
        Table,
        Column,
        Measure,
        Relationship
    )
    
    HAS_TOM = True
    
except Exception as e:
    print(f"[WARN] TOM initialization failed: {e}")
    HAS_TOM = False
    Server = Database = Model = Table = Column = Measure = Relationship = None

__all__ = [
    "HAS_TOM",
    "Server",
    "Database", 
    "Model",
    "Table",
    "Column",
    "Measure",
    "Relationship"
]
