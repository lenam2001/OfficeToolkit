# src/ontology/schema/tabular_graph.py
"""
Tabular Graph for Unified Ontology

Graph-based representation of Tabular models with semantic relationships.
Uses NetworkX for graph operations if available, falls back to simple adjacency list.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import datetime
from typing import (
    Any,
    Callable,
    Dict,
    Iterable,
    Iterator,
    List,
    Optional,
    Set,
    Tuple,
    Union,
)

# Lazy import for NetworkX
HAS_NETWORKX = None

def _get_networkx():
    global HAS_NETWORKX
    if HAS_NETWORKX is None:
        try:
            import networkx as nx
            HAS_NETWORKX = nx
        except ImportError:
            HAS_NETWORKX = False
    return HAS_NETWORKX

from .tabular_node import TabularNode, TabularObjectType, TabularPlatform


class TabularGraph:
    """
    Graph representation of a Tabular model ontology.

    This class provides graph operations for analyzing relationships between
    Tabular objects (tables, columns, measures, relationships).
    """

    def __init__(self, name: str = "TabularModel", platform: Optional[str] = None):
        """
        Initialize a new TabularGraph.

        Args:
            name: Graph name/identifier
            platform: Platform (powerbi, excel_powerpivot) if known
        """
        self.name = name
        self.platform = platform
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

        # Node storage: id -> TabularNode
        self._nodes: Dict[str, TabularNode] = {}

        # Edge storage: (source_id, target_id) -> edge_data
        self._edges: Dict[Tuple[str, str], Dict[str, Any]] = {}

        # Adjacency lists for fast traversal
        self._incoming: Dict[str, Set[str]] = defaultdict(set)
        self._outgoing: Dict[str, Set[str]] = defaultdict(set)

        # Use NetworkX if available for advanced graph algorithms
        nx = _get_networkx()
        if nx:
            self._nx_graph = nx.DiGraph(name=name)
        else:
            self._nx_graph = None

    # ===== Basic Graph Operations =====

    def add_node(self, node: TabularNode) -> None:
        """
        Add a node to the graph.

        Args:
            node: TabularNode to add

        Raises:
            ValueError: If node with same ID already exists
        """
        if node.id in self._nodes:
            raise ValueError(f"Node with id {node.id} already exists")

        self._nodes[node.id] = node

        # Initialize adjacency lists
        self._incoming[node.id] = set()
        self._outgoing[node.id] = set()

        # Add to NetworkX graph if available
        if self._nx_graph is not None:
            self._nx_graph.add_node(
                node.id,
                type=node.type.value if hasattr(node.type, "value") else node.type,
                name=node.name,
                platform=node.platform.value
                if hasattr(node.platform, "value")
                else node.platform,
            )

        self.updated_at = datetime.now()

    def remove_node(self, node_id: str) -> bool:
        """
        Remove a node and all connected edges.

        Args:
            node_id: ID of node to remove

        Returns:
            True if node was removed, False if not found
        """
        if node_id not in self._nodes:
            return False

        # Remove all edges connected to this node
        edges_to_remove = []
        for src, tgt in list(self._edges.keys()):
            if src == node_id or tgt == node_id:
                edges_to_remove.append((src, tgt))

        for src, tgt in edges_to_remove:
            self.remove_edge(src, tgt)

        # Remove node
        del self._nodes[node_id]

        # Clean up adjacency lists
        if node_id in self._incoming:
            del self._incoming[node_id]
        if node_id in self._outgoing:
            del self._outgoing[node_id]

        # Remove from all adjacency lists
        for src in self._outgoing:
            self._outgoing[src].discard(node_id)
        for tgt in self._incoming:
            self._incoming[tgt].discard(node_id)

        # Remove from NetworkX graph
        if self._nx_graph is not None and node_id in self._nx_graph:
            self._nx_graph.remove_node(node_id)

        self.updated_at = datetime.now()
        return True

    def add_edge(
        self,
        source_id: str,
        target_id: str,
        relationship_type: str = "depends_on",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Add a directed edge between nodes.

        Args:
            source_id: Source node ID
            target_id: Target node ID
            relationship_type: Type of relationship
            metadata: Optional edge metadata

        Raises:
            ValueError: If source or target node doesn't exist
        """
        if source_id not in self._nodes:
            raise ValueError(f"Source node {source_id} not found")
        if target_id not in self._nodes:
            raise ValueError(f"Target node {target_id} not found")

        edge_key = (source_id, target_id)
        edge_data = {"type": relationship_type, "metadata": metadata or {}}

        self._edges[edge_key] = edge_data

        # Update adjacency lists
        self._outgoing[source_id].add(target_id)
        self._incoming[target_id].add(source_id)

        # Add to NetworkX graph
        if self._nx_graph is not None:
            # Serialize complex types for GraphML compatibility
            nx_edge_data = edge_data.copy()
            if "metadata" in nx_edge_data and isinstance(nx_edge_data["metadata"], (dict, list)):
                try:
                    nx_edge_data["metadata"] = json.dumps(nx_edge_data["metadata"])
                except Exception:
                    nx_edge_data["metadata"] = str(nx_edge_data["metadata"])
            
            self._nx_graph.add_edge(source_id, target_id, **nx_edge_data)

        self.updated_at = datetime.now()

    def remove_edge(self, source_id: str, target_id: str) -> bool:
        """
        Remove an edge between nodes.

        Args:
            source_id: Source node ID
            target_id: Target node ID

        Returns:
            True if edge was removed, False if not found
        """
        edge_key = (source_id, target_id)
        if edge_key not in self._edges:
            return False

        del self._edges[edge_key]

        # Update adjacency lists
        self._outgoing[source_id].discard(target_id)
        self._incoming[target_id].discard(source_id)

        # Remove from NetworkX graph
        if self._nx_graph is not None:
            if self._nx_graph.has_edge(source_id, target_id):
                self._nx_graph.remove_edge(source_id, target_id)

        self.updated_at = datetime.now()
        return True

    # ===== Query Operations =====

    def get_node(self, node_id: str) -> Optional[TabularNode]:
        """Get a node by ID."""
        return self._nodes.get(node_id)

    def get_nodes_by_type(
        self, node_type: Union[str, TabularObjectType]
    ) -> List[TabularNode]:
        """Get all nodes of a specific type."""
        type_str = node_type.value if hasattr(node_type, "value") else node_type
        return [
            node
            for node in self._nodes.values()
            if (node.type.value if hasattr(node.type, "value") else node.type)
            == type_str
        ]

    def get_nodes_by_name(
        self, name_pattern: str, case_sensitive: bool = False
    ) -> List[TabularNode]:
        """
        Get nodes with names matching a pattern.

        Args:
            name_pattern: Pattern to match (supports * wildcard)
            case_sensitive: Whether match is case-sensitive

        Returns:
            List of matching nodes
        """
        import fnmatch

        pattern = name_pattern if case_sensitive else name_pattern.lower()
        matches = []

        for node in self._nodes.values():
            node_name = node.name if case_sensitive else node.name.lower()
            if fnmatch.fnmatch(node_name, pattern):
                matches.append(node)

        return matches

    def get_neighbors(
        self, node_id: str, direction: str = "both"
    ) -> List[Tuple[TabularNode, str]]:
        """
        Get neighboring nodes.

        Args:
            node_id: Node ID
            direction: "incoming", "outgoing", or "both"

        Returns:
            List of (neighbor_node, relationship_type) tuples
        """
        if node_id not in self._nodes:
            return []

        neighbors = []
        if direction in ["incoming", "both"]:
            for source_id in self._incoming[node_id]:
                edge_key = (source_id, node_id)
                rel_type = self._edges.get(edge_key, {}).get("type", "depends_on")
                neighbors.append((self._nodes[source_id], rel_type))

        if direction in ["outgoing", "both"]:
            for target_id in self._outgoing[node_id]:
                edge_key = (node_id, target_id)
                rel_type = self._edges.get(edge_key, {}).get("type", "depends_on")
                neighbors.append((self._nodes[target_id], rel_type))

        return neighbors

    # ===== Graph Analysis =====

    def get_dependencies(self, node_id: str, recursive: bool = True) -> Set[str]:
        """
        Get all nodes that a node depends on (transitive closure).

        Args:
            node_id: Starting node ID
            recursive: Whether to include transitive dependencies

        Returns:
            Set of dependency node IDs
        """
        if node_id not in self._nodes:
            return set()

        if not recursive:
            return self._outgoing[node_id].copy()

        # BFS for transitive dependencies
        visited = set()
        queue = [node_id]

        while queue:
            current = queue.pop(0)
            if current in visited:
                continue
            visited.add(current)

            for neighbor in self._outgoing[current]:
                if neighbor not in visited:
                    queue.append(neighbor)

        visited.remove(node_id)  # Don't include self
        return visited

    def get_dependents(self, node_id: str, recursive: bool = True) -> Set[str]:
        """
        Get all nodes that depend on a node (reverse dependencies).

        Args:
            node_id: Starting node ID
            recursive: Whether to include transitive dependents

        Returns:
            Set of dependent node IDs
        """
        if node_id not in self._nodes:
            return set()

        if not recursive:
            return self._incoming[node_id].copy()

        # BFS for transitive dependents
        visited = set()
        queue = [node_id]

        while queue:
            current = queue.pop(0)
            if current in visited:
                continue
            visited.add(current)

            for neighbor in self._incoming[current]:
                if neighbor not in visited:
                    queue.append(neighbor)

        visited.remove(node_id)  # Don't include self
        return visited

    def detect_cycles(self) -> List[List[str]]:
        """
        Detect cycles in the graph.

        Returns:
            List of cycles, each cycle is a list of node IDs
        """
        if self._nx_graph is not None:
            try:
                nx = _get_networkx()
                if nx:
                    cycles = list(nx.simple_cycles(self._nx_graph))
                    return cycles
            except Exception:
                # Fallback to manual detection
                pass

        # Simple DFS-based cycle detection
        visited = set()
        on_stack = set()
        cycles = []

        def dfs(node_id: str, path: List[str]):
            visited.add(node_id)
            on_stack.add(node_id)

            for neighbor in self._outgoing[node_id]:
                if neighbor not in visited:
                    dfs(neighbor, path + [neighbor])
                elif neighbor in on_stack:
                    # Found a cycle
                    cycle_start = path.index(neighbor)
                    cycles.append(path[cycle_start:] + [neighbor])

            on_stack.remove(node_id)

        for node_id in self._nodes:
            if node_id not in visited:
                dfs(node_id, [node_id])

        return cycles

    def is_connected(self) -> bool:
        """Check if graph is weakly connected (ignoring edge direction)."""
        if not self._nodes:
            return True

        if self._nx_graph is not None:
            try:
                nx = _get_networkx()
                if nx:
                    return nx.is_weakly_connected(self._nx_graph)
            except Exception:
                pass

        # Simple BFS to check connectivity
        start_node = next(iter(self._nodes))
        visited = set()
        queue = [start_node]

        while queue:
            current = queue.pop(0)
            if current in visited:
                continue
            visited.add(current)

            # Add all neighbors (both directions)
            queue.extend(self._outgoing[current])
            queue.extend(self._incoming[current])

        return len(visited) == len(self._nodes)

    # ===== Metrics and Statistics =====

    def get_metrics(self) -> Dict[str, Any]:
        """Get graph metrics and statistics."""
        metrics = {
            "node_count": len(self._nodes),
            "edge_count": len(self._edges),
            "platform": self.platform,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

        # Count by node type
        type_counts = {}
        for node in self._nodes.values():
            type_str = node.type.value if hasattr(node.type, "value") else node.type
            type_counts[type_str] = type_counts.get(type_str, 0) + 1
        metrics["type_counts"] = type_counts

        # Calculate density
        max_edges = len(self._nodes) * (len(self._nodes) - 1)
        if max_edges > 0:
            metrics["density"] = len(self._edges) / max_edges
        else:
            metrics["density"] = 0.0

        # Degree statistics
        in_degrees = {node_id: len(self._incoming[node_id]) for node_id in self._nodes}
        out_degrees = {node_id: len(self._outgoing[node_id]) for node_id in self._nodes}

        if in_degrees:
            metrics["avg_in_degree"] = sum(in_degrees.values()) / len(in_degrees)
            metrics["max_in_degree"] = max(in_degrees.values())
        if out_degrees:
            metrics["avg_out_degree"] = sum(out_degrees.values()) / len(out_degrees)
            metrics["max_out_degree"] = max(out_degrees.values())

        # Cycle detection
        cycles = self.detect_cycles()
        metrics["cycle_count"] = len(cycles)
        metrics["has_cycles"] = len(cycles) > 0

        return metrics

    # ===== Serialization =====

    def to_dict(self) -> Dict[str, Any]:
        """Convert graph to dictionary for serialization."""
        return {
            "name": self.name,
            "platform": self.platform,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "nodes": [node.to_dict() for node in self._nodes.values()],
            "edges": [
                {
                    "source": source,
                    "target": target,
                    **data,
                }
                for (source, target), data in self._edges.items()
            ],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> TabularGraph:
        """Create graph from dictionary."""
        graph = cls(
            name=data.get("name", "TabularModel"),
            platform=data.get("platform"),
        )

        # Parse timestamps
        if "created_at" in data and isinstance(data["created_at"], str):
            graph.created_at = datetime.fromisoformat(data["created_at"])
        if "updated_at" in data and isinstance(data["updated_at"], str):
            graph.updated_at = datetime.fromisoformat(data["updated_at"])

        # Add nodes
        for node_data in data.get("nodes", []):
            node = TabularNode.from_dict(node_data)
            graph.add_node(node)

        # Add edges
        for edge_data in data.get("edges", []):
            source = edge_data["source"]
            target = edge_data["target"]
            relationship_type = edge_data.get("type", "depends_on")
            metadata = edge_data.get("metadata", {})
            graph.add_edge(source, target, relationship_type, metadata)

        return graph

    def to_json(self, indent: Optional[int] = 2) -> str:
        """Convert graph to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    @classmethod
    def from_json(cls, json_str: str) -> TabularGraph:
        """Create graph from JSON string."""
        data = json.loads(json_str)
        return cls.from_dict(data)

    # ===== Export/Import =====

    def export_to_graphml(self, filepath: str) -> bool:
        """
        Export graph to GraphML format.

        Args:
            filepath: Path to save GraphML file

        Returns:
            True if successful, False otherwise
        """
        nx = _get_networkx()
        if self._nx_graph is None or not nx:
            return False

        try:
            nx.write_graphml(self._nx_graph, filepath)
            return True
        except Exception:
            return False

    @classmethod
    def import_from_graphml(cls, filepath: str) -> Optional[TabularGraph]:
        """
        Import graph from GraphML format.

        Args:
            filepath: Path to GraphML file

        Returns:
            TabularGraph instance or None if failed
        """
        nx = _get_networkx()
        if not nx:
            return None

        try:
            nx_graph = nx.read_graphml(filepath)
            graph = cls(name=nx_graph.graph.get("name", "ImportedGraph"))

            # Add nodes
            for node_id, node_data in nx_graph.nodes(data=True):
                # Try to reconstruct TabularNode from GraphML attributes
                node = TabularNode.create(
                    type=node_data.get("type", "unknown"),
                    name=node_data.get("name", node_id),
                    platform=node_data.get("platform", "unknown"),
                    location="imported",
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

            return graph
        except Exception:
            return None

    # ===== Iterator Support =====

    def __len__(self) -> int:
        """Number of nodes in the graph."""
        return len(self._nodes)

    def __iter__(self) -> Iterator[TabularNode]:
        """Iterate over nodes."""
        return iter(self._nodes.values())

    def __contains__(self, node_id: str) -> bool:
        """Check if node exists in graph."""
        return node_id in self._nodes

    def __repr__(self) -> str:
        """String representation."""
        return f"TabularGraph(name={self.name!r}, nodes={len(self._nodes)}, edges={len(self._edges)})"
