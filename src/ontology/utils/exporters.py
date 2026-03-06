# src/ontology/utils/exporters.py
"""
Export utilities for Unified Tabular Ontology.

Provides functions for exporting ontology data to various formats:
- JSON (full ontology structure)
- GraphML (graph visualization)
- CSV (tabular data for analysis)
- HTML (human-readable reports)
- Markdown (documentation)
"""

import csv
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

# Lazy import for NetworkX in functions where needed
HAS_NETWORKX = None 

from ..schema.tabular_graph import TabularGraph
from ..schema.tabular_node import TabularNode, TabularObjectType

logger = logging.getLogger(__name__)


def export_to_json(
    graph: TabularGraph,
    filepath: str,
    include_metadata: bool = True,
    pretty_print: bool = True,
) -> bool:
    """
    Export ontology graph to JSON file.

    Args:
        graph: TabularGraph to export
        filepath: Path to output JSON file
        include_metadata: Whether to include node metadata
        pretty_print: Whether to format JSON with indentation

    Returns:
        True if export successful, False otherwise
    """
    try:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        export_data = graph.to_dict()

        if not include_metadata:
            # Remove metadata from nodes for cleaner export
            for node_data in export_data.get("nodes", []):
                node_data.pop("metadata", None)

        indent = 2 if pretty_print else None
        path.write_text(
            json.dumps(export_data, indent=indent, ensure_ascii=False), encoding="utf-8"
        )

        logger.info(f"Exported graph to JSON: {filepath}")
        return True

    except Exception as e:
        logger.error(f"Failed to export to JSON: {str(e)}")
        return False


def export_to_graphml(graph: TabularGraph, filepath: str) -> bool:
    """
    Export ontology graph to GraphML format.

    Args:
        graph: TabularGraph to export
        filepath: Path to output GraphML file

    Returns:
        True if export successful, False otherwise
    """
    try:
        # Lazy import of TabularGraph methods that use networkx
        return graph.export_to_graphml(filepath)

    except Exception as e:
        logger.error(f"Failed to export to GraphML: {str(e)}")
        return False


