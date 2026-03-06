# src/ontology/utils/importers.py
"""
Import utilities for Unified Tabular Ontology.

Provides functions for importing ontology data from various formats:
- JSON (full ontology structure)
- GraphML (graph visualization)
- CSV (tabular data for reconstruction)
- Combined formats for batch import
"""

import csv
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

# Try to import optional dependencies
try:
    import networkx as nx

    HAS_NETWORKX = True
except ImportError:
    HAS_NETWORKX = False

from ..schema.tabular_graph import TabularGraph
from ..schema.tabular_node import TabularNode, TabularObjectType, TabularPlatform

logger = logging.getLogger(__name__)


def import_from_json(
    filepath: str,
    graph_class=TabularGraph,
    strict: bool = True,
) -> Optional[TabularGraph]:
    """
    Import ontology graph from JSON file.

    Args:
        filepath: Path to JSON file
        graph_class: Graph class to instantiate (TabularGraph or ConceptGraph)
        strict: Whether to raise exceptions on validation errors

    Returns:
        TabularGraph instance or None if import failed
    """
    try:
        path = Path(filepath)
        if not path.exists():
            logger.error(f"JSON file not found: {filepath}")
            return None

        # Read and parse JSON
        content = path.read_text(encoding="utf-8")
        data = json.loads(content)

        # Check if this is a full ontology export or just graph data
        if "graph" in data:
            # Full ontology export with metadata
            graph_data = data["graph"]
        else:
            # Assume direct graph data
            graph_data = data

        # Import graph
        graph = graph_class.from_dict(graph_data)

        logger.info(f"Imported graph from JSON: {filepath} ({len(graph)} nodes)")
        return graph

    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in {filepath}: {str(e)}")
        return None
    except Exception as e:
        logger.error(f"Failed to import from JSON {filepath}: {str(e)}")
        if strict:
            raise
        return None


def import_from_graphml(
    filepath: str,
    graph_class=TabularGraph,
    strict: bool = True,
) -> Optional[TabularGraph]:
    """
    Import ontology graph from GraphML file.

    Args:
        filepath: Path to GraphML file
        graph_class: Graph class to instantiate
        strict: Whether to raise exceptions on validation errors

    Returns:
        TabularGraph instance or None if import failed
    """
    if not HAS_NETWORKX:
        logger.error("NetworkX required for GraphML import")
        return None

    try:
        path = Path(filepath)
        if not path.exists():
            logger.error(f"GraphML file not found: {filepath}")
            return None

        # Use graph class's import method if available
        if hasattr(graph_class, "import_from_graphml"):
            graph = graph_class.import_from_graphml(str(path))
            if graph:
                logger.info(
                    f"Imported graph from GraphML: {filepath} ({len(graph)} nodes)"
                )
                return graph

        # Fallback: Use NetworkX directly
        nx_graph = nx.read_graphml(str(path))
        graph = graph_class(name=nx_graph.graph.get("name", "ImportedGraph"))

        # Add nodes
        for node_id, node_data in nx_graph.nodes(data=True):
            # Try to reconstruct TabularNode from GraphML attributes
            node_type = node_data.get("type", "unknown")
            node_name = node_data.get("name", node_id)
            platform = node_data.get("platform", "unknown")
            location = node_data.get("location", "imported")

            # Create node
            node = TabularNode.create(
                type=node_type,
                name=node_name,
                platform=platform,
                location=location,
                metadata={
                    k: v
                    for k, v in node_data.items()
                    if k not in ["type", "name", "platform", "location"]
                },
            )
            graph.add_node(node)

        # Add edges
        for source, target, edge_data in nx_graph.edges(data=True):
            graph.add_edge(
                source,
                target,
                edge_data.get("type", "depends_on"),
                edge_data.get("metadata", {}),
            )

        logger.info(f"Imported graph from GraphML: {filepath} ({len(graph)} nodes)")
        return graph

    except Exception as e:
        logger.error(f"Failed to import from GraphML {filepath}: {str(e)}")
        if strict:
            raise
        return None


