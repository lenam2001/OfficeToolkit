# src/ontology/engine/concept_graph.py
"""
Concept Graph for Enhanced Semantic Ontology

Extends TabularGraph with advanced semantic capabilities including:
1. Concept extraction from node names, descriptions, and DAX expressions
2. Topic modeling and categorization
3. Semantic similarity calculations
4. Advanced relationship types
5. Clustering and community detection
6. Natural language understanding features
"""

from __future__ import annotations

import json
import logging
import re
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple, Union

# Try to import optional NLP libraries
try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.stem import PorterStemmer, WordNetLemmatizer

    HAS_NLTK = True
except ImportError:
    HAS_NLTK = False

try:
    import numpy as np

    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

try:
    from sklearn.cluster import DBSCAN, AgglomerativeClustering, KMeans
    from sklearn.decomposition import NMF, LatentDirichletAllocation
    from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False

from ..schema.tabular_graph import TabularGraph
from ..schema.tabular_node import TabularNode, TabularObjectType, TabularPlatform


class SemanticRelationshipType(str, Enum):
    """Types of semantic relationships between concepts."""

    SEMANTIC_SIMILARITY = "semantic_similarity"
    BELONGS_TO_TOPIC = "belongs_to_topic"
    HAS_CONCEPT = "has_concept"
    SYNONYM = "synonym"
    RELATED_TERM = "related_term"
    IS_A = "is_a"  # For hierarchical relationships
    PART_OF = "part_of"  # For compositional relationships
    USES_PATTERN = "uses_pattern"
    SHARES_CONTEXT = "shares_context"


@dataclass
class Concept:
    """Represents a semantic concept extracted from Tabular model."""

    id: str
    name: str
    description: Optional[str] = None
    source_nodes: Set[str] = field(
        default_factory=set
    )  # Node IDs where concept appears
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        """Convert concept to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "source_nodes": list(self.source_nodes),
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Concept:
        """Create concept from dictionary."""
        concept = cls(
            id=data["id"],
            name=data["name"],
            description=data.get("description"),
            metadata=data.get("metadata", {}),
        )

        # Parse timestamps
        if "created_at" in data and isinstance(data["created_at"], str):
            concept.created_at = datetime.fromisoformat(data["created_at"])
        if "updated_at" in data and isinstance(data["updated_at"], str):
            concept.updated_at = datetime.fromisoformat(data["updated_at"])

        # Add source nodes
        for node_id in data.get("source_nodes", []):
            concept.source_nodes.add(node_id)

        return concept


@dataclass
class Topic:
    """Represents a topic/cluster of related nodes."""

    id: str
    name: str
    description: Optional[str] = None
    keywords: List[str] = field(default_factory=list)
    node_ids: Set[str] = field(default_factory=set)
    centroid: Optional[List[float]] = None  # For vector-based topics
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        """Convert topic to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "keywords": self.keywords,
            "node_ids": list(self.node_ids),
            "centroid": self.centroid,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Topic:
        """Create topic from dictionary."""
        topic = cls(
            id=data["id"],
            name=data["name"],
            description=data.get("description"),
            keywords=data.get("keywords", []),
            centroid=data.get("centroid"),
            metadata=data.get("metadata", {}),
        )

        # Parse timestamp
        if "created_at" in data and isinstance(data["created_at"], str):
            topic.created_at = datetime.fromisoformat(data["created_at"])

        # Add node IDs
        for node_id in data.get("node_ids", []):
            topic.node_ids.add(node_id)

        return topic


