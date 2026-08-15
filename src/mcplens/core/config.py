"""
mcplens.core.config
~~~~~~~~~~~~~~~~~

Configuration for the ToolR router and retrieval pipeline.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ToolRConfig:
    """Configuration options for the ToolRouter.

    Attributes:
        max_tools: Maximum number of tools to return from retrieval.
        max_tool_tokens: Maximum total tokens for all returned tool schemas.
        top_k_candidates: Number of candidates to retrieve before reranking.
        semantic_weight: Weight for semantic (embedding) scores in hybrid fusion.
        keyword_weight: Weight for keyword (BM25) scores in hybrid fusion.
        entity_boost: Score boost for tools matching query entities.
        relationship_boost: Score boost for tools matching query relationships.
        operation_boost: Score boost for tools matching query operation.
        intent_boost: Score boost for tools matching query intent.
        embedding_model: Name of the embedding model to use.
        vector_store: Type of vector store backend ('memory', 'pgvector').
        auto_normalize: Whether to auto-infer metadata on tool registration.
        rrf_k: Reciprocal Rank Fusion constant (default 60).
    """

    max_tools: int = 5
    max_tool_tokens: int = 4000
    top_k_candidates: int = 30
    semantic_weight: float = 0.6
    keyword_weight: float = 0.4
    entity_boost: float = 0.2
    relationship_boost: float = 0.3
    operation_boost: float = 0.15
    intent_boost: float = 0.1
    embedding_model: str = "all-MiniLM-L6-v2"
    vector_store: str = "memory"
    auto_normalize: bool = True
    rrf_k: int = 60
    min_score_threshold: float = 0.12
    min_score_ratio: float = 0.20


MCPLensConfig = ToolRConfig

