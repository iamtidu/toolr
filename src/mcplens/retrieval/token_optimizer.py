"""
mcplens.retrieval.token_optimizer
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Token-budget-aware tool selection.
"""

from __future__ import annotations

import logging

from mcplens.registry.models import ScoredTool

logger = logging.getLogger(__name__)


class TokenOptimizer:
    """Selects tools within a token budget.

    After reranking, this final stage ensures the returned tools
    fit within the LLM's context budget. It greedily selects tools
    in rank order until the budget is exhausted.

    Args:
        max_tools: Maximum number of tools to return.
        max_tokens: Maximum total token cost for all returned tool schemas.

    Example::

        optimizer = TokenOptimizer(max_tools=5, max_tokens=4000)
        selected = optimizer.select(reranked_candidates)
    """

    def __init__(
        self,
        max_tools: int = 5,
        max_tokens: int = 4000,
        min_score_threshold: float = 0.15,
        min_score_ratio: float = 0.35,
    ) -> None:
        self._max_tools = max_tools
        self._max_tokens = max_tokens
        self._min_score_threshold = min_score_threshold
        self._min_score_ratio = min_score_ratio

    def select(self, candidates: list[ScoredTool]) -> list[ScoredTool]:
        """Select tools greedily by rank, respecting token budget and score thresholds.

        Args:
            candidates: Reranked candidates (highest score first).

        Returns:
            Selected tools within budget and threshold constraints.
        """
        if not candidates:
            return []

        selected: list[ScoredTool] = []
        total_tokens = 0
        top_score = candidates[0].score

        for candidate in candidates:
            if len(selected) >= self._max_tools:
                break

            # Filter out candidates below absolute minimum score threshold
            if candidate.score < self._min_score_threshold:
                logger.debug(
                    "Skipping tool %s: score %.3f < threshold %.3f",
                    candidate.tool.name, candidate.score, self._min_score_threshold
                )
                break

            # Filter out candidates whose score dropped significantly compared to top match
            if top_score > 0 and (candidate.score / top_score) < self._min_score_ratio:
                logger.debug(
                    "Skipping tool %s: ratio %.3f < ratio threshold %.3f (top: %.3f)",
                    candidate.tool.name, candidate.score / top_score, self._min_score_ratio, top_score
                )
                break

            tool_tokens = candidate.tool.estimate_tokens()

            if total_tokens + tool_tokens > self._max_tokens:
                # Try to fit — skip this one and try next
                continue

            selected.append(candidate)
            total_tokens += tool_tokens

        logger.info(
            "Token optimizer: %d candidates -> %d selected (%d tokens)",
            len(candidates),
            len(selected),
            total_tokens,
        )

        return selected
