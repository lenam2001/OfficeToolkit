# src/ontology/engine/semantic_search.py
"""
Semantic Search Engine for Tabular Model Ontology

Provides advanced semantic search capabilities for Tabular models including:
1. Text-based search with multiple algorithms (exact, fuzzy, regex)
2. Vector search capabilities (when embeddings available)
3. Semantic similarity matching
4. Search result ranking and filtering
5. Caching for performance optimization
"""

from __future__ import annotations

import json
import logging
import re
import time
from abc import ABC, abstractmethod
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Tuple, Union
from uuid import uuid4

# Try to import optional dependencies
try:
    import numpy as np

    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False

from ..schema.tabular_node import TabularNode, TabularObjectType, TabularPlatform


class SearchAlgorithm(str, Enum):
    """Search algorithm types."""

    EXACT_MATCH = "exact_match"
    FUZZY_MATCH = "fuzzy_match"
    REGEX = "regex"
    TFIDF_VECTOR = "tfidf_vector"
    SEMANTIC_SIMILARITY = "semantic_similarity"
    HYBRID = "hybrid"


class SearchScope(str, Enum):
    """Search scope definitions."""

    ALL = "all"
    NAME_ONLY = "name_only"
    DESCRIPTION_ONLY = "description_only"
    METADATA_ONLY = "metadata_only"
    DAX_EXPRESSION = "dax_expression"
    COMBINED = "combined"


