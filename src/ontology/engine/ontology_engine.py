# src/ontology/engine/ontology_engine.py
"""
Ontology Engine for Unified Tabular Model Understanding

Main orchestrator class that provides unified interface for:
1. Connecting to Tabular models (Power BI, Excel Power Pivot)
2. Building semantic ontology graphs
3. Performing semantic search and analysis
4. Managing dependency and lineage analysis
5. Exporting/importing ontology representations
"""

from __future__ import annotations

import json
import logging
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Optional

from ..adapters import (
    TabularAdapter,
    TabularPlatform,
    create_adapter,
)
from ..parser import DaxParserService, DaxValidator, get_dax_parser_service
from ..schema import (
    TabularGraph,
    TabularNode,
    TabularObjectType,
    create_standard_node_id,
)


class OntologyEngineState(str, Enum):
    """State of the ontology engine."""

    INITIALIZED = "initialized"
    CONNECTED = "connected"
    ONTOLOGY_BUILT = "ontology_built"
    ERROR = "error"


class OntologyEngine:
    """
    Main orchestrator for Tabular model ontology operations.

    This class provides a unified interface for semantic understanding
    of Power BI and Excel Power Pivot models, including:
    - Connection management
    - Ontology graph construction
    - Semantic search and analysis
    - Dependency and lineage analysis
    - Validation and quality checks
    """

    def __init__(
        self,
        name: str = "TabularOntologyEngine",
        cache_enabled: bool = True,
        log_level: str = "INFO",
    ) -> None:
        """
        Initialize the ontology engine.

        Args:
            name: Engine name for identification
            cache_enabled: Whether to enable caching of parsed results
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        """
        self.name = name
        self.cache_enabled = cache_enabled
        self.state = OntologyEngineState.INITIALIZED
        self.created_at = datetime.now()

        # Setup logging
        self.logger: logging.Logger = logging.getLogger(f"ontology_engine.{name}")
        self.logger.setLevel(getattr(logging, log_level.upper()))

        # Core components
        self.adapter: Optional[TabularAdapter] = None
        self.graph: Optional[TabularGraph] = None
        self.parser_service: DaxParserService = get_dax_parser_service()
        self.validator: DaxValidator = DaxValidator(self.parser_service)

        # Caches
        self._node_cache: dict[str, TabularNode] = {}
        self._dependency_cache: dict[str, set[str]] = {}
        self._search_cache: dict[str, list[TabularNode]] = {}
        self._metadata_cache: Optional[dict[str, Any]] = None

        # Statistics
        self.stats: dict[str, Any] = {
            "connections_made": 0,
            "queries_executed": 0,
            "nodes_processed": 0,
            "errors_encountered": 0,
            "last_operation": None,
        }

        self.logger.info(f"OntologyEngine '{name}' initialized")

    # ===== Connection Management =====

    def connect(
        self,
        platform: str | TabularPlatform,
        connection_info: str | dict[str, Any],
        adapter_name: Optional[str] = None,
        **kwargs: Any,
    ) -> bool:
        """
        Connect to a Tabular model.

        Args:
            platform: Platform type (powerbi, excel_powerpivot)
            connection_info: Connection string or configuration dict
            adapter_name: Optional name for the adapter
            **kwargs: Additional adapter parameters

        Returns:
            True if connection successful, False otherwise

        Raises:
            ValueError: If platform is not supported
            ConnectionError: If connection fails
        """
        try:
            self.logger.info(f"Connecting to {platform} model...")

            # Create adapter
            self.adapter = create_adapter(platform, connection_info, **kwargs)
            if adapter_name:
                self.adapter.name = adapter_name

            # Test connection
            test_result = (
                self.adapter.test_connection()
                if hasattr(self.adapter, "test_connection")
                else True
            )

            success = True
            error_message = ""
            if isinstance(test_result, (tuple, list)):
                success = bool(test_result[0]) if len(test_result) > 0 else True
                if len(test_result) > 1 and test_result[1]:
                    error_message = str(test_result[1])
            elif isinstance(test_result, bool):
                success = test_result

            if not success:
                self.logger.error(f"Connection test failed: {error_message}")
                self.state = OntologyEngineState.ERROR
                return False

            if hasattr(self.adapter, "connect"):
                connect_success = self.adapter.connect()
                if not connect_success:
                    self.logger.error("Adapter connect() failed after test_connection()")
                    self.state = OntologyEngineState.ERROR
                    return False

            # Update state
            self.state = OntologyEngineState.CONNECTED
            self.stats["connections_made"] += 1
            self.stats["last_operation"] = "connect"

            self.logger.info(f"Connected to {platform} model successfully")
            return True

        except Exception as e:
            self.logger.error(f"Connection failed: {str(e)}")
            self.state = OntologyEngineState.ERROR
            self.stats["errors_encountered"] += 1
            return False

    def disconnect(self) -> bool:
        """
        Disconnect from the current model.

        Returns:
            True if disconnection successful, False otherwise
        """
        if not self.adapter:
            self.logger.warning("No adapter to disconnect from")
            return True

        try:
            success = self.adapter.disconnect()
            if success:
                self.state = OntologyEngineState.INITIALIZED
                self.logger.info("Disconnected from model")
            else:
                self.logger.warning("Disconnection returned False")
            return success

        except Exception as e:
            self.logger.error(f"Disconnection error: {str(e)}")
            return False

    def reconnect(self) -> bool:
        """
        Reconnect to the current model.

        Returns:
            True if reconnection successful, False otherwise
        """
        if not self.adapter:
            self.logger.error("No adapter to reconnect")
            return False

        try:
            self.disconnect()
            return self.adapter.connect(force_reconnect=True)
        except Exception as e:
            self.logger.error(f"Reconnection failed: {str(e)}")
            return False

    def is_connected(self) -> bool:
        """Check if engine is connected to a model."""
        return (
            self.state == OntologyEngineState.CONNECTED
            and self.adapter is not None
            and self.adapter.is_connected()
        )

    # ===== Ontology Construction =====

    def build_ontology(self, refresh: bool = False) -> TabularGraph:
        """
        Build ontology graph from the connected model.

        Args:
            refresh: Whether to refresh metadata from source

        Returns:
            TabularGraph instance

        Raises:
            ConnectionError: If not connected to a model
            MetadataError: If metadata extraction fails
        """
        if not self.is_connected():
            raise ConnectionError("Not connected to any model")

        assert self.adapter is not None, "Adapter should be available when connected"

        try:
            self.logger.info("Building ontology graph...")

            # Get metadata and nodes from adapter
            metadata = self.adapter.get_metadata(refresh=refresh)
            nodes = self.adapter.get_nodes(refresh=refresh)

            # Create graph
            platform = (
                self.adapter.platform.value
                if hasattr(self.adapter.platform, "value")
                else self.adapter.platform
            )
            graph_name = f"{platform}_ontology"
            self.graph = TabularGraph(name=graph_name, platform=platform)

            # Add nodes to graph
            for node in nodes.values():
                self.graph.add_node(node)

            # Build dependency edges from DAX expressions
            self._build_dax_dependencies()

            # Build relationship edges from metadata
            self._build_relationship_edges(metadata)

            # Update state and stats
            self.state = OntologyEngineState.ONTOLOGY_BUILT
            self._node_cache = nodes
            self.stats["nodes_processed"] = len(nodes)
            self.stats["last_operation"] = "build_ontology"

            self.logger.info(f"Ontology built with {len(nodes)} nodes")
            return self.graph

        except Exception as e:
            self.logger.error(f"Ontology construction failed: {str(e)}")
            self.state = OntologyEngineState.ERROR
            self.stats["errors_encountered"] += 1
            raise

    def _build_dax_dependencies(self) -> None:
        """Extract and build dependencies from DAX expressions."""
        if not self.graph:
            return

        measure_nodes = self.graph.get_nodes_by_type(TabularObjectType.MEASURE)
        calculated_column_nodes = self.graph.get_nodes_by_type(
            TabularObjectType.CALCULATED_COLUMN
        )

        all_calc_nodes = measure_nodes + calculated_column_nodes

        for node in all_calc_nodes:
            if not node.dax_expression:
                continue

            try:
                # Parse DAX expression to extract dependencies
                # This set contains strings like "Sales[Amount]", "Total Sales", "Date"
                dependencies = self.parser_service.extract_dependencies(
                    node.dax_expression
                )

                # Add edges for each dependency
                for dep_str in dependencies:
                    # Resolve string dependency to actual graph node
                    dep_node = self._resolve_dependency(dep_str, node)
                    
                    if dep_node and dep_node.id != node.id:  # Avoid self-references
                         self.graph.add_edge(
                            source_id=node.id,
                            target_id=dep_node.id,
                            relationship_type="depends_on",
                            metadata={
                                "source": "dax_expression",
                                "expression": node.dax_expression,
                                "raw_dependency": dep_str
                            },
                        )

            except Exception as e:
                self.logger.warning(
                    f"Failed to parse dependencies for {node.id}: {str(e)}"
                )

    def _resolve_dependency(self, dep_str: str, context_node: TabularNode) -> Optional[TabularNode]:
        """
        Resolve a raw DAX dependency string to a graph node.
        
        Args:
            dep_str: Dependency string from parser (e.g., "Sales[Amount]", "Total Sales")
            context_node: The node containing the DAX expression (for context)
            
        Returns:
            Matching TabularNode or None
        """
        if not self.graph:
            return None

        # 1. Handle Fully Qualified Column: 'Table'[Column] or Table[Column]
        if "[" in dep_str and not dep_str.startswith("["):
            parts = dep_str.split("[")
            if len(parts) >= 2:
                table_name = parts[0].strip("'")
                col_name = parts[1].strip("]")
                
                # Search for column in specific table
                # We can construct the likely ID for O(1) lookup if platform naming is consistent
                # But safer to search by metadata first
                candidates = self.graph.get_nodes_by_name(col_name, case_sensitive=False)
                for cand in candidates:
                    # Check if candidate belongs to the table
                    # Columns usually have 'table_name' in metadata
                    cand_table = cand.metadata.get("table_name", "")
                    if cand_table.lower() == table_name.lower():
                        return cand
                        
        # 2. Handle Measure or Local Column: [Name]
        elif dep_str.startswith("[") and dep_str.endswith("]"):
            name = dep_str[1:-1]
            
            # Priority A: Check for Measure with this name
            measures = self.graph.get_nodes_by_type(TabularObjectType.MEASURE)
            for m in measures:
                if m.name.lower() == name.lower():
                    return m
                    
            # Priority B: Check for Column in current context table
            # If context_node is in a table, check that table for this column
            context_table = context_node.metadata.get("table_name")
            if context_table:
                candidates = self.graph.get_nodes_by_name(name, case_sensitive=False)
                for cand in candidates:
                    if cand.type in [TabularObjectType.COLUMN, TabularObjectType.CALCULATED_COLUMN]:
                        cand_table = cand.metadata.get("table_name", "")
                        if cand_table.lower() == context_table.lower():
                            return cand

        # 3. Handle Table Reference: 'Table'
        elif not "[" in dep_str: # Likely a table name or unquoted something
             table_name = dep_str.strip("'")
             # Try finding table node
             tables = self.graph.get_nodes_by_type(TabularObjectType.TABLE)
             for t in tables:
                 if t.name.lower() == table_name.lower():
                     return t

        return None

    def _build_relationship_edges(self, metadata: dict[str, Any]) -> None:
        """Build edges from relationship metadata."""
        if not self.graph:
            return

        # Adapter should be available when this method is called
        if self.adapter is None:
            self.logger.warning("Adapter is None, skipping relationship edges")
            return
        adapter = self.adapter

        relationships = metadata.get("relationships", [])
        for rel in relationships:
            try:
                from_table = rel.get("FROM_TABLE")
                from_column = rel.get("FROM_COLUMN")
                to_table = rel.get("TO_TABLE")
                to_column = rel.get("TO_COLUMN")

                if not all([from_table, from_column, to_table, to_column]):
                    continue

                # Create node IDs based on our naming convention
                from_node_id = create_standard_node_id(
                    adapter.platform,
                    TabularObjectType.COLUMN,
                    f"{from_table}.{from_column}",
                )
                to_node_id = create_standard_node_id(
                    adapter.platform,
                    TabularObjectType.COLUMN,
                    f"{to_table}.{to_column}",
                )

                # Add edge if both nodes exist
                if from_node_id in self.graph and to_node_id in self.graph:
                    self.graph.add_edge(
                        source_id=from_node_id,
                        target_id=to_node_id,
                        relationship_type="relationship",
                        metadata=rel,
                    )

            except Exception as e:
                self.logger.warning(f"Failed to process relationship: {str(e)}")

    # ===== Query and Search Operations =====

    def semantic_search(
        self,
        query: str,
        search_types: Optional[list[TabularObjectType]] = None,
        limit: int = 20,
        use_cache: bool = True,
    ) -> list[TabularNode]:
        """
        Perform semantic search on the ontology.

        Args:
            query: Search query string
            search_types: Optional list of node types to search
            limit: Maximum number of results
            use_cache: Whether to use search cache

        Returns:
            List of matching TabularNode objects

        Raises:
            ValueError: If ontology is not built
        """
        if not self.graph:
            raise ValueError("Ontology not built. Call build_ontology() first.")

        # Check cache
        cache_key = f"{query}:{search_types}:{limit}"
        if use_cache and cache_key in self._search_cache:
            return self._search_cache[cache_key][:limit]

        results = []

        # Simple implementation - can be enhanced with vector search
        for node in self.graph:
            # Filter by type if specified
            if search_types and node.type not in search_types:
                continue

            # Simple text matching
            query_lower = query.lower()
            node_name_lower = node.name.lower()

            # Check for matches in name, description, or metadata
            matches = []

            # Name match
            if query_lower in node_name_lower:
                matches.append(("name", 1.0))

            # Description match
            if node.description and query_lower in node.description.lower():
                matches.append(("description", 0.8))

            # Table name match (for columns)
            if node.type in [
                TabularObjectType.COLUMN,
                TabularObjectType.CALCULATED_COLUMN,
            ]:
                table_name = node.metadata.get("table_name", "")
                if table_name and query_lower in table_name.lower():
                    matches.append(("table", 0.6))

            # If any matches found, calculate score
            if matches:
                # Simple scoring based on match type and count
                score = sum(weight for _, weight in matches) / len(matches)
                results.append((node, score))

        # Sort by score
        results.sort(key=lambda x: x[1], reverse=True)
        nodes = [node for node, _ in results[:limit]]

        # Update cache
        if use_cache:
            self._search_cache[cache_key] = nodes

        self.stats["last_operation"] = "semantic_search"
        return nodes

    def get_lineage(
        self, node_id: str, direction: str = "both", max_depth: int = 10
    ) -> dict[str, Any]:
        """
        Get dependency lineage for a node.

        Args:
            node_id: Node ID to get lineage for
            direction: "up" (dependencies), "down" (dependents), or "both"
            max_depth: Maximum depth to traverse

        Returns:
            Dictionary with lineage information

        Raises:
            ValueError: If node not found or ontology not built
        """
        if not self.graph:
            raise ValueError("Ontology not built. Call build_ontology() first.")

        node = self.graph.get_node(node_id)
        if not node:
            raise ValueError(f"Node {node_id} not found")

        result = {
            "node": node.to_dict(),
            "direction": direction,
            "max_depth": max_depth,
            "dependencies": [],
            "dependents": [],
        }

        if direction in ["up", "both"]:
            dependencies = self.graph.get_dependencies(node_id, recursive=True)
            result["dependencies"] = []
            for dep_id in dependencies:
                dep_node = self.graph.get_node(dep_id)
                if dep_node:
                    result["dependencies"].append(dep_node.to_dict())

        if direction in ["down", "both"]:
            dependents = self.graph.get_dependents(node_id, recursive=True)
            result["dependents"] = []
            for dep_id in dependents:
                dep_node = self.graph.get_node(dep_id)
                if dep_node:
                    result["dependents"].append(dep_node.to_dict())

        self.stats["last_operation"] = "get_lineage"
        return result

    def find_impact(self, node_id: str) -> dict[str, Any]:
        """
        Find impact of changing or removing a node.

        Args:
            node_id: Node ID to analyze

        Returns:
            Dictionary with impact analysis
        """
        if not self.graph:
            raise ValueError("Ontology not built. Call build_ontology() first.")

        lineage = self.get_lineage(node_id, direction="down")
        node = self.graph.get_node(node_id)
        if not node:
            raise ValueError(f"Node {node_id} not found")

        # Initialize impact dictionary with proper types
        dependents_by_type: dict[str, int] = {}
        breaking_changes: list[str] = []

        # Analyze dependents by type
        dependents = self.graph.get_dependents(node_id, recursive=True)
        for dep_id in dependents:
            dep_node = self.graph.get_node(dep_id)
            if dep_node:
                type_str = (
                    dep_node.type.value
                    if hasattr(dep_node.type, "value")
                    else str(dep_node.type)
                )
                dependents_by_type[type_str] = dependents_by_type.get(type_str, 0) + 1

        # Check for breaking changes
        if node.type == TabularObjectType.TABLE:
            breaking_changes.append(
                "Dropping table will break all related columns and measures"
            )
        elif node.type == TabularObjectType.COLUMN:
            breaking_changes.append("Changing column may break dependent calculations")

        impact = {
            "node": node.to_dict(),
            "direct_dependents": len(lineage.get("dependents", [])),
            "all_dependents": len(dependents),
            "dependents_by_type": dependents_by_type,
            "breaking_changes": breaking_changes,
        }

        self.stats["last_operation"] = "find_impact"
        return impact

    # ===== Validation and Analysis =====

    def validate_model(self) -> dict[str, Any]:
        """
        Perform comprehensive validation of the model.

        Returns:
            Dictionary with validation results
        """
        if not self.graph:
            raise ValueError("Ontology not built. Call build_ontology() first.")

        validation_results: dict[str, Any] = {
            "summary": {
                "total_nodes": len(self.graph),
                "errors": 0,
                "warnings": 0,
                "suggestions": 0,
            },
            "syntax_validation": [],
            "semantic_validation": [],
            "performance_issues": [],
            "best_practice_violations": [],
        }

        # Validate all measures and calculated columns
        calc_nodes = self.graph.get_nodes_by_type(
            TabularObjectType.MEASURE
        ) + self.graph.get_nodes_by_type(TabularObjectType.CALCULATED_COLUMN)

        for node in calc_nodes:
            if node.dax_expression:
                try:
                    if node.type == TabularObjectType.MEASURE:
                        table_name = node.metadata.get("table_name")
                        result = self.validator.validate_measure(
                            node.name, node.dax_expression, table_name
                        )
                    else:
                        table_name = node.metadata.get("table_name", "")
                        result = self.validator.validate_calculated_column(
                            node.name, node.dax_expression, table_name
                        )

                    # Aggregate results
                    summary: dict[str, int] = validation_results["summary"]
                    syntax_validation: list[dict[str, Any]] = validation_results[
                        "syntax_validation"
                    ]
                    semantic_validation: list[dict[str, Any]] = validation_results[
                        "semantic_validation"
                    ]
                    performance_issues: list[dict[str, Any]] = validation_results[
                        "performance_issues"
                    ]
                    best_practice_violations: list[dict[str, Any]] = validation_results[
                        "best_practice_violations"
                    ]

                    for issue in result.issues:
                        category = issue.category.value
                        if category == "syntax":
                            syntax_validation.append(
                                {
                                    "node": node.id,
                                    "issue": issue.to_dict(),
                                }
                            )
                        elif category == "semantic":
                            semantic_validation.append(
                                {
                                    "node": node.id,
                                    "issue": issue.to_dict(),
                                }
                            )
                        elif category == "performance":
                            performance_issues.append(
                                {
                                    "node": node.id,
                                    "issue": issue.to_dict(),
                                }
                            )
                        elif category == "best_practice":
                            best_practice_violations.append(
                                {
                                    "node": node.id,
                                    "issue": issue.to_dict(),
                                }
                            )

                        # Update summary counts
                        if issue.severity.value == "error":
                            summary["errors"] += 1
                        elif issue.severity.value == "warning":
                            summary["warnings"] += 1
                        elif issue.severity.value == "suggestion":
                            summary["suggestions"] += 1

                except Exception as e:
                    self.logger.warning(f"Validation failed for {node.id}: {str(e)}")

        # Check for circular dependencies
        cycles = self.graph.detect_cycles()
        if cycles:
            semantic_validation: list[dict[str, Any]] = validation_results[
                "semantic_validation"
            ]
            summary: dict[str, int] = validation_results["summary"]

            for cycle in cycles:
                semantic_validation.append(
                    {
                        "node": "graph",
                        "issue": {
                            "severity": "error",
                            "category": "semantic",
                            "message": f"Circular dependency detected: {cycle}",
                            "code": "CIRCULAR_DEPENDENCY",
                        },
                    }
                )
            summary["errors"] += len(cycles)

        self.stats["last_operation"] = "validate_model"
        return validation_results

    def get_model_metrics(self) -> dict[str, Any]:
        """
        Get comprehensive metrics about the model.

        Returns:
            Dictionary with model metrics
        """
        if not self.graph:
            raise ValueError("Ontology not built. Call build_ontology() first.")

        metrics = self.graph.get_metrics()

        # Add additional metrics
        calc_nodes = self.graph.get_nodes_by_type(
            TabularObjectType.MEASURE
        ) + self.graph.get_nodes_by_type(TabularObjectType.CALCULATED_COLUMN)

        metrics["calculation_metrics"] = {
            "total_calculations": len(calc_nodes),
            "measures": len(self.graph.get_nodes_by_type(TabularObjectType.MEASURE)),
            "calculated_columns": len(
                self.graph.get_nodes_by_type(TabularObjectType.CALCULATED_COLUMN)
            ),
            "average_dax_length": (
                sum(
                    len(node.dax_expression or "")
                    for node in calc_nodes
                    if node.dax_expression
                )
                / max(1, len(calc_nodes))
            ),
        }

        self.stats["last_operation"] = "get_model_metrics"
        return metrics

    # ===== Export and Import =====

    def export_ontology(self, filepath: str, format: str = "json") -> bool:
        """
        Export ontology to file.

        Args:
            filepath: Path to export file
            format: Export format ("json" or "graphml")

        Returns:
            True if export successful, False otherwise
        """
        if not self.graph:
            self.logger.error("No ontology to export")
            return False

        try:
            path = Path(filepath)

            if format.lower() == "json":
                export_data = {
                    "engine_name": self.name,
                    "exported_at": datetime.now().isoformat(),
                    "state": self.state.value,
                    "graph": self.graph.to_dict(),
                    "stats": self.stats,
                }
                path.write_text(json.dumps(export_data, indent=2), encoding="utf-8")
                self.logger.info(f"Ontology exported to JSON: {filepath}")

            elif format.lower() == "graphml":
                success = self.graph.export_to_graphml(filepath)
                if success:
                    self.logger.info(f"Ontology exported to GraphML: {filepath}")
                else:
                    self.logger.error("GraphML export failed")
                    return False

            else:
                self.logger.error(f"Unsupported export format: {format}")
                return False

            self.stats["last_operation"] = "export_ontology"
            return True

        except Exception as e:
            self.logger.error(f"Export failed: {str(e)}")
            return False

    def import_ontology(self, filepath: str, format: str = "json") -> bool:
        """
        Import ontology from file.

        Args:
            filepath: Path to import file
            format: Import format ("json" or "graphml")

        Returns:
            True if import successful, False otherwise
        """
        try:
            if format.lower() == "json":
                import_data = json.loads(Path(filepath).read_text(encoding="utf-8"))
                self.graph = TabularGraph.from_dict(import_data.get("graph", {}))
                self.state = OntologyEngineState.ONTOLOGY_BUILT
                self.logger.info(f"Ontology imported from JSON: {filepath}")

            elif format.lower() == "graphml":
                self.graph = TabularGraph.import_from_graphml(filepath)
                if self.graph:
                    self.state = OntologyEngineState.ONTOLOGY_BUILT
                    self.logger.info(f"Ontology imported from GraphML: {filepath}")
                else:
                    self.logger.error("GraphML import failed")
                    return False

            else:
                self.logger.error(f"Unsupported import format: {format}")
                return False

            # Rebuild node cache
            if self.graph:
                self._node_cache = {node.id: node for node in self.graph}

            self.stats["last_operation"] = "import_ontology"
            return True

        except Exception as e:
            self.logger.error(f"Import failed: {str(e)}")
            return False

    # ===== Utility Methods =====

    def get_engine_info(self) -> dict[str, Any]:
        """Get information about the engine state."""
        return {
            "name": self.name,
            "state": self.state.value,
            "created_at": self.created_at.isoformat(),
            "adapter": self.adapter.get_model_info() if self.adapter else None,
            "graph_stats": self.graph.get_metrics() if self.graph else None,
            "cache_stats": {
                "node_cache_size": len(self._node_cache),
                "dependency_cache_size": len(self._dependency_cache),
                "search_cache_size": len(self._search_cache),
            },
            "operation_stats": self.stats,
        }

    def clear_cache(self) -> None:
        """Clear all caches."""
        self._node_cache.clear()
        self._dependency_cache.clear()
        self._search_cache.clear()
        self._metadata_cache = None
        self.logger.info("All caches cleared")

    def reset(self) -> None:
        """Reset engine to initial state."""
        self.disconnect()
        self.graph = None
        self.state = OntologyEngineState.INITIALIZED
        self.clear_cache()
        self.logger.info("Engine reset to initial state")

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Context manager exit."""
        self.disconnect()

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"OntologyEngine(name={self.name}, state={self.state.value}, "
            f"nodes={len(self.graph) if self.graph else 0})"
        )


# Factory function for easy creation
def create_ontology_engine(
    name: str = "default",
    cache_enabled: bool = True,
    log_level: str = "INFO",
) -> OntologyEngine:
    """
    Create a new OntologyEngine instance.

    Args:
        name: Engine name
        cache_enabled: Whether to enable caching
        log_level: Logging level

    Returns:
        OntologyEngine instance
    """
    return OntologyEngine(name=name, cache_enabled=cache_enabled, log_level=log_level)
