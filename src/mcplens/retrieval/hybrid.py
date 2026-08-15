"""
mcplens.retrieval.hybrid
~~~~~~~~~~~~~~~~~~~~~~

Hybrid retrieval combining semantic and keyword search
using Reciprocal Rank Fusion (RRF).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from mcplens.retrieval.bm25 import BM25Index
from mcplens.retrieval.semantic import SemanticRetriever

logger = logging.getLogger(__name__)


@dataclass
class HybridResult:
    """A merged result from hybrid retrieval."""

    id: str
    score: float
    semantic_score: float = 0.0
    keyword_score: float = 0.0


class HybridRetriever:
    """Combines semantic and keyword (BM25) search using Reciprocal Rank Fusion.

    RRF produces a unified ranking by combining the rank positions
    from both retrievers, rather than directly mixing scores which
    may be on different scales.

    Formula: ``RRF(d) = Σ 1 / (k + rank_i(d))``

    Args:
        semantic_retriever: The semantic (embedding) search component.
        bm25_index: The BM25 keyword search index.
        semantic_weight: Weight multiplier for semantic results.
        keyword_weight: Weight multiplier for keyword results.
        rrf_k: RRF constant (default 60, standard value).

    Example::

        hybrid = HybridRetriever(semantic, bm25)
        results = await hybrid.search(
            query="get pod logs",
            search_text="get pod logs\\nEntities: pod log",
            top_k=20,
        )
    """

    def __init__(
        self,
        semantic_retriever: SemanticRetriever,
        bm25_index: BM25Index,
        semantic_weight: float = 0.6,
        keyword_weight: float = 0.4,
        rrf_k: int = 60,
    ) -> None:
        self._semantic = semantic_retriever
        self._bm25 = bm25_index
        self._semantic_weight = semantic_weight
        self._keyword_weight = keyword_weight
        self._rrf_k = rrf_k

    async def search(
        self,
        query: str,
        search_text: str | None = None,
        top_k: int = 20,
        candidates_per_source: int = 30,
    ) -> list[HybridResult]:
        """Run hybrid retrieval and fuse results with RRF.

        Args:
            query: Raw user query (used for BM25).
            search_text: Enriched search text (used for semantic search).
                Falls back to ``query`` if not provided.
            top_k: Number of final results to return.
            candidates_per_source: Number of candidates from each source.

        Returns:
            List of HybridResult sorted by fused score.
        """
        semantic_query = search_text or query

        # Run both searches
        semantic_results = await self._semantic.search(
            semantic_query,
            top_k=candidates_per_source,
        )
        keyword_results = self._bm25.search(query, top_k=candidates_per_source)

        # Build RRF scores
        fused_scores: dict[str, HybridResult] = {}

        # Process semantic results
        for rank, result in enumerate(semantic_results, start=1):
            rrf_score = self._semantic_weight / (self._rrf_k + rank)
            if result.id not in fused_scores:
                fused_scores[result.id] = HybridResult(
                    id=result.id,
                    score=0.0,
                    semantic_score=result.score,
                )
            fused_scores[result.id].score += rrf_score
            fused_scores[result.id].semantic_score = result.score

        # Process keyword results
        for rank, result in enumerate(keyword_results, start=1):
            rrf_score = self._keyword_weight / (self._rrf_k + rank)
            if result.id not in fused_scores:
                fused_scores[result.id] = HybridResult(
                    id=result.id,
                    score=0.0,
                )
            fused_scores[result.id].score += rrf_score
            fused_scores[result.id].keyword_score = result.score

        # Sort by fused score
        results = sorted(
            fused_scores.values(),
            key=lambda r: r.score,
            reverse=True,
        )

        logger.debug(
            "Hybrid search: %d semantic + %d keyword -> %d fused",
            len(semantic_results),
            len(keyword_results),
            len(results),
        )

        return results[:top_k]
