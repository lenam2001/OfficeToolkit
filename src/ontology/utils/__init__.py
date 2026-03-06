# src/ontology/utils/__init__.py
"""
Utility Module for Unified Tabular Ontology

Provides export and import utilities for Tabular ontology data in various formats.
Includes functions for JSON, GraphML, CSV, HTML, and Markdown formats.
"""

# Export utilities
from .exporters import (
    export_edges_to_csv,
    export_nodes_to_csv,
    export_ontology_multiple_formats,
    export_to_graphml,
    export_to_html_report,
    export_to_json,
    export_to_markdown,
    export_validation_results,
)

# Import utilities
from .importers import (
    import_edges_from_csv,
    import_from_graphml,
    import_from_json,
    import_nodes_from_csv,
    import_ontology_multiple_formats,
    import_validation_results,
    quick_import,
    reconstruct_graph_from_parts,
)

__all__ = [
    # Export functions
    "export_to_json",
    "export_to_graphml",
    "export_nodes_to_csv",
    "export_edges_to_csv",
    "export_to_html_report",
    "export_to_markdown",
    "export_validation_results",
    "export_ontology_multiple_formats",
    # Import functions
    "import_from_json",
    "import_from_graphml",
    "import_nodes_from_csv",
    "import_edges_from_csv",
    "import_validation_results",
    "import_ontology_multiple_formats",
    "reconstruct_graph_from_parts",
    "quick_import",
]

__version__ = "0.1.0"
__author__ = "MsOffice Toolkit Team"


# Convenience functions
def get_available_export_formats() -> dict:
    """
    Get information about available export formats.

    Returns:
        Dictionary with format information
    """
    return {
        "json": {
            "description": "Full ontology structure in JSON format",
            "function": "export_to_json",
            "supports_metadata": True,
        },
        "graphml": {
            "description": "Graph visualization format for tools like Gephi",
            "function": "export_to_graphml",
            "requires_networkx": True,
        },
        "csv_nodes": {
            "description": "Tabular data of nodes for analysis in spreadsheets",
            "function": "export_nodes_to_csv",
            "columns": ["id", "type", "name", "platform", "description", "metadata"],
        },
        "csv_edges": {
            "description": "Tabular data of edges for relationship analysis",
            "function": "export_edges_to_csv",
            "columns": ["source", "target", "type", "metadata"],
        },
        "html": {
            "description": "Human-readable HTML report with metrics and visualizations",
            "function": "export_to_html_report",
            "interactive": False,
        },
        "markdown": {
            "description": "Documentation in Markdown format for version control",
            "function": "export_to_markdown",
            "supports_toc": True,
        },
    }


def get_available_import_formats() -> dict:
    """
    Get information about available import formats.

    Returns:
        Dictionary with format information
    """
    return {
        "json": {
            "description": "Import from JSON ontology export",
            "function": "import_from_json",
            "preserves_structure": True,
        },
        "graphml": {
            "description": "Import from GraphML format",
            "function": "import_from_graphml",
            "requires_networkx": True,
        },
        "csv_nodes": {
            "description": "Import nodes from CSV file",
            "function": "import_nodes_from_csv",
            "required_columns": ["id", "type", "name"],
        },
        "csv_edges": {
            "description": "Import edges from CSV file",
            "function": "import_edges_from_csv",
            "required_columns": ["source", "target"],
        },
    }


def get_format_from_extension(filepath: str) -> str:
    """
    Guess format from file extension.

    Args:
        filepath: Path to file

    Returns:
        Format string or "unknown"
    """
    import os

    ext = os.path.splitext(filepath)[1].lower()
    format_map = {
        ".json": "json",
        ".graphml": "graphml",
        ".csv": "csv",
        ".html": "html",
        ".htm": "html",
        ".md": "markdown",
        ".markdown": "markdown",
    }
    return format_map.get(ext, "unknown")


def is_export_format_supported(format: str) -> bool:
    """
    Check if export format is supported.

    Args:
        format: Format name (e.g., "json", "csv_nodes", "html")

    Returns:
        True if format is supported, False otherwise
    """
    export_functions = {
        "json": export_to_json,
        "graphml": export_to_graphml,
        "csv_nodes": export_nodes_to_csv,
        "csv_edges": export_edges_to_csv,
        "html": export_to_html_report,
        "markdown": export_to_markdown,
    }
    return format in export_functions


def is_import_format_supported(format: str) -> bool:
    """
    Check if import format is supported.

    Args:
        format: Format name (e.g., "json", "graphml", "csv_nodes")

    Returns:
        True if format is supported, False otherwise
    """
    import_functions = {
        "json": import_from_json,
        "graphml": import_from_graphml,
        "csv_nodes": import_nodes_from_csv,
        "csv_edges": import_edges_from_csv,
    }
    return format in import_functions


# Utility classes for batch operations
class ExportManager:
    """Manager for batch export operations."""

    def __init__(self, output_dir: str):
        """
        Initialize export manager.

        Args:
            output_dir: Directory for export files
        """
        self.output_dir = output_dir
        self.exports = []

    def add_export(self, graph, base_name: str, formats: list):
        """
        Add an export job to the manager.

        Args:
            graph: TabularGraph to export
            base_name: Base name for export files
            formats: List of formats to export

        Returns:
            Export job ID
        """
        import uuid

        job_id = str(uuid.uuid4())[:8]
        self.exports.append(
            {
                "id": job_id,
                "graph": graph,
                "base_name": base_name,
                "formats": formats,
                "status": "pending",
            }
        )
        return job_id

    def execute_exports(self):
        """
        Execute all pending exports.

        Returns:
            Dictionary with export results
        """
        results = {}
        for export in self.exports:
            if export["status"] == "pending":
                try:
                    result = export_ontology_multiple_formats(
                        graph=export["graph"],
                        output_dir=self.output_dir,
                        base_name=export["base_name"],
                        formats=export["formats"],
                    )
                    export["status"] = "completed"
                    results[export["id"]] = {
                        "success": True,
                        "results": result,
                    }
                except Exception as e:
                    export["status"] = "failed"
                    results[export["id"]] = {
                        "success": False,
                        "error": str(e),
                    }
        return results


class ImportManager:
    """Manager for batch import operations."""

    def __init__(self, input_dir: str):
        """
        Initialize import manager.

        Args:
            input_dir: Directory containing import files
        """
        self.input_dir = input_dir
        self.imports = []

    def add_import(self, base_name: str, formats: list, merge: bool = True):
        """
        Add an import job to the manager.

        Args:
            base_name: Base name for import files
            formats: List of formats to import
            merge: Whether to merge imports

        Returns:
            Import job ID
        """
        import uuid

        job_id = str(uuid.uuid4())[:8]
        self.imports.append(
            {
                "id": job_id,
                "base_name": base_name,
                "formats": formats,
                "merge": merge,
                "status": "pending",
            }
        )
        return job_id

    def execute_imports(self):
        """
        Execute all pending imports.

        Returns:
            Dictionary with import results
        """
        results = {}
        for import_job in self.imports:
            if import_job["status"] == "pending":
                try:
                    result = import_ontology_multiple_formats(
                        input_dir=self.input_dir,
                        base_name=import_job["base_name"],
                        formats=import_job["formats"],
                        merge_results=import_job["merge"],
                    )
                    import_job["status"] = "completed"
                    results[import_job["id"]] = {
                        "success": True,
                        "results": result,
                    }
                except Exception as e:
                    import_job["status"] = "failed"
                    results[import_job["id"]] = {
                        "success": False,
                        "error": str(e),
                    }
        return results