def import_nodes_from_csv(
    filepath: str,
    platform: Optional[Union[str, TabularPlatform]] = None,
    location: Optional[str] = None,
    strict: bool = False,
) -> List[TabularNode]:
    """
    Import nodes from CSV file.

    Args:
        filepath: Path to CSV file
        platform: Platform for imported nodes (required if not in CSV)
        location: Location for imported nodes (required if not in CSV)
        strict: Whether to skip rows with missing required fields

    Returns:
        List of TabularNode objects
    """
    nodes = []

    try:
        path = Path(filepath)
        if not path.exists():
            logger.error(f"CSV file not found: {filepath}")
            return []

        with open(filepath, "r", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            required_fields = ["id", "type", "name"]

            for row_num, row in enumerate(reader, start=1):
                try:
                    # Check required fields
                    missing_fields = [
                        f for f in required_fields if f not in row or not row[f]
                    ]
                    if missing_fields:
                        if strict:
                            logger.warning(
                                f"Row {row_num}: Missing required fields: {missing_fields}"
                            )
                            continue
                        # Try to infer missing fields
                        if "id" not in row or not row["id"]:
                            # Generate ID from other fields
                            row["id"] = (
                                f"imported:{row.get('type', 'unknown')}:{row.get('name', f'row_{row_num}')}"
                            )

                    # Parse platform
                    platform_value = platform or row.get("platform")
                    if isinstance(platform_value, str):
                        try:
                            platform_value = TabularPlatform(platform_value)
                        except ValueError:
                            platform_value = TabularPlatform.POWERBI  # Default

                    # Parse location
                    location_value = location or row.get("location", "imported")

                    # Parse type
                    type_value = row.get("type", "unknown")
                    try:
                        type_value = TabularObjectType(type_value)
                    except ValueError:
                        # Try to map common type strings
                        type_mapping = {
                            "table": TabularObjectType.TABLE,
                            "column": TabularObjectType.COLUMN,
                            "measure": TabularObjectType.MEASURE,
                            "relationship": TabularObjectType.RELATIONSHIP,
                            "calculated_column": TabularObjectType.CALCULATED_COLUMN,
                        }
                        type_value = type_mapping.get(
                            type_value.lower(), TabularObjectType.TABLE
                        )

                    # Parse dependencies
                    dependencies = []
                    deps_str = row.get("dependencies", "")
                    if deps_str:
                        dependencies = [
                            d.strip() for d in deps_str.split(",") if d.strip()
                        ]

                    # Parse metadata
                    metadata = {}
                    for key, value in row.items():
                        if key.startswith("metadata_"):
                            metadata_key = key[9:]  # Remove "metadata_" prefix
                            metadata[metadata_key] = value

                    # Create node
                    node = TabularNode(
                        id=row["id"],
                        type=type_value,
                        name=row["name"],
                        platform=platform_value or TabularPlatform.POWERBI,
                        location=location_value,
                        description=row.get("description"),
                        dependencies=dependencies,
                        metadata=metadata,
                    )
                    nodes.append(node)

                except Exception as e:
                    logger.warning(f"Row {row_num}: Failed to parse node: {str(e)}")
                    if strict:
                        raise

        logger.info(f"Imported {len(nodes)} nodes from CSV: {filepath}")
        return nodes

    except Exception as e:
        logger.error(f"Failed to import nodes from CSV {filepath}: {str(e)}")
        if strict:
            raise
        return []


def import_edges_from_csv(
    filepath: str,
    strict: bool = False,
) -> List[Dict[str, Any]]:
    """
    Import edges from CSV file.

    Args:
        filepath: Path to CSV file
        strict: Whether to skip rows with missing required fields

    Returns:
        List of edge dictionaries with keys: source, target, type, metadata
    """
    edges = []

    try:
        path = Path(filepath)
        if not path.exists():
            logger.error(f"CSV file not found: {filepath}")
            return []

        with open(filepath, "r", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            required_fields = ["source", "target"]

            for row_num, row in enumerate(reader, start=1):
                try:
                    # Check required fields
                    missing_fields = [
                        f for f in required_fields if f not in row or not row[f]
                    ]
                    if missing_fields:
                        if strict:
                            logger.warning(
                                f"Row {row_num}: Missing required fields: {missing_fields}"
                            )
                            continue
                        # Skip rows missing source or target
                        continue

                    # Parse metadata
                    metadata = {}
                    for key, value in row.items():
                        if key.startswith("metadata_"):
                            metadata_key = key[9:]  # Remove "metadata_" prefix
                            metadata[metadata_key] = value

                    edge = {
                        "source": row["source"],
                        "target": row["target"],
                        "type": row.get("type", "depends_on"),
                        "metadata": metadata,
                    }
                    edges.append(edge)

                except Exception as e:
                    logger.warning(f"Row {row_num}: Failed to parse edge: {str(e)}")
                    if strict:
                        raise

        logger.info(f"Imported {len(edges)} edges from CSV: {filepath}")
        return edges

    except Exception as e:
        logger.error(f"Failed to import edges from CSV {filepath}: {str(e)}")
        if strict:
            raise
        return []


def import_validation_results(
    filepath: str,
    format: str = "json",
    strict: bool = False,
) -> Optional[Dict[str, Any]]:
    """
    Import validation results from file.

    Args:
        filepath: Path to validation results file
        format: Input format ("json", "html", "md")
        strict: Whether to raise exceptions on parsing errors

    Returns:
        Validation results dictionary or None if import failed
    """
    try:
        path = Path(filepath)
        if not path.exists():
            logger.error(f"Validation file not found: {filepath}")
            return None

        content = path.read_text(encoding="utf-8")

        if format.lower() == "json":
            return json.loads(content)

        elif format.lower() == "html":
            # Simple HTML parsing for validation results
            # This is a basic implementation - could be enhanced with BeautifulSoup
            import re

            results = {"summary": {}, "issues": []}

            # Extract summary from <pre> tag
            summary_match = re.search(r"<pre>(.*?)</pre>", content, re.DOTALL)
            if summary_match:
                try:
                    results["summary"] = json.loads(summary_match.group(1))
                except:
                    pass

            # Extract table rows
            table_matches = re.findall(r"<tr>.*?</tr>", content, re.DOTALL)
            for match in table_matches:
                # Extract table cells
                cell_matches = re.findall(r"<td[^>]*>(.*?)</td>", match, re.DOTALL)
                if len(cell_matches) >= 4:
                    issue = {
                        "node": cell_matches[0],
                        "severity": cell_matches[1],
                        "message": cell_matches[2],
                        "code": cell_matches[3],
                    }
                    results["issues"].append(issue)

            return results

        elif format.lower() == "md":
            # Parse markdown validation results
            results = {"summary": {}, "issues": []}

            lines = content.split("\n")
            current_section = None

            for line in lines:
                line = line.strip()

                if line.startswith("## "):
                    current_section = line[3:].strip().lower()
                elif line.startswith("- **") and line.endswith("**:"):
                    # Summary item
                    key_start = line.find("**") + 2
                    key_end = line.find("**", key_start)
                    if key_end > key_start:
                        key = line[key_start:key_end].replace(" ", "_").lower()
                        value = line[key_end + 3 :].strip()
                        results["summary"][key] = value
                elif (
                    line.startswith("| ")
                    and "|" in line
                    and current_section == "issues"
                ):
                    # Table row (skip header)
                    if "Node" in line and "Severity" in line:
                        continue
                    cells = [cell.strip() for cell in line.split("|")[1:-1]]
                    if len(cells) >= 4:
                        # Clean up severity indicators
                        severity = cells[1]
                        severity = re.sub(r"[^a-zA-Z]", "", severity).lower() or "info"

                        issue = {
                            "node": cells[0],
                            "severity": severity,
                            "message": cells[2],
                            "code": cells[3].replace("`", ""),
                        }
                        results["issues"].append(issue)

            return results

        else:
            logger.error(f"Unsupported validation import format: {format}")
            return None

    except Exception as e:
        logger.error(f"Failed to import validation results from {filepath}: {str(e)}")
        if strict:
            raise
        return None


def import_ontology_multiple_formats(
    input_dir: str,
    base_name: Optional[str] = None,
    formats: Optional[List[str]] = None,
    merge_results: bool = True,
    strict: bool = False,
) -> Dict[str, Any]:
    """
    Import ontology from multiple formats and optionally merge.

    Args:
        input_dir: Directory containing input files
        base_name: Base name for files (if None, uses directory name)
        formats: List of formats to import (default: ['json', 'graphml', 'csv_nodes', 'csv_edges'])
        merge_results: Whether to merge imports into a single graph
        strict: Whether to raise exceptions on import errors

    Returns:
        Dictionary with import results and merged graph if requested
    """
    if formats is None:
        formats = ["json", "graphml", "csv_nodes", "csv_edges"]

    input_dir = Path(input_dir)
    if not input_dir.exists():
        logger.error(f"Input directory not found: {input_dir}")
        return {"success": False, "error": "Directory not found"}

    base_name = base_name or input_dir.name
    results = {
        "success": True,
        "imports": {},
        "merged_graph": None,
        "errors": [],
    }

    imported_graphs = []
    imported_nodes = []
    imported_edges = []

    for fmt in formats:
        if fmt == "json":
            filepath = input_dir / f"{base_name}.json"
            if filepath.exists():
                graph = import_from_json(str(filepath), strict=strict)
                if graph:
                    results["imports"]["json"] = {"success": True, "nodes": len(graph)}
                    imported_graphs.append(graph)
                else:
                    results["imports"]["json"] = {"success": False}
                    results["errors"].append(f"JSON import failed: {filepath}")

        elif fmt == "graphml":
            filepath = input_dir / f"{base_name}.graphml"
            if filepath.exists():
                graph = import_from_graphml(str(filepath), strict=strict)
                if graph:
                    results["imports"]["graphml"] = {
                        "success": True,
                        "nodes": len(graph),
                    }
                    imported_graphs.append(graph)
                else:
                    results["imports"]["graphml"] = {"success": False}
                    results["errors"].append(f"GraphML import failed: {filepath}")

        elif fmt == "csv_nodes":
            filepath = input_dir / f"{base_name}_nodes.csv"
            if filepath.exists():
                nodes = import_nodes_from_csv(str(filepath), strict=strict)
                if nodes:
                    results["imports"]["csv_nodes"] = {
                        "success": True,
                        "count": len(nodes),
                    }
                    imported_nodes.extend(nodes)
                else:
                    results["imports"]["csv_nodes"] = {"success": False}
                    results["errors"].append(f"CSV nodes import failed: {filepath}")

        elif fmt == "csv_edges":
            filepath = input_dir / f"{base_name}_edges.csv"
            if filepath.exists():
                edges = import_edges_from_csv(str(filepath), strict=strict)
                if edges:
                    results["imports"]["csv_edges"] = {
                        "success": True,
                        "count": len(edges),
                    }
                    imported_edges.extend(edges)
                else:
                    results["imports"]["csv_edges"] = {"success": False}
                    results["errors"].append(f"CSV edges import failed: {filepath}")

        else:
            logger.warning(f"Unknown import format: {fmt}")
            results["imports"][fmt] = {"success": False, "error": "Unknown format"}

    # Merge results if requested
    if merge_results:
        merged_graph = None

        # Prefer JSON or GraphML import as base
        if imported_graphs:
            merged_graph = imported_graphs[0]
            # Add additional nodes from other graphs
            for other_graph in imported_graphs[1:]:
                for node in other_graph:
                    if node.id not in merged_graph:
                        merged_graph.add_node(node)
                # Note: Merging edges is complex due to different graph structures
        else:
            # Create new graph from CSV imports
            merged_graph = TabularGraph(name=f"Merged_{base_name}")

            # Add nodes from CSV
            node_id_map = {}
            for node in imported_nodes:
                merged_graph.add_node(node)
                node_id_map[node.id] = node

            # Add edges from CSV
            for edge_data in imported_edges:
                source = edge_data["source"]
                target = edge_data["target"]
                if source in node_id_map and target in node_id_map:
                    merged_graph.add_edge(
                        source,
                        target,
                        edge_data["type"],
                        edge_data.get("metadata", {}),
                    )

        if merged_graph and len(merged_graph) > 0:
            results["merged_graph"] = merged_graph
            results["merged_stats"] = {
                "nodes": len(merged_graph),
                "edges": len(merged_graph._edges)
                if hasattr(merged_graph, "_edges")
                else 0,
            }
        else:
            results["errors"].append("Failed to create merged graph")

    # Check overall success
    successful_imports = sum(
        1 for imp in results["imports"].values() if imp.get("success")
    )
    total_imports = len(results["imports"])
    results["success"] = successful_imports > 0 or (
        merge_results and results.get("merged_graph")
    )

    logger.info(
        f"Multi-format import: {successful_imports}/{total_imports} successful, "
        f"merged graph: {results.get('merged_stats', {}).get('nodes', 0)} nodes"
    )

    return results


def reconstruct_graph_from_parts(
    nodes: List[TabularNode],
    edges: List[Dict[str, Any]],
    name: str = "ReconstructedGraph",
    platform: Optional[TabularPlatform] = None,
) -> TabularGraph:
    """
    Reconstruct a TabularGraph from separate node and edge lists.

    Args:
        nodes: List of TabularNode objects
        edges: List of edge dictionaries (source, target, type, metadata)
        name: Name for the reconstructed graph
        platform: Platform for the graph

    Returns:
        Reconstructed TabularGraph
    """
    graph = TabularGraph(name=name, platform=platform)

    # Add nodes
    for node in nodes:
        try:
            graph.add_node(node)
        except ValueError:
            # Node with same ID already exists - skip
            pass

    # Add edges
    for edge in edges:
        source = edge.get("source")
        target = edge.get("target")
        if source and target and source in graph and target in graph:
            try:
                graph.add_edge(
                    source,
                    target,
                    edge.get("type", "depends_on"),
                    edge.get("metadata", {}),
                )
            except ValueError:
                # Edge already exists or invalid - skip
                pass

    logger.info(
        f"Reconstructed graph '{name}' with {len(graph)} nodes and {len(edges)} edges"
    )
    return graph


# Convenience function for quick import
def quick_import(
    filepath: str,
    format: Optional[str] = None,
    strict: bool = False,
) -> Optional[TabularGraph]:
    """
    Quick import convenience function.

    Args:
        filepath: Path to import file
        format: File format (auto-detected from extension if None)
        strict: Whether to raise exceptions on errors

    Returns:
        TabularGraph instance or None if import failed
    """
    path = Path(filepath)
    if not path.exists():
        logger.error(f"File not found: {filepath}")
        return None

    # Auto-detect format from extension
    if format is None:
        suffix = path.suffix.lower()
        if suffix == ".json":
            format = "json"
        elif suffix == ".graphml":
            format = "graphml"
        elif suffix == ".csv":
            # Check if it's nodes or edges CSV
            if "_nodes.csv" in path.name.lower():
                format = "csv_nodes"
            elif "_edges.csv" in path.name.lower():
                format = "csv_edges"
            else:
                format = "csv_nodes"  # Default assumption
        else:
            logger.error(f"Could not auto-detect format for: {filepath}")
            return None

    if format == "json":
        return import_from_json(filepath, strict=strict)
    elif format == "graphml":
        return import_from_graphml(filepath, strict=strict)
    elif format == "csv_nodes":
        nodes = import_nodes_from_csv(filepath, strict=strict)
        if nodes:
            return reconstruct_graph_from_parts(nodes, [], name=f"Imported_{path.stem}")
        return None
    else:
        logger.error(f"Unsupported format for quick import: {format}")
        return None
