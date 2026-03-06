"""
Unified Tabular Data Model Ontology

This module provides semantic understanding of Power BI and Excel Power Pivot models.
It includes DAX parsing, ontology graph construction, and platform adapters.
"""

__version__ = "0.1.0"
__author__ = "MsOffice Toolkit Team"

# Schema types
from .schema.tabular_node import (
    TabularNode,
    TabularObjectType,
    TabularPlatform,
)
from .schema.tabular_graph import TabularGraph

# Platform adapters
from .adapters.excel_powerpivot_adapter import ExcelPowerPivotAdapter
from .adapters.tabular_adapter import (
    PowerBIAdapter,
    TabularAdapter,
)

# Ontology engine
from .engine.ontology_engine import OntologyEngine
from .engine.semantic_search import SemanticSearchEngine

# Parser services
from .parser.dax_parser_service import DaxParserService
from .parser.dax_validator import DaxValidator
from .schema.tabular_graph import TabularGraph
from .schema.tabular_node import TabularNode

# Utility functions
from .utils.exporters import export_to_graphml, export_to_json
from .utils.importers import import_from_json

__all__ = [
    # Schema
    "TabularNode",
    "TabularGraph",
    "TabularObjectType",
    "TabularPlatform",
    # Parser
    "DaxParserService",
    "DaxValidator",
    # Adapters
    "TabularAdapter",
    "PowerBIAdapter",
    "ExcelPowerPivotAdapter",
    # Engine
    "OntologyEngine",
    "ConceptGraph",
    "SemanticSearchEngine",
    # Utilities
    "export_to_json",
    "export_to_graphml",
    "import_from_json",
]