def export_nodes_to_csv(
    graph: TabularGraph,
    filepath: str,
    include_types: Optional[List[TabularObjectType]] = None,
    exclude_hidden: bool = True,
) -> bool:
    """
    Export nodes to CSV file.

    Args:
        graph: TabularGraph containing nodes
        filepath: Path to output CSV file
        include_types: Optional list of node types to include
        exclude_hidden: Whether to exclude hidden nodes

    Returns:
        True if export successful, False otherwise
    """
    try:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        # Collect nodes
        nodes = []
        for node in graph:
            # Filter by type
            if include_types and node.type not in include_types:
                continue

            # Filter hidden nodes
            if exclude_hidden and node.metadata.get("is_hidden"):
                continue

            nodes.append(node)

        if not nodes:
            logger.warning("No nodes to export")
            return False

        # Determine CSV columns
        # Start with standard fields
        fieldnames = [
            "id",
            "type",
            "name",
            "platform",
            "location",
            "description",
            "has_dax",
            "dependency_count",
        ]

        # Add common metadata fields
        common_metadata_fields = {
            "table_name",
            "data_type",
            "format_string",
            "is_hidden",
            "is_calculated",
        }

        # Check which metadata fields exist in the nodes
        all_metadata_fields = set()
        for node in nodes:
            all_metadata_fields.update(node.metadata.keys())

        # Add metadata fields that are common or present in any node
        for field in sorted(all_metadata_fields):
            if field in common_metadata_fields or any(
                field in node.metadata for node in nodes
            ):
                fieldnames.append(f"metadata_{field}")

        # Write CSV
        with open(filepath, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for node in nodes:
                row = {
                    "id": node.id,
                    "type": (
                        node.type.value
                        if hasattr(node.type, "value")
                        else str(node.type)
                    ),
                    "name": node.name,
                    "platform": (
                        node.platform.value
                        if hasattr(node.platform, "value")
                        else str(node.platform)
                    ),
                    "location": node.location,
                    "description": node.description or "",
                    "has_dax": "true" if node.dax_expression else "false",
                    "dependency_count": len(node.dependencies),
                }

                # Add metadata fields
                for field in all_metadata_fields:
                    if f"metadata_{field}" in fieldnames:
                        row[f"metadata_{field}"] = str(
                            node.metadata.get(field, "")
                        ).replace("\n", " ")

                writer.writerow(row)

        logger.info(f"Exported {len(nodes)} nodes to CSV: {filepath}")
        return True

    except Exception as e:
        logger.error(f"Failed to export nodes to CSV: {str(e)}")
        return False


def export_edges_to_csv(
    graph: TabularGraph,
    filepath: str,
    include_edge_types: Optional[List[str]] = None,
) -> bool:
    """
    Export edges to CSV file.

    Args:
        graph: TabularGraph containing edges
        filepath: Path to output CSV file
        include_edge_types: Optional list of edge types to include

    Returns:
        True if export successful, False otherwise
    """
    try:
        # Get edges from graph (this depends on graph implementation)
        # For now, use graph.to_dict() and extract edges
        graph_dict = graph.to_dict()
        edges = graph_dict.get("edges", [])

        if not edges:
            logger.warning("No edges to export")
            return False

        # Filter by edge type if specified
        if include_edge_types:
            edges = [
                edge for edge in edges if edge.get("type", "") in include_edge_types
            ]

        if not edges:
            logger.warning("No edges match the specified types")
            return False

        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        # Determine CSV columns
        fieldnames = ["source", "target", "type"]

        # Find all metadata keys in edges
        all_metadata_keys = set()
        for edge in edges:
            metadata = edge.get("metadata", {})
            all_metadata_keys.update(metadata.keys())

        # Add metadata columns
        for key in sorted(all_metadata_keys):
            fieldnames.append(f"metadata_{key}")

        # Write CSV
        with open(filepath, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for edge in edges:
                row = {
                    "source": edge["source"],
                    "target": edge["target"],
                    "type": edge.get("type", "unknown"),
                }

                # Add metadata fields
                metadata = edge.get("metadata", {})
                for key in all_metadata_keys:
                    row[f"metadata_{key}"] = str(metadata.get(key, "")).replace(
                        "\n", " "
                    )

                writer.writerow(row)

        logger.info(f"Exported {len(edges)} edges to CSV: {filepath}")
        return True

    except Exception as e:
        logger.error(f"Failed to export edges to CSV: {str(e)}")
        return False


def export_to_html_report(
    graph: TabularGraph,
    filepath: str,
    title: str = "Tabular Model Ontology Report",
    include_metrics: bool = True,
    include_sample_nodes: bool = True,
    sample_count: int = 10,
) -> bool:
    """
    Export ontology to HTML report.

    Args:
        graph: TabularGraph to export
        filepath: Path to output HTML file
        title: Report title
        include_metrics: Whether to include graph metrics
        include_sample_nodes: Whether to include sample nodes
        sample_count: Number of sample nodes to include

    Returns:
        True if export successful, False otherwise
    """
    try:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        # Get graph metrics
        metrics = graph.get_metrics() if include_metrics else {}

        # Get sample nodes
        sample_nodes = []
        if include_sample_nodes:
            node_list = list(graph)
            sample_nodes = node_list[:sample_count]

        # Generate HTML
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            background: white;
            border-radius: 8px;
            padding: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #34495e;
            margin-top: 30px;
        }}
        .metadata {{
            background: #f8f9fa;
            border-left: 4px solid #3498db;
            padding: 15px;
            margin: 20px 0;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th, td {{
            padding: 12px 15px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background-color: #3498db;
            color: white;
        }}
        tr:hover {{
            background-color: #f5f5f5;
        }}
        .metric-box {{
            display: inline-block;
            background: #e8f4fc;
            padding: 15px;
            margin: 10px;
            border-radius: 5px;
            min-width: 150px;
            text-align: center;
        }}
        .metric-value {{
            font-size: 24px;
            font-weight: bold;
            color: #2c3e50;
        }}
        .metric-label {{
            font-size: 14px;
            color: #7f8c8d;
            text-transform: uppercase;
        }}
        .timestamp {{
            color: #7f8c8d;
            font-style: italic;
            text-align: right;
            margin-top: 30px;
        }}
        .node-type {{
            display: inline-block;
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 12px;
            font-weight: bold;
            margin-right: 5px;
        }}
        .type-table {{ background: #e8f6f3; color: #16a085; }}
        .type-column {{ background: #e8f8f8; color: #1abc9c; }}
        .type-measure {{ background: #fef9e7; color: #f39c12; }}
        .type-relationship {{ background: #f4ecf7; color: #8e44ad; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{title}</h1>

        <div class="metadata">
            <strong>Graph Name:</strong> {graph.name}<br>
            <strong>Platform:</strong> {graph.platform or "Unknown"}<br>
            <strong>Total Nodes:</strong> {len(graph)}<br>
            <strong>Total Edges:</strong> {len(graph._edges) if hasattr(graph, "_edges") else "N/A"}<br>
            <strong>Created:</strong> {graph.created_at.strftime("%Y-%m-%d %H:%M:%S") if hasattr(graph, "created_at") else "N/A"}<br>
            <strong>Last Updated:</strong> {graph.updated_at.strftime("%Y-%m-%d %H:%M:%S") if hasattr(graph, "updated_at") else "N/A"}
        </div>
"""

        # Add metrics section
        if include_metrics and metrics:
            html_content += """
        <h2>Graph Metrics</h2>
        <div>
"""
            for key, value in metrics.items():
                if isinstance(value, (int, float)):
                    html_content += f"""
            <div class="metric-box">
                <div class="metric-value">{value}</div>
                <div class="metric-label">{key.replace("_", " ").title()}</div>
            </div>
"""
            html_content += """
        </div>
"""

        # Add node type distribution
        if metrics.get("type_counts"):
            html_content += """
        <h2>Node Type Distribution</h2>
        <table>
            <thead>
                <tr>
                    <th>Node Type</th>
                    <th>Count</th>
                    <th>Percentage</th>
                </tr>
            </thead>
            <tbody>
"""
            total_nodes = len(graph)
            for node_type, count in metrics["type_counts"].items():
                percentage = (count / total_nodes * 100) if total_nodes > 0 else 0
                html_content += f"""
                <tr>
                    <td><span class="node-type type-{node_type.split("_")[0] if "_" in node_type else node_type}">{node_type}</span></td>
                    <td>{count}</td>
                    <td>{percentage:.1f}%</td>
                </tr>
"""
            html_content += """
            </tbody>
        </table>
"""

        # Add sample nodes
        if include_sample_nodes and sample_nodes:
            html_content += f"""
        <h2>Sample Nodes ({len(sample_nodes)} of {len(graph)})</h2>
        <table>
            <thead>
                <tr>
                    <th>Type</th>
                    <th>Name</th>
                    <th>Description</th>
                    <th>Dependencies</th>
                </tr>
            </thead>
            <tbody>
"""
            for node in sample_nodes:
                type_class = f"type-{str(node.type).split('_')[0] if '_' in str(node.type) else str(node.type)}"
                html_content += f"""
                <tr>
                    <td><span class="node-type {type_class}">{node.type}</span></td>
                    <td><strong>{node.name}</strong></td>
                    <td>{node.description or ""}</td>
                    <td>{len(node.dependencies)}</td>
                </tr>
"""
            html_content += """
            </tbody>
        </table>
"""

        # Add footer
        html_content += f"""
        <div class="timestamp">
            Report generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        </div>
    </div>
</body>
</html>
"""

        path.write_text(html_content, encoding="utf-8")
        logger.info(f"Exported HTML report: {filepath}")
        return True

    except Exception as e:
        logger.error(f"Failed to export HTML report: {str(e)}")
        return False


def export_to_markdown(
    graph: TabularGraph,
    filepath: str,
    title: str = "Tabular Model Ontology",
    include_toc: bool = True,
    include_metrics: bool = True,
) -> bool:
    """
    Export ontology to Markdown documentation.

    Args:
        graph: TabularGraph to export
        filepath: Path to output Markdown file
        title: Document title
        include_toc: Whether to include table of contents
        include_metrics: Whether to include graph metrics

    Returns:
        True if export successful, False otherwise
    """
    try:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        # Get metrics
        metrics = graph.get_metrics() if include_metrics else {}

        # Generate markdown
        lines = []
        lines.append(f"# {title}")
        lines.append("")
        lines.append(f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        lines.append("")

        # Table of Contents
        if include_toc:
            lines.append("## Table of Contents")
            lines.append("")
            lines.append("- [Overview](#overview)")
            lines.append("- [Graph Metrics](#graph-metrics)")
            lines.append("- [Node Types](#node-types)")
            if metrics.get("type_counts"):
                for node_type in metrics["type_counts"].keys():
                    type_slug = node_type.lower().replace(" ", "-")
                    lines.append(f"  - [{node_type}](#{type_slug})")
            lines.append("")

        # Overview section
        lines.append("## Overview")
        lines.append("")
        lines.append(f"- **Graph Name**: {graph.name}")
        lines.append(f"- **Platform**: {graph.platform or 'Unknown'}")
        lines.append(f"- **Total Nodes**: {len(graph)}")
        if hasattr(graph, "_edges"):
            lines.append(f"- **Total Edges**: {len(graph._edges)}")
        lines.append(
            f"- **Created**: {graph.created_at.strftime('%Y-%m-%d %H:%M:%S') if hasattr(graph, 'created_at') else 'N/A'}"
        )
        lines.append(
            f"- **Last Updated**: {graph.updated_at.strftime('%Y-%m-%d %H:%M:%S') if hasattr(graph, 'updated_at') else 'N/A'}"
        )
        lines.append("")

        # Graph Metrics section
        if include_metrics and metrics:
            lines.append("## Graph Metrics")
            lines.append("")
            lines.append("| Metric | Value |")
            lines.append("|--------|-------|")

            for key, value in metrics.items():
                if isinstance(value, (int, float)):
                    lines.append(f"| {key.replace('_', ' ').title()} | {value} |")
                elif isinstance(value, dict) and key == "type_counts":
                    # Handle type counts separately
                    pass

            lines.append("")

        # Node Types section
        if metrics.get("type_counts"):
            lines.append("## Node Types")
            lines.append("")
            lines.append("| Type | Count | Percentage |")
            lines.append("|------|-------|------------|")

            total_nodes = len(graph)
            for node_type, count in metrics["type_counts"].items():
                percentage = (count / total_nodes * 100) if total_nodes > 0 else 0
                lines.append(f"| {node_type} | {count} | {percentage:.1f}% |")

            lines.append("")

            # Add sections for each node type
            for node_type in metrics["type_counts"].keys():
                type_slug = node_type.lower().replace(" ", "-")
                lines.append(f"### {node_type}")
                lines.append("")

                # Get nodes of this type
                type_nodes = []
                for node in graph:
                    node_type_str = (
                        node.type.value
                        if hasattr(node.type, "value")
                        else str(node.type)
                    )
                    if node_type_str == node_type:
                        type_nodes.append(node)

                if type_nodes:
                    lines.append(f"**Count**: {len(type_nodes)}")
                    lines.append("")
                    lines.append("| Name | Description | Dependencies |")
                    lines.append("|------|-------------|--------------|")

                    for node in type_nodes[:20]:  # Limit to 20 nodes per type
                        desc = node.description or ""
                        if len(desc) > 50:
                            desc = desc[:47] + "..."
                        lines.append(
                            f"| {node.name} | {desc} | {len(node.dependencies)} |"
                        )

                    if len(type_nodes) > 20:
                        lines.append(
                            f"| ... | ... and {len(type_nodes) - 20} more ... | ... |"
                        )

                lines.append("")

        # Write markdown file
        path.write_text("\n".join(lines), encoding="utf-8")
        logger.info(f"Exported markdown documentation: {filepath}")
        return True

    except Exception as e:
        logger.error(f"Failed to export to markdown: {str(e)}")
        return False


def export_validation_results(
    validation_results: Dict[str, Any],
    filepath: str,
    format: str = "json",
) -> bool:
    """
    Export validation results to file.

    Args:
        validation_results: Validation results dictionary
        filepath: Path to output file
        format: Output format ("json", "html", "md")

    Returns:
        True if export successful, False otherwise
    """
    try:
        path = Path(filepath)

        if format.lower() == "json":
            path.write_text(
                json.dumps(validation_results, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        elif format.lower() == "html":
            # Simple HTML report for validation results
            html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Validation Results</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .error {{ color: #d9534f; }}
        .warning {{ color: #f0ad4e; }}
        .info {{ color: #5bc0de; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ padding: 8px; text-align: left; border-bottom: 1px solid #ddd; }}
    </style>
</head>
<body>
    <h1>Validation Results</h1>
    <p>Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>

    <h2>Summary</h2>
    <pre>{json.dumps(validation_results.get("summary", {}), indent=2)}</pre>

    <h2>Issues</h2>
"""

            # Add issues by category
            categories = [
                "syntax_validation",
                "semantic_validation",
                "performance_issues",
                "best_practice_violations",
            ]

            for category in categories:
                issues = validation_results.get(category, [])
                if issues:
                    html += f"<h3>{category.replace('_', ' ').title()}</h3><table>"
                    html += "<tr><th>Node</th><th>Severity</th><th>Message</th><th>Code</th></tr>"

                    for issue_data in issues:
                        issue = issue_data.get("issue", {})
                        html += f"""
                        <tr>
                            <td>{issue_data.get("node", "N/A")}</td>
                            <td class="{issue.get("severity", "info")}">{issue.get("severity", "N/A")}</td>
                            <td>{issue.get("message", "N/A")}</td>
                            <td>{issue.get("code", "N/A")}</td>
                        </tr>
                        """

                    html += "</table>"

            html += "</body></html>"
            path.write_text(html, encoding="utf-8")

        elif format.lower() == "md":
            # Markdown report
            lines = ["# Validation Results", ""]
            lines.append(f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
            lines.append("")

            # Summary
            summary = validation_results.get("summary", {})
            lines.append("## Summary")
            lines.append("")
            for key, value in summary.items():
                lines.append(f"- **{key.replace('_', ' ').title()}**: {value}")
            lines.append("")

            # Issues by category
            categories = [
                "syntax_validation",
                "semantic_validation",
                "performance_issues",
                "best_practice_violations",
            ]

            for category in categories:
                issues = validation_results.get(category, [])
                if issues:
                    lines.append(f"## {category.replace('_', ' ').title()}")
                    lines.append("")
                    lines.append("| Node | Severity | Message | Code |")
                    lines.append("|------|----------|---------|------|")

                    for issue_data in issues:
                        issue = issue_data.get("issue", {})
                        severity = issue.get("severity", "N/A")
                        # Add severity indicator
                        if severity == "error":
                            severity = "❌ Error"
                        elif severity == "warning":
                            severity = "⚠️ Warning"
                        elif severity == "info":
                            severity = "ℹ️ Info"

                        lines.append(
                            f"| {issue_data.get('node', 'N/A')} | {severity} | {issue.get('message', 'N/A')} | `{issue.get('code', 'N/A')}` |"
                        )

                    lines.append("")

            path.write_text("\n".join(lines), encoding="utf-8")

        else:
            logger.error(f"Unsupported validation export format: {format}")
            return False

        logger.info(f"Exported validation results to {format.upper()}: {filepath}")
        return True

    except Exception as e:
        logger.error(f"Failed to export validation results: {str(e)}")
        return False


# Convenience function for batch export
def export_ontology_multiple_formats(
    graph: TabularGraph,
    output_dir: str,
    base_name: Optional[str] = None,
    formats: List[str] = None,
) -> Dict[str, bool]:
    """
    Export ontology to multiple formats simultaneously.

    Args:
        graph: TabularGraph to export
        output_dir: Directory for output files
        base_name: Base name for files (defaults to graph name)
        formats: List of formats to export (default: ['json', 'html', 'md', 'csv_nodes', 'csv_edges'])

    Returns:
        Dictionary mapping format to success status
    """
    if formats is None:
        formats = ["json", "html", "md", "csv_nodes", "csv_edges"]

    base_name = base_name or graph.name
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    results = {}

    for fmt in formats:
        if fmt == "json":
            filepath = output_dir / f"{base_name}.json"
            results["json"] = export_to_json(graph, str(filepath))

        elif fmt == "graphml":
            filepath = output_dir / f"{base_name}.graphml"
            results["graphml"] = export_to_graphml(graph, str(filepath))

        elif fmt == "html":
            filepath = output_dir / f"{base_name}_report.html"
            results["html"] = export_to_html_report(graph, str(filepath))

        elif fmt == "md":
            filepath = output_dir / f"{base_name}.md"
            results["md"] = export_to_markdown(graph, str(filepath))

        elif fmt == "csv_nodes":
            filepath = output_dir / f"{base_name}_nodes.csv"
            results["csv_nodes"] = export_nodes_to_csv(graph, str(filepath))

        elif fmt == "csv_edges":
            filepath = output_dir / f"{base_name}_edges.csv"
            results["csv_edges"] = export_edges_to_csv(graph, str(filepath))

        else:
            logger.warning(f"Unknown export format: {fmt}")
            results[fmt] = False

    # Log summary
    successful = sum(1 for success in results.values() if success)
    total = len(results)
    logger.info(f"Batch export: {successful}/{total} formats successful")

    return results
