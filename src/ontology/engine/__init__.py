# src/ontology/engine/__init__.py
"""
Ontology Engine Module for Unified Tabular Model Understanding

Provides the main orchestration engine and advanced semantic capabilities for
Power BI and Excel Power Pivot models.
"""

# Core engine classes
# Validation classes
from ..parser.dax_validator import (
    DaxValidator,
    ValidationCategory,
    ValidationIssue,
    ValidationResult,
    ValidationSeverity,
    get_dax_validator,
)
from .concept_graph import Concept, ConceptGraph, SemanticRelationshipType, Topic
from .ontology_engine import OntologyEngine, OntologyEngineState, create_ontology_engine
from .semantic_search import (
    SearchAlgorithm,
    SearchConfig,
    SearchResult,
    SearchScope,
    SemanticSearchEngine,
    create_semantic_search_engine,
)

__all__ = [
    # Main engine classes
    "OntologyEngine",
    "ConceptGraph",
    "SemanticSearchEngine",
    # Engine state
    "OntologyEngineState",
    # Semantic search
    "SearchAlgorithm",
    "SearchScope",
    "SearchConfig",
    "SearchResult",
    # Concept graph
    "Concept",
    "Topic",
    "SemanticRelationshipType",
    # Validation
    "DaxValidator",
    "ValidationSeverity",
    "ValidationCategory",
    "ValidationIssue",
    "ValidationResult",
    # Factory functions
    "create_ontology_engine",
    "create_semantic_search_engine",
    "get_dax_validator",
]

__version__ = "0.1.0"
__author__ = "MsOffice Toolkit Team"


# Convenience functions for common operations
def create_default_ontology_engine() -> OntologyEngine:
    """
    Create a default OntologyEngine with sensible defaults.

    Returns:
        OntologyEngine instance configured for general use
    """
    return create_ontology_engine(
        name="DefaultOntologyEngine",
        cache_enabled=True,
        log_level="INFO",
    )


def create_default_search_engine() -> SemanticSearchEngine:
    """
    Create a default SemanticSearchEngine with sensible defaults.

    Returns:
        SemanticSearchEngine instance configured for general use
    """
    return create_semantic_search_engine(
        name="DefaultSearchEngine",
        cache_enabled=True,
        log_level="INFO",
    )


def get_engine_info() -> dict:
    """
    Get information about available engine capabilities.

    Returns:
        Dictionary with engine capabilities information
    """
    return {
        "version": __version__,
        "author": __author__,
        "core_classes": [
            "OntologyEngine",
            "ConceptGraph",
            "SemanticSearchEngine",
        ],
        "search_algorithms": [algo.value for algo in SearchAlgorithm],
        "engine_states": [state.value for state in OntologyEngineState],
        "validation_categories": [cat.value for cat in ValidationCategory],
        "validation_severities": [sev.value for sev in ValidationSeverity],
    }
