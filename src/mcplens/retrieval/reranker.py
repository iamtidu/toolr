"""
mcplens.retrieval.reranker
~~~~~~~~~~~~~~~~~~~~~~~~

Reranks candidate tools using weighted multi-signal scoring.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from mcplens.registry.models import ScoredTool

logger = logging.getLogger(__name__)


@dataclass
class RerankerWeights:
    """Weight configuration for reranking signals."""

    semantic: float = 0.30
    keyword: float = 0.20
    entity: float = 0.20
    relationship: float = 0.15
    operation: float = 0.10
    intent: float = 0.05


class Reranker:
    """Reranks tool candidates using weighted multi-signal scoring.

    Combines all scoring signals (semantic, keyword, entity,
    relationship, operation, intent) into a final composite score.
    Tools are then sorted by this final score.

    For advanced reranking, you can subclass and override the
    ``rerank`` method to use a cross-encoder model.

    Args:
        weights: Signal weights. If None, uses defaults.

    Example::

        reranker = Reranker()
        reranked = reranker.rerank(candidates, top_k=5)
    """

    def __init__(self, weights: RerankerWeights | None = None) -> None:
        self._weights = weights or RerankerWeights()

    def rerank(
        self,
        candidates: list[ScoredTool],
        top_k: int = 5,
    ) -> list[ScoredTool]:
        """Rerank candidates using weighted signal fusion.

        Normalizes each signal across candidates, then computes
        a weighted sum for the final score.

        Args:
            candidates: Scored tool candidates with individual signal scores.
            top_k: Maximum number of tools to return.

        Returns:
            Top-K tools sorted by reranked score.
        """
        if not candidates:
            return []

        w = self._weights

        # Normalize scores per signal (0-1 range)
        max_semantic = max((c.semantic_score for c in candidates), default=1.0) or 1.0
        max_keyword = max((c.keyword_score for c in candidates), default=1.0) or 1.0
        max_entity = max((c.entity_score for c in candidates), default=1.0) or 1.0
        max_relationship = max((c.relationship_score for c in candidates), default=1.0) or 1.0
        max_operation = max((c.operation_score for c in candidates), default=1.0) or 1.0
        max_intent = max((c.intent_score for c in candidates), default=1.0) or 1.0

        for candidate in candidates:
            final_score = (
                w.semantic * (candidate.semantic_score / max_semantic)
                + w.keyword * (candidate.keyword_score / max_keyword)
                + w.entity * (candidate.entity_score / max_entity)
                + w.relationship * (candidate.relationship_score / max_relationship)
                + w.operation * (candidate.operation_score / max_operation)
                + w.intent * (candidate.intent_score / max_intent)
            )
            candidate.score = final_score

        # Sort by final score
        candidates.sort(key=lambda c: c.score, reverse=True)

        logger.debug(
            "Reranked %d candidates, top score: %.4f",
            len(candidates),
            candidates[0].score if candidates else 0.0,
        )

        return candidates[:top_k]