@dataclass
class SearchResult:
    """Represents a single search result."""

    node: TabularNode
    score: float
    algorithm: SearchAlgorithm
    matches: List[Dict[str, Any]] = field(default_factory=list)
    explanation: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary."""
        return {
            "node": self.node.to_dict(),
            "score": self.score,
            "algorithm": self.algorithm.value,
            "matches": self.matches,
            "explanation": self.explanation,
        }

    def __lt__(self, other: SearchResult) -> bool:
        """Comparison for sorting (higher score comes first)."""
        return self.score > other.score  # Reverse for descending sort


@dataclass
class SearchConfig:
    """Configuration for search operations."""

    algorithm: SearchAlgorithm = SearchAlgorithm.HYBRID
    scope: SearchScope = SearchScope.COMBINED
    threshold: float = 0.1
    max_results: int = 50
    case_sensitive: bool = False
    include_hidden: bool = False
    node_types: Optional[List[TabularObjectType]] = None
    use_cache: bool = True
    fuzzy_threshold: float = 0.7  # For fuzzy matching
    enable_explanations: bool = True

    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary."""
        return {
            "algorithm": self.algorithm.value,
            "scope": self.scope.value,
            "threshold": self.threshold,
            "max_results": self.max_results,
            "case_sensitive": self.case_sensitive,
            "include_hidden": self.include_hidden,
            "node_types": [t.value for t in self.node_types]
            if self.node_types
            else None,
            "use_cache": self.use_cache,
            "fuzzy_threshold": self.fuzzy_threshold,
            "enable_explanations": self.enable_explanations,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> SearchConfig:
        """Create config from dictionary."""
        config = cls()

        if "algorithm" in data:
            config.algorithm = SearchAlgorithm(data["algorithm"])
        if "scope" in data:
            config.scope = SearchScope(data["scope"])
        if "threshold" in data:
            config.threshold = float(data["threshold"])
        if "max_results" in data:
            config.max_results = int(data["max_results"])
        if "case_sensitive" in data:
            config.case_sensitive = bool(data["case_sensitive"])
        if "include_hidden" in data:
            config.include_hidden = bool(data["include_hidden"])
        if "node_types" in data:
            config.node_types = [TabularObjectType(t) for t in data["node_types"]]
        if "use_cache" in data:
            config.use_cache = bool(data["use_cache"])
        if "fuzzy_threshold" in data:
            config.fuzzy_threshold = float(data["fuzzy_threshold"])
        if "enable_explanations" in data:
            config.enable_explanations = bool(data["enable_explanations"])

        return config


class BaseSearchAlgorithm(ABC):
    """Abstract base class for search algorithms."""

    @abstractmethod
    def search(
        self,
        query: str,
        nodes: List[TabularNode],
        config: SearchConfig,
    ) -> List[SearchResult]:
        """Search nodes with the given query."""
        pass

    @abstractmethod
    def get_algorithm_name(self) -> str:
        """Get algorithm name."""
        pass


class ExactMatchAlgorithm(BaseSearchAlgorithm):
    """Exact string matching algorithm."""

    def search(
        self,
        query: str,
        nodes: List[TabularNode],
        config: SearchConfig,
    ) -> List[SearchResult]:
        """Perform exact match search."""
        results = []
        query_lower = query if config.case_sensitive else query.lower()

        for node in nodes:
            score = 0.0
            matches = []

            # Check name
            node_name = node.name if config.case_sensitive else node.name.lower()
            if query_lower in node_name:
                score += 0.6
                matches.append(
                    {
                        "field": "name",
                        "value": node.name,
                        "match_type": "contains",
                    }
                )

            # Check description
            if node.description and config.scope in [
                SearchScope.ALL,
                SearchScope.DESCRIPTION_ONLY,
                SearchScope.COMBINED,
            ]:
                desc = (
                    node.description
                    if config.case_sensitive
                    else node.description.lower()
                )
                if query_lower in desc:
                    score += 0.3
                    matches.append(
                        {
                            "field": "description",
                            "value": node.description[:100] + "..."
                            if len(node.description) > 100
                            else node.description,
                            "match_type": "contains",
                        }
                    )

            # Check metadata (simple fields only)
            if config.scope in [
                SearchScope.ALL,
                SearchScope.METADATA_ONLY,
                SearchScope.COMBINED,
            ]:
                for key, value in node.metadata.items():
                    if isinstance(value, str):
                        val = value if config.case_sensitive else value.lower()
                        if query_lower in val:
                            score += 0.1
                            matches.append(
                                {
                                    "field": f"metadata.{key}",
                                    "value": value[:100] + "..."
                                    if len(value) > 100
                                    else value,
                                    "match_type": "contains",
                                }
                            )

            if score >= config.threshold:
                explanation = (
                    f"Exact match found in {len(matches)} field(s)"
                    if config.enable_explanations
                    else None
                )
                results.append(
                    SearchResult(
                        node=node,
                        score=score,
                        algorithm=SearchAlgorithm.EXACT_MATCH,
                        matches=matches,
                        explanation=explanation,
                    )
                )

        return sorted(results)

    def get_algorithm_name(self) -> str:
        return "Exact Match"


class FuzzyMatchAlgorithm(BaseSearchAlgorithm):
    """Fuzzy string matching algorithm."""

    def _fuzzy_ratio(self, s1: str, s2: str) -> float:
        """Calculate fuzzy match ratio (simplified)."""
        if not s1 or not s2:
            return 0.0

        # Simple implementation - can be replaced with python-Levenshtein
        s1_lower = s1.lower()
        s2_lower = s2.lower()

        if s1_lower == s2_lower:
            return 1.0

        # Check for substring
        if s1_lower in s2_lower or s2_lower in s1_lower:
            return 0.8

        # Check for word overlap
        s1_words = set(s1_lower.split())
        s2_words = set(s2_lower.split())

        if s1_words and s2_words:
            overlap = len(s1_words.intersection(s2_words))
            max_words = max(len(s1_words), len(s2_words))
            return overlap / max_words * 0.6

        return 0.0

    def search(
        self,
        query: str,
        nodes: List[TabularNode],
        config: SearchConfig,
    ) -> List[SearchResult]:
        """Perform fuzzy match search."""
        results = []
        query_lower = query.lower()  # Fuzzy matching is case-insensitive

        for node in nodes:
            score = 0.0
            matches = []
            best_field_score = 0.0

            # Check name
            name_ratio = self._fuzzy_ratio(query, node.name)
            if name_ratio > best_field_score:
                best_field_score = name_ratio

            if name_ratio >= config.fuzzy_threshold:
                score += name_ratio * 0.6
                matches.append(
                    {
                        "field": "name",
                        "value": node.name,
                        "similarity": name_ratio,
                        "match_type": "fuzzy",
                    }
                )

            # Check description
            if node.description and config.scope in [
                SearchScope.ALL,
                SearchScope.DESCRIPTION_ONLY,
                SearchScope.COMBINED,
            ]:
                desc_ratio = self._fuzzy_ratio(query, node.description)
                if desc_ratio > best_field_score:
                    best_field_score = desc_ratio

                if desc_ratio >= config.fuzzy_threshold:
                    score += desc_ratio * 0.3
                    matches.append(
                        {
                            "field": "description",
                            "value": node.description[:100] + "..."
                            if len(node.description) > 100
                            else node.description,
                            "similarity": desc_ratio,
                            "match_type": "fuzzy",
                        }
                    )

            # Use best field score as fallback for low-scoring matches
            if not matches and best_field_score >= config.threshold:
                score = best_field_score
                field_name = "name" if name_ratio > 0 else "description"
                matches.append(
                    {
                        "field": field_name,
                        "value": node.name
                        if field_name == "name"
                        else (
                            node.description[:100] + "..." if node.description else ""
                        ),
                        "similarity": best_field_score,
                        "match_type": "fuzzy",
                    }
                )

            if score >= config.threshold:
                explanation = (
                    f"Fuzzy match with similarity up to {best_field_score:.2f}"
                    if config.enable_explanations
                    else None
                )
                results.append(
                    SearchResult(
                        node=node,
                        score=score,
                        algorithm=SearchAlgorithm.FUZZY_MATCH,
                        matches=matches,
                        explanation=explanation,
                    )
                )

        return sorted(results)

    def get_algorithm_name(self) -> str:
        return "Fuzzy Match"


class RegexSearchAlgorithm(BaseSearchAlgorithm):
    """Regular expression search algorithm."""

    def search(
        self,
        query: str,
        nodes: List[TabularNode],
        config: SearchConfig,
    ) -> List[SearchResult]:
        """Perform regex search."""
        results = []

        try:
            pattern = re.compile(query, 0 if config.case_sensitive else re.IGNORECASE)
        except re.error:
            # Invalid regex, return empty results
            return results

        for node in nodes:
            score = 0.0
            matches = []

            # Check name
            name_match = pattern.search(node.name)
            if name_match:
                score += 0.6
                matches.append(
                    {
                        "field": "name",
                        "value": node.name,
                        "match": name_match.group(),
                        "match_type": "regex",
                    }
                )

            # Check description
            if node.description and config.scope in [
                SearchScope.ALL,
                SearchScope.DESCRIPTION_ONLY,
                SearchScope.COMBINED,
            ]:
                desc_match = pattern.search(node.description)
                if desc_match:
                    score += 0.3
                    matches.append(
                        {
                            "field": "description",
                            "value": node.description[:100] + "..."
                            if len(node.description) > 100
                            else node.description,
                            "match": desc_match.group(),
                            "match_type": "regex",
                        }
                    )

            # Check DAX expression
            if node.dax_expression and config.scope in [
                SearchScope.ALL,
                SearchScope.DAX_EXPRESSION,
                SearchScope.COMBINED,
            ]:
                dax_match = pattern.search(node.dax_expression)
                if dax_match:
                    score += 0.2
                    matches.append(
                        {
                            "field": "dax_expression",
                            "value": node.dax_expression[:100] + "..."
                            if len(node.dax_expression) > 100
                            else node.dax_expression,
                            "match": dax_match.group(),
                            "match_type": "regex",
                        }
                    )

            if score >= config.threshold:
                explanation = (
                    f"Regex matched in {len(matches)} field(s)"
                    if config.enable_explanations
                    else None
                )
                results.append(
                    SearchResult(
                        node=node,
                        score=score,
                        algorithm=SearchAlgorithm.REGEX,
                        matches=matches,
                        explanation=explanation,
                    )
                )

        return sorted(results)

    def get_algorithm_name(self) -> str:
        return "Regex Search"


class TfidfVectorSearchAlgorithm(BaseSearchAlgorithm):
    """TF-IDF vector search algorithm."""

    def __init__(self):
        """Initialize TF-IDF search."""
        self.vectorizer = None
        self.node_vectors = None
        self.node_index = {}

    def _prepare_text(self, node: TabularNode, config: SearchConfig) -> str:
        """Prepare text representation of node for vectorization."""
        parts = []

        # Always include name
        parts.append(node.name)

        # Include description if available and in scope
        if node.description and config.scope in [
            SearchScope.ALL,
            SearchScope.DESCRIPTION_ONLY,
            SearchScope.COMBINED,
        ]:
            parts.append(node.description)

        # Include DAX expression if available and in scope
        if node.dax_expression and config.scope in [
            SearchScope.ALL,
            SearchScope.DAX_EXPRESSION,
            SearchScope.COMBINED,
        ]:
            parts.append(node.dax_expression)

        # Include metadata values if in scope
        if config.scope in [
            SearchScope.ALL,
            SearchScope.METADATA_ONLY,
            SearchScope.COMBINED,
        ]:
            for key, value in node.metadata.items():
                if isinstance(value, str):
                    parts.append(f"{key}: {value}")

        return " ".join(parts)

    def _build_index(self, nodes: List[TabularNode], config: SearchConfig) -> None:
        """Build TF-IDF index for nodes."""
        if not HAS_SKLEARN:
            raise ImportError("scikit-learn is required for TF-IDF search")

        # Prepare texts
        texts = []
        self.node_index = {}

        for idx, node in enumerate(nodes):
            text = self._prepare_text(node, config)
            texts.append(text)
            self.node_index[idx] = node

        # Build TF-IDF vectors
        self.vectorizer = TfidfVectorizer(
            lowercase=not config.case_sensitive,
            stop_words="english" if not config.case_sensitive else None,
            max_features=1000,
        )
        self.node_vectors = self.vectorizer.fit_transform(texts)

    def search(
        self,
        query: str,
        nodes: List[TabularNode],
        config: SearchConfig,
    ) -> List[SearchResult]:
        """Perform TF-IDF vector search."""
        if not HAS_SKLEARN:
            # Fall back to exact match if scikit-learn not available
            exact_algo = ExactMatchAlgorithm()
            return exact_algo.search(query, nodes, config)

        # Rebuild index if needed
        if self.vectorizer is None or self.node_vectors is None:
            self._build_index(nodes, config)

        # Transform query to vector
        query_vector = self.vectorizer.transform([query])

        # Calculate cosine similarities
        similarities = cosine_similarity(query_vector, self.node_vectors).flatten()

        # Create results
        results = []
        for idx, similarity in enumerate(similarities):
            if similarity >= config.threshold:
                node = self.node_index.get(idx)
                if node:
                    explanation = (
                        f"TF-IDF similarity: {similarity:.3f}"
                        if config.enable_explanations
                        else None
                    )
                    results.append(
                        SearchResult(
                            node=node,
                            score=float(similarity),
                            algorithm=SearchAlgorithm.TFIDF_VECTOR,
                            matches=[
                                {
                                    "field": "vector_similarity",
                                    "value": f"{similarity:.3f}",
                                    "match_type": "tfidf",
                                }
                            ],
                            explanation=explanation,
                        )
                    )

        return sorted(results)

    def get_algorithm_name(self) -> str:
        return "TF-IDF Vector Search"


class HybridSearchAlgorithm(BaseSearchAlgorithm):
    """Hybrid search combining multiple algorithms."""

    def __init__(self):
        """Initialize hybrid search with multiple algorithms."""
        self.algorithms = {
            SearchAlgorithm.EXACT_MATCH: ExactMatchAlgorithm(),
            SearchAlgorithm.FUZZY_MATCH: FuzzyMatchAlgorithm(),
            SearchAlgorithm.REGEX: RegexSearchAlgorithm(),
        }

        # Add TF-IDF if available
        if HAS_SKLEARN:
            self.algorithms[SearchAlgorithm.TFIDF_VECTOR] = TfidfVectorSearchAlgorithm()

    def search(
        self,
        query: str,
        nodes: List[TabularNode],
        config: SearchConfig,
    ) -> List[SearchResult]:
        """Perform hybrid search using multiple algorithms."""
        all_results = {}

        # Try each algorithm and combine results
        for algo_name, algorithm in self.algorithms.items():
            try:
                algo_results = algorithm.search(query, nodes, config)
                for result in algo_results:
                    node_id = result.node.id

                    if node_id not in all_results:
                        all_results[node_id] = result
                    else:
                        # Keep the higher scoring result
                        if result.score > all_results[node_id].score:
                            all_results[node_id] = result
            except Exception as e:
                # Skip algorithms that fail
                continue

        # Convert to list and sort
        results = list(all_results.values())
        results.sort()

        # Limit results
        return results[: config.max_results]

    def get_algorithm_name(self) -> str:
        return "Hybrid Search"


class SemanticSearchEngine:
    """
    Advanced semantic search engine for Tabular models.

    Provides multiple search algorithms with caching, filtering,
    and result ranking capabilities.
    """

    def __init__(
        self,
        name: str = "SemanticSearchEngine",
        cache_enabled: bool = True,
        log_level: str = "INFO",
    ):
        """
        Initialize semantic search engine.

        Args:
            name: Engine name for identification
            cache_enabled: Whether to enable search caching
            log_level: Logging level
        """
        self.name = name
        self.cache_enabled = cache_enabled

        # Setup logging
        self.logger = logging.getLogger(f"semantic_search.{name}")
        self.logger.setLevel(getattr(logging, log_level.upper()))

        # Initialize algorithms
        self.algorithms = {
            SearchAlgorithm.EXACT_MATCH: ExactMatchAlgorithm(),
            SearchAlgorithm.FUZZY_MATCH: FuzzyMatchAlgorithm(),
            SearchAlgorithm.REGEX: RegexSearchAlgorithm(),
            SearchAlgorithm.HYBRID: HybridSearchAlgorithm(),
        }

        # Add TF-IDF if available
        if HAS_SKLEARN:
            self.algorithms[SearchAlgorithm.TFIDF_VECTOR] = TfidfVectorSearchAlgorithm()

        # Caches
        self._search_cache: Dict[str, List[SearchResult]] = {}
        self._node_cache: Dict[str, TabularNode] = {}
        self._index_cache: Dict[str, Any] = {}

        # Statistics
        self.stats = {
            "searches_performed": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "average_search_time": 0.0,
            "last_search_time": None,
        }

        self.logger.info(f"SemanticSearchEngine '{name}' initialized")

    def search(
        self,
        query: str,
        nodes: List[TabularNode],
        config: Optional[SearchConfig] = None,
    ) -> List[SearchResult]:
        """
        Search nodes with the given query.

        Args:
            query: Search query string
            nodes: List of TabularNode objects to search
            config: Search configuration (uses default if None)

        Returns:
            List of SearchResult objects sorted by score
        """
        start_time = time.time()

        # Use default config if not provided
        if config is None:
            config = SearchConfig()

        # Validate inputs
        if not query or not query.strip():
            return []

        if not nodes:
            return []

        # Check cache
        cache_key = self._get_cache_key(query, nodes, config)
        if config.use_cache and self.cache_enabled and cache_key in self._search_cache:
            self.stats["cache_hits"] += 1
            results = self._search_cache[cache_key]

            # Update stats
            search_time = time.time() - start_time
            self._update_stats(search_time)

            self.logger.debug(
                f"Cache hit for query: '{query}' ({len(results)} results)"
            )
            return results

        self.stats["cache_misses"] += 1

        # Filter nodes based on config
        filtered_nodes = self._filter_nodes(nodes, config)

        # Get the appropriate algorithm
        algorithm = self.algorithms.get(config.algorithm)
        if not algorithm:
            self.logger.warning(f"Algorithm {config.algorithm} not found, using hybrid")
            algorithm = self.algorithms[SearchAlgorithm.HYBRID]

        # Perform search
        try:
            results = algorithm.search(query, filtered_nodes, config)

            # Apply max results limit
            if len(results) > config.max_results:
                results = results[: config.max_results]

            # Cache results
            if config.use_cache and self.cache_enabled:
                self._search_cache[cache_key] = results

            # Update stats
            search_time = time.time() - start_time
            self._update_stats(search_time)

            self.logger.info(
                f"Search completed: '{query}' -> {len(results)} results "
                f"(algorithm: {algorithm.get_algorithm_name()}, time: {search_time:.3f}s)"
            )

            return results

        except Exception as e:
            self.logger.error(f"Search failed for query '{query}': {str(e)}")
            return []

    def _filter_nodes(
        self, nodes: List[TabularNode], config: SearchConfig
    ) -> List[TabularNode]:
        """Filter nodes based on search configuration."""
        filtered = []

        for node in nodes:
            # Filter by node type
            if config.node_types and node.type not in config.node_types:
                continue

            # Filter hidden nodes
            if not config.include_hidden and node.metadata.get("is_hidden"):
                continue

            filtered.append(node)

        return filtered

    def _get_cache_key(
        self,
        query: str,
        nodes: List[TabularNode],
        config: SearchConfig,
    ) -> str:
        """Generate cache key for search parameters."""
        # Create a string representation of relevant parameters
        node_ids = sorted([node.id for node in nodes])
        config_dict = config.to_dict()

        # Remove cache-related fields from config key
        config_dict.pop("use_cache", None)

        key_parts = [
            query,
            ",".join(node_ids),
            json.dumps(config_dict, sort_keys=True),
        ]

        return "|".join(key_parts)

    def _update_stats(self, search_time: float) -> None:
        """Update search statistics."""
        self.stats["searches_performed"] += 1
        self.stats["last_search_time"] = datetime.now().isoformat()

        # Update average search time (moving average)
        current_avg = self.stats["average_search_time"]
        searches = self.stats["searches_performed"]

        if searches == 1:
            self.stats["average_search_time"] = search_time
        else:
            # Exponential moving average
            alpha = 0.1
            self.stats["average_search_time"] = (
                1 - alpha
            ) * current_avg + alpha * search_time

    def clear_cache(self) -> None:
        """Clear all search caches."""
        self._search_cache.clear()
        self._node_cache.clear()
        self._index_cache.clear()
        self.logger.info("All caches cleared")

    def get_algorithm_info(self) -> Dict[str, Any]:
        """Get information about available algorithms."""
        info = {}
        for algo_name, algorithm in self.algorithms.items():
            info[algo_name.value] = {
                "name": algorithm.get_algorithm_name(),
                "available": True,
            }

        # Check for optional algorithms
        if not HAS_SKLEARN:
            info[SearchAlgorithm.TFIDF_VECTOR.value] = {
                "name": "TF-IDF Vector Search",
                "available": False,
                "reason": "scikit-learn not installed",
            }

        return info

    def get_engine_info(self) -> Dict[str, Any]:
        """Get information about the search engine."""
        return {
            "name": self.name,
            "cache_enabled": self.cache_enabled,
            "algorithms_available": len(self.algorithms),
            "cache_stats": {
                "search_cache_size": len(self._search_cache),
                "node_cache_size": len(self._node_cache),
                "index_cache_size": len(self._index_cache),
            },
            "search_stats": self.stats,
        }

    def precompute_index(
        self, nodes: List[TabularNode], config: Optional[SearchConfig] = None
    ) -> bool:
        """
        Precompute search indices for faster searching.

        Args:
            nodes: List of nodes to index
            config: Configuration for indexing

        Returns:
            True if indexing successful, False otherwise
        """
        try:
            if config is None:
                config = SearchConfig()

            # Precompute for each algorithm
            for algo_name, algorithm in self.algorithms.items():
                if hasattr(algorithm, "_build_index"):
                    try:
                        algorithm._build_index(nodes, config)
                        self.logger.debug(f"Precomputed index for {algo_name.value}")
                    except Exception as e:
                        self.logger.warning(
                            f"Failed to precompute index for {algo_name.value}: {str(e)}"
                        )

            self.logger.info(f"Precomputed indices for {len(nodes)} nodes")
            return True

        except Exception as e:
            self.logger.error(f"Precomputation failed: {str(e)}")
            return False

    def export_cache(self, filepath: str) -> bool:
        """
        Export search cache to file.

        Args:
            filepath: Path to export file

        Returns:
            True if export successful, False otherwise
        """
        try:
            cache_data = {
                "engine_name": self.name,
                "exported_at": datetime.now().isoformat(),
                "search_cache": {
                    key: [r.to_dict() for r in results]
                    for key, results in self._search_cache.items()
                },
                "stats": self.stats,
            }

            Path(filepath).write_text(
                json.dumps(cache_data, indent=2), encoding="utf-8"
            )
            self.logger.info(f"Cache exported to {filepath}")
            return True

        except Exception as e:
            self.logger.error(f"Cache export failed: {str(e)}")
            return False

    def import_cache(self, filepath: str) -> bool:
        """
        Import search cache from file.

        Args:
            filepath: Path to import file

        Returns:
            True if import successful, False otherwise
        """
        try:
            cache_data = json.loads(Path(filepath).read_text(encoding="utf-8"))

            # Import search cache
            search_cache = {}
            for key, results_data in cache_data.get("search_cache", {}).items():
                results = []
                for result_data in results_data:
                    # Reconstruct SearchResult objects
                    # Note: This is simplified - full reconstruction would need node objects
                    pass
                search_cache[key] = results

            self._search_cache.update(search_cache)

            # Import stats
            self.stats.update(cache_data.get("stats", {}))

            self.logger.info(f"Cache imported from {filepath}")
            return True

        except Exception as e:
            self.logger.error(f"Cache import failed: {str(e)}")
            return False

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"SemanticSearchEngine(name={self.name}, "
            f"algorithms={len(self.algorithms)}, "
            f"cache_size={len(self._search_cache)})"
        )


# Factory function for easy creation
def create_semantic_search_engine(
    name: str = "default",
    cache_enabled: bool = True,
    log_level: str = "INFO",
) -> SemanticSearchEngine:
    """
    Create a new SemanticSearchEngine instance.

    Args:
        name: Engine name
        cache_enabled: Whether to enable caching
        log_level: Logging level

    Returns:
        SemanticSearchEngine instance
    """
    return SemanticSearchEngine(
        name=name,
        cache_enabled=cache_enabled,
        log_level=log_level,
    )


# Convenience functions
def quick_search(
    query: str,
    nodes: List[TabularNode],
    algorithm: SearchAlgorithm = SearchAlgorithm.HYBRID,
    max_results: int = 20,
) -> List[SearchResult]:
    """
    Quick search convenience function.

    Args:
        query: Search query
        nodes: List of nodes to search
        algorithm: Search algorithm to use
        max_results: Maximum number of results

    Returns:
        List of search results
    """
    engine = create_semantic_search_engine(name="quick_search", cache_enabled=False)
    config = SearchConfig(
        algorithm=algorithm,
        max_results=max_results,
        use_cache=False,
    )

    return engine.search(query, nodes, config)