class ConceptGraph(TabularGraph):
    """
    Enhanced semantic graph with concept extraction and topic modeling.

    Extends TabularGraph with advanced semantic capabilities for
    understanding Power BI and Excel Power Pivot models at a conceptual level.
    """

    def __init__(self, name: str = "ConceptGraph", platform: Optional[str] = None):
        """
        Initialize a ConceptGraph.

        Args:
            name: Graph name/identifier
            platform: Platform (powerbi, excel_powerpivot) if known
        """
        super().__init__(name=name, platform=platform)

        # Semantic data structures
        self.concepts: Dict[str, Concept] = {}
        self.topics: Dict[str, Topic] = {}

        # Text processing utilities
        self._stop_words: Set[str] = set()
        self._lemmatizer = None
        self._stemmer = None

        # Vectorizers and models (lazy-loaded)
        self._tfidf_vectorizer: Optional[TfidfVectorizer] = None
        self._node_vectors: Optional[Any] = None
        self._topic_model: Optional[Any] = None

        # Caches for performance
        self._node_text_cache: Dict[str, str] = {}
        self._similarity_cache: Dict[Tuple[str, str], float] = {}

        # Initialize text processing if dependencies available
        self._initialize_text_processing()

    def _initialize_text_processing(self) -> None:
        """Initialize text processing utilities if dependencies are available."""
        if HAS_NLTK:
            try:
                # Download required NLTK data
                nltk.download("stopwords", quiet=True)
                nltk.download("wordnet", quiet=True)

                self._stop_words = set(stopwords.words("english"))
                self._lemmatizer = WordNetLemmatizer()
                self._stemmer = PorterStemmer()
            except Exception as e:
                logging.warning(f"Failed to initialize NLTK: {e}")

    # ===== Concept Extraction =====

    def extract_concepts(
        self,
        min_frequency: int = 2,
        min_length: int = 3,
        use_dax: bool = True,
        use_description: bool = True,
        use_metadata: bool = False,
    ) -> Dict[str, Concept]:
        """
        Extract semantic concepts from node content.

        Args:
            min_frequency: Minimum occurrences to consider a term as concept
            min_length: Minimum word length for concept extraction
            use_dax: Whether to extract from DAX expressions
            use_description: Whether to extract from descriptions
            use_metadata: Whether to extract from metadata fields

        Returns:
            Dictionary of concept_id -> Concept
        """
        # Reset concepts
        self.concepts.clear()

        # Collect all text from nodes
        term_frequencies = defaultdict(int)
        term_sources = defaultdict(set)

        for node in self._nodes.values():
            # Extract text from node based on configuration
            texts = self._extract_node_text(
                node,
                use_dax=use_dax,
                use_description=use_description,
                use_metadata=use_metadata,
            )

            # Tokenize and count terms
            for text in texts:
                tokens = self._tokenize_text(text)
                for token in tokens:
                    if (
                        len(token) >= min_length
                        and token.lower() not in self._stop_words
                    ):
                        term_frequencies[token] += 1
                        term_sources[token].add(node.id)

        # Create concepts from frequent terms
        for term, frequency in term_frequencies.items():
            if frequency >= min_frequency:
                concept_id = f"concept:{term.lower()}"
                concept = Concept(
                    id=concept_id,
                    name=term,
                    description=f"Extracted from {frequency} nodes",
                    source_nodes=term_sources[term],
                    metadata={
                        "frequency": frequency,
                        "length": len(term),
                        "extracted_at": datetime.now().isoformat(),
                    },
                )
                self.concepts[concept_id] = concept

        # Create edges from concepts to nodes
        for concept in self.concepts.values():
            for node_id in concept.source_nodes:
                if node_id in self._nodes:
                    self.add_edge(
                        source_id=concept.id,
                        target_id=node_id,
                        relationship_type=SemanticRelationshipType.HAS_CONCEPT,
                        metadata={"concept": concept.name},
                    )

        logging.info(f"Extracted {len(self.concepts)} concepts")
        return self.concepts.copy()

    def _extract_node_text(
        self,
        node: TabularNode,
        use_dax: bool = True,
        use_description: bool = True,
        use_metadata: bool = False,
    ) -> List[str]:
        """Extract text content from a node."""
        texts = []

        # Always include node name
        texts.append(node.name)

        # Include description if available and requested
        if use_description and node.description:
            texts.append(node.description)

        # Include DAX expression if available and requested
        if use_dax and node.dax_expression:
            # Clean DAX expression - remove function names, keep identifiers
            cleaned_dax = self._clean_dax_expression(node.dax_expression)
            texts.append(cleaned_dax)

        # Include metadata if requested
        if use_metadata:
            for key, value in node.metadata.items():
                if isinstance(value, str):
                    texts.append(value)
                elif isinstance(value, (int, float)):
                    texts.append(str(value))

        return texts

    def _clean_dax_expression(self, dax_expression: str) -> str:
        """Clean DAX expression for concept extraction."""
        # Remove function calls
        cleaned = re.sub(
            r"[A-Z][A-Z0-9_]*\s*\(", " ", dax_expression, flags=re.IGNORECASE
        )

        # Remove operators and special characters
        cleaned = re.sub(r"[+\-*/=<>!&|,;:]", " ", cleaned)

        # Remove parentheses and brackets
        cleaned = re.sub(r"[\(\)\[\]]", " ", cleaned)

        # Remove quotes
        cleaned = re.sub(r'["\']', " ", cleaned)

        # Remove extra whitespace
        cleaned = " ".join(cleaned.split())

        return cleaned

    def _tokenize_text(self, text: str) -> List[str]:
        """Tokenize text with optional lemmatization/stemming."""
        if not text:
            return []

        # Basic tokenization
        tokens = re.findall(r"\b[a-zA-Z][a-zA-Z0-9_]*\b", text)

        # Optional lemmatization/stemming
        if HAS_NLTK and self._lemmatizer:
            tokens = [self._lemmatizer.lemmatize(token.lower()) for token in tokens]
        else:
            tokens = [token.lower() for token in tokens]

        return tokens

    # ===== Topic Modeling =====

    def discover_topics(
        self,
        n_topics: Optional[int] = None,
        algorithm: str = "kmeans",
        use_vectorizer: str = "tfidf",
        min_topic_size: int = 2,
    ) -> Dict[str, Topic]:
        """
        Discover topics/clusters in the graph.

        Args:
            n_topics: Number of topics to discover (auto-determined if None)
            algorithm: Clustering algorithm ("kmeans", "dbscan", "agglomerative")
            use_vectorizer: Text vectorizer ("tfidf", "count")
            min_topic_size: Minimum nodes per topic

        Returns:
            Dictionary of topic_id -> Topic
        """
        if not HAS_SKLEARN or not HAS_NUMPY:
            logging.warning("scikit-learn and numpy required for topic modeling")
            return {}

        # Prepare text data
        texts = []
        node_ids = []

        for node_id, node in self._nodes.items():
            node_text = self._extract_node_text(
                node, use_dax=True, use_description=True
            )
            combined_text = " ".join(node_text)
            if combined_text.strip():
                texts.append(combined_text)
                node_ids.append(node_id)

        if len(texts) < 2:
            logging.warning("Not enough text data for topic modeling")
            return {}

        # Determine number of topics
        if n_topics is None:
            n_topics = min(10, max(2, len(texts) // 5))

        # Vectorize text
        if use_vectorizer == "tfidf":
            vectorizer = TfidfVectorizer(
                max_features=1000,
                stop_words="english" if HAS_NLTK else None,
            )
        else:
            vectorizer = CountVectorizer(
                max_features=1000,
                stop_words="english" if HAS_NLTK else None,
            )

        try:
            vectors = vectorizer.fit_transform(texts)
            self._tfidf_vectorizer = vectorizer
            self._node_vectors = vectors

            # Apply clustering
            if algorithm == "kmeans":
                clusterer = KMeans(n_clusters=n_topics, random_state=42)
            elif algorithm == "dbscan":
                clusterer = DBSCAN(eps=0.5, min_samples=2)
            elif algorithm == "agglomerative":
                clusterer = AgglomerativeClustering(n_clusters=n_topics)
            else:
                raise ValueError(f"Unknown algorithm: {algorithm}")

            labels = clusterer.fit_predict(vectors)
            self._topic_model = clusterer

            # Create topics from clusters
            self._create_topics_from_clusters(
                labels, node_ids, vectorizer, vectors, min_topic_size
            )

            logging.info(f"Discovered {len(self.topics)} topics")
            return self.topics.copy()

        except Exception as e:
            logging.error(f"Topic modeling failed: {e}")
            return {}

    def _create_topics_from_clusters(
        self,
        labels: List[int],
        node_ids: List[str],
        vectorizer: Any,
        vectors: Any,
        min_topic_size: int,
    ) -> None:
        """Create Topic objects from clustering results."""
        self.topics.clear()

        # Group nodes by cluster
        clusters = defaultdict(list)
        for node_id, label in zip(node_ids, labels):
            if label >= 0:  # Skip noise points (label = -1 in DBSCAN)
                clusters[label].append(node_id)

        # Extract keywords for each cluster
        feature_names = vectorizer.get_feature_names_out()

        for cluster_id, cluster_nodes in clusters.items():
            if len(cluster_nodes) < min_topic_size:
                continue

            # Calculate cluster centroid
            cluster_indices = [node_ids.index(node_id) for node_id in cluster_nodes]
            cluster_vectors = vectors[cluster_indices]

            if HAS_NUMPY:
                centroid = cluster_vectors.mean(axis=0).A1  # Convert to 1D array
            else:
                centroid = None

            # Extract top keywords
            if centroid is not None and feature_names is not None:
                top_indices = centroid.argsort()[-10:][::-1]  # Top 10 features
                keywords = [
                    feature_names[i] for i in top_indices if i < len(feature_names)
                ]
            else:
                keywords = []

            # Create topic
            topic_id = f"topic:{cluster_id}"
            topic = Topic(
                id=topic_id,
                name=f"Topic {cluster_id}",
                description=f"Cluster of {len(cluster_nodes)} related nodes",
                keywords=keywords[:5],  # Keep top 5 keywords
                node_ids=set(cluster_nodes),
                centroid=centroid.tolist() if centroid is not None else None,
                metadata={
                    "algorithm": "topic_modeling",
                    "cluster_size": len(cluster_nodes),
                    "discovered_at": datetime.now().isoformat(),
                },
            )
            self.topics[topic_id] = topic

            # Create edges from topic to nodes
            for node_id in cluster_nodes:
                self.add_edge(
                    source_id=topic_id,
                    target_id=node_id,
                    relationship_type=SemanticRelationshipType.BELONGS_TO_TOPIC,
                    metadata={
                        "topic_id": topic_id,
                        "topic_name": topic.name,
                    },
                )

    # ===== Semantic Similarity =====

    def calculate_semantic_similarity(
        self,
        node_id1: str,
        node_id2: str,
        method: str = "cosine",
        use_cache: bool = True,
    ) -> float:
        """
        Calculate semantic similarity between two nodes.

        Args:
            node_id1: First node ID
            node_id2: Second node ID
            method: Similarity method ("cosine", "jaccard", "dice")
            use_cache: Whether to use similarity cache

        Returns:
            Similarity score between 0 and 1
        """
        # Check cache
        cache_key = (node_id1, node_id2, method)
        if use_cache and cache_key in self._similarity_cache:
            return self._similarity_cache[cache_key]

        # Get nodes
        node1 = self.get_node(node_id1)
        node2 = self.get_node(node_id2)

        if not node1 or not node2:
            return 0.0

        # Calculate similarity based on method
        if method == "cosine" and HAS_SKLEARN and self._tfidf_vectorizer:
            similarity = self._cosine_similarity(node1, node2)
        elif method == "jaccard":
            similarity = self._jaccard_similarity(node1, node2)
        elif method == "dice":
            similarity = self._dice_similarity(node1, node2)
        else:
            # Fallback to simple text overlap
            similarity = self._text_overlap_similarity(node1, node2)

        # Update cache
        if use_cache:
            self._similarity_cache[cache_key] = similarity
            # Also cache reverse direction
            reverse_key = (node_id2, node_id1, method)
            self._similarity_cache[reverse_key] = similarity

        return similarity

    def _cosine_similarity(self, node1: TabularNode, node2: TabularNode) -> float:
        """Calculate cosine similarity between nodes."""
        # Ensure vectors are available
        if self._tfidf_vectorizer is None or self._node_vectors is None:
            return 0.0

        # Get or create text representations
        text1 = self._get_node_text(node1)
        text2 = self._get_node_text(node2)

        if not text1 or not text2:
            return 0.0

        # Transform to vectors
        vectors = self._tfidf_vectorizer.transform([text1, text2])

        # Calculate cosine similarity
        similarity = cosine_similarity(vectors[0], vectors[1])[0][0]
        return float(similarity)

    def _jaccard_similarity(self, node1: TabularNode, node2: TabularNode) -> float:
        """Calculate Jaccard similarity between nodes."""
        # Get tokens
        tokens1 = set(self._tokenize_text(self._get_node_text(node1)))
        tokens2 = set(self._tokenize_text(self._get_node_text(node2)))

        if not tokens1 or not tokens2:
            return 0.0

        intersection = len(tokens1.intersection(tokens2))
        union = len(tokens1.union(tokens2))

        return intersection / union if union > 0 else 0.0

    def _dice_similarity(self, node1: TabularNode, node2: TabularNode) -> float:
        """Calculate Dice similarity between nodes."""
        # Get tokens
        tokens1 = set(self._tokenize_text(self._get_node_text(node1)))
        tokens2 = set(self._tokenize_text(self._get_node_text(node2)))

        if not tokens1 or not tokens2:
            return 0.0

        intersection = len(tokens1.intersection(tokens2))

        return 2 * intersection / (len(tokens1) + len(tokens2))

    def _text_overlap_similarity(self, node1: TabularNode, node2: TabularNode) -> float:
        """Calculate simple text overlap similarity."""
        text1 = self._get_node_text(node1).lower()
        text2 = self._get_node_text(node2).lower()

        if not text1 or not text2:
            return 0.0

        # Split into words
        words1 = set(re.findall(r"\b\w+\b", text1))
        words2 = set(re.findall(r"\b\w+\b", text2))

        if not words1 or not words2:
            return 0.0

        # Calculate overlap
        overlap = len(words1.intersection(words2))
        max_words = max(len(words1), len(words2))

        return overlap / max_words if max_words > 0 else 0.0

    def _get_node_text(self, node: TabularNode) -> str:
        """Get or create text representation of node."""
        if node.id in self._node_text_cache:
            return self._node_text_cache[node.id]

        texts = self._extract_node_text(node, use_dax=True, use_description=True)
        combined_text = " ".join(texts)

        self._node_text_cache[node.id] = combined_text
        return combined_text

    # ===== Semantic Relationships =====

    def find_semantic_relationships(
        self,
        similarity_threshold: float = 0.3,
        max_relationships: Optional[int] = None,
    ) -> Dict[Tuple[str, str], Dict[str, Any]]:
        """
        Find semantic relationships between nodes based on similarity.

        Args:
            similarity_threshold: Minimum similarity to create relationship
            max_relationships: Maximum number of relationships to create

        Returns:
            Dictionary of (source_id, target_id) -> relationship data
        """
        relationships = {}
        node_ids = list(self._nodes.keys())

        # Calculate similarities and create relationships
        count = 0
        for i in range(len(node_ids)):
            for j in range(i + 1, len(node_ids)):
                if max_relationships and count >= max_relationships:
                    break

                node_id1 = node_ids[i]
                node_id2 = node_ids[j]

                similarity = self.calculate_semantic_similarity(
                    node_id1, node_id2, method="cosine"
                )

                if similarity >= similarity_threshold:
                    # Create semantic similarity edge
                    self.add_edge(
                        source_id=node_id1,
                        target_id=node_id2,
                        relationship_type=SemanticRelationshipType.SEMANTIC_SIMILARITY,
                        metadata={
                            "similarity_score": similarity,
                            "similarity_threshold": similarity_threshold,
                            "created_at": datetime.now().isoformat(),
                        },
                    )

                    relationships[(node_id1, node_id2)] = {
                        "similarity": similarity,
                        "type": SemanticRelationshipType.SEMANTIC_SIMILARITY,
                    }
                    count += 1

        logging.info(f"Created {len(relationships)} semantic relationships")
        return relationships

    # ===== Query and Analysis =====

    def find_similar_nodes(
        self,
        node_id: str,
        similarity_threshold: float = 0.5,
        max_results: int = 10,
        exclude_self: bool = True,
    ) -> List[Tuple[TabularNode, float]]:
        """
        Find nodes semantically similar to a given node.

        Args:
            node_id: Reference node ID
            similarity_threshold: Minimum similarity score
            max_results: Maximum number of results
            exclude_self: Whether to exclude the reference node

        Returns:
            List of (node, similarity) tuples sorted by similarity
        """
        reference_node = self.get_node(node_id)
        if not reference_node:
            return []

        similarities = []

        for other_id, other_node in self._nodes.items():
            if exclude_self and other_id == node_id:
                continue

            similarity = self.calculate_semantic_similarity(
                node_id, other_id, method="cosine"
            )

            if similarity >= similarity_threshold:
                similarities.append((other_node, similarity))

        # Sort by similarity (descending)
        similarities.sort(key=lambda x: x[1], reverse=True)

        return similarities[:max_results]

    def get_concept_coverage(self, concept_id: str) -> Dict[str, Any]:
        """
        Get information about concept coverage in the graph.

        Args:
            concept_id: Concept ID to analyze

        Returns:
            Dictionary with concept coverage information
        """
        concept = self.concepts.get(concept_id)
        if not concept:
            return {}

        # Find nodes containing this concept
        nodes_with_concept = []
        for node_id in concept.source_nodes:
            node = self.get_node(node_id)
            if node:
                nodes_with_concept.append(node)

        # Calculate statistics
        node_types = defaultdict(int)
        for node in nodes_with_concept:
            type_str = node.type.value if hasattr(node.type, "value") else node.type
            node_types[type_str] += 1

        return {
            "concept": concept.to_dict(),
            "total_nodes": len(nodes_with_concept),
            "nodes_by_type": dict(node_types),
            "coverage_percentage": (
                len(nodes_with_concept) / len(self._nodes) * 100 if self._nodes else 0
            ),
            "representative_nodes": [node.to_dict() for node in nodes_with_concept[:5]],
        }

    def get_topic_summary(self, topic_id: str) -> Dict[str, Any]:
        """
        Get detailed summary of a topic.

        Args:
            topic_id: Topic ID to analyze

        Returns:
            Dictionary with topic summary
        """
        topic = self.topics.get(topic_id)
        if not topic:
            return {}

        # Get nodes in topic
        topic_nodes = []
        for node_id in topic.node_ids:
            node = self.get_node(node_id)
            if node:
                topic_nodes.append(node)

        # Calculate topic statistics
        node_types = defaultdict(int)
        for node in topic_nodes:
            type_str = node.type.value if hasattr(node.type, "value") else node.type
            node_types[type_str] += 1

        # Find most frequent concepts in topic
        concept_frequencies = defaultdict(int)
        for node in topic_nodes:
            # Find concepts related to this node
            neighbors = self.get_neighbors(node.id, direction="incoming")
            for neighbor, rel_type in neighbors:
                if (
                    rel_type == SemanticRelationshipType.HAS_CONCEPT
                    and neighbor.id in self.concepts
                ):
                    concept_frequencies[neighbor.id] += 1

        top_concepts = sorted(
            concept_frequencies.items(), key=lambda x: x[1], reverse=True
        )[:5]

        return {
            "topic": topic.to_dict(),
            "total_nodes": len(topic_nodes),
            "nodes_by_type": dict(node_types),
            "top_concepts": [
                {
                    "concept_id": concept_id,
                    "concept_name": self.concepts[concept_id].name,
                    "frequency": frequency,
                }
                for concept_id, frequency in top_concepts
            ],
            "sample_nodes": [node.to_dict() for node in topic_nodes[:5]],
        }

    # ===== Export and Import =====

    def to_dict(self) -> Dict[str, Any]:
        """Convert graph to dictionary including semantic data."""
        base_dict = super().to_dict()

        # Add semantic data
        base_dict.update(
            {
                "concepts": [concept.to_dict() for concept in self.concepts.values()],
                "topics": [topic.to_dict() for topic in self.topics.values()],
                "semantic_metadata": {
                    "has_nltk": HAS_NLTK,
                    "has_sklearn": HAS_SKLEARN,
                    "has_numpy": HAS_NUMPY,
                    "concept_count": len(self.concepts),
                    "topic_count": len(self.topics),
                },
            }
        )

        return base_dict

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> ConceptGraph:
        """Create graph from dictionary including semantic data."""
        # Create basic graph using parent class
        graph = super(ConceptGraph, cls).from_dict(data)

        # Convert to ConceptGraph instance
        concept_graph = cls(name=data.get("name", "ConceptGraph"))

        # Copy nodes and edges
        for node_data in data.get("nodes", []):
            node = TabularNode.from_dict(node_data)
            concept_graph.add_node(node)

        for edge_data in data.get("edges", []):
            concept_graph.add_edge(
                source_id=edge_data["source"],
                target_id=edge_data["target"],
                relationship_type=edge_data.get("type", "depends_on"),
                metadata=edge_data.get("metadata", {}),
            )

        # Load concepts
        for concept_data in data.get("concepts", []):
            concept = Concept.from_dict(concept_data)
            concept_graph.concepts[concept.id] = concept

        # Load topics
        for topic_data in data.get("topics", []):
            topic = Topic.from_dict(topic_data)
            concept_graph.topics[topic.id] = topic

        # Copy timestamps if available
        if "created_at" in data and isinstance(data["created_at"], str):
            concept_graph.created_at = datetime.fromisoformat(data["created_at"])
        if "updated_at" in data and isinstance(data["updated_at"], str):
            concept_graph.updated_at = datetime.fromisoformat(data["updated_at"])

        return concept_graph

    def get_semantic_metrics(self) -> Dict[str, Any]:
        """Get semantic-specific metrics."""
        metrics = {
            "concepts": {
                "total": len(self.concepts),
                "by_frequency": defaultdict(int),
                "average_sources": 0,
            },
            "topics": {
                "total": len(self.topics),
                "average_size": 0,
                "size_distribution": defaultdict(int),
            },
            "semantic_relationships": {
                "total": sum(
                    1
                    for rel_type in self._edges.values()
                    if rel_type.get("type", "").startswith("semantic_")
                ),
                "by_type": defaultdict(int),
            },
            "similarity_cache": {
                "size": len(self._similarity_cache),
                "hit_ratio": 0,  # Would need tracking of cache hits/misses
            },
        }

        # Calculate concept metrics
        if self.concepts:
            total_sources = sum(
                len(concept.source_nodes) for concept in self.concepts.values()
            )
            metrics["concepts"]["average_sources"] = total_sources / len(self.concepts)

            # Frequency distribution
            for concept in self.concepts.values():
                freq = concept.metadata.get("frequency", 1)
                metrics["concepts"]["by_frequency"][freq] += 1

        # Calculate topic metrics
        if self.topics:
            sizes = [len(topic.node_ids) for topic in self.topics.values()]
            metrics["topics"]["average_size"] = sum(sizes) / len(sizes)

            for size in sizes:
                metrics["topics"]["size_distribution"][size] += 1

        # Count semantic relationships by type
        for rel_type_data in self._edges.values():
            rel_type = rel_type_data.get("type", "")
            if rel_type.startswith("semantic_"):
                metrics["semantic_relationships"]["by_type"][rel_type] += 1

        return metrics

    def __repr__(self) -> str:
        """Enhanced string representation."""
        return (
            f"ConceptGraph(name={self.name!r}, "
            f"nodes={len(self._nodes)}, "
            f"concepts={len(self.concepts)}, "
            f"topics={len(self.topics)})"
        )
