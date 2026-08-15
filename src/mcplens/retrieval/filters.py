"""
mcplens.retrieval.filters
~~~~~~~~~~~~~~~~~~~~~~~

Metadata-based filtering of retrieval candidates.
"""

from __future__ import annotations

import logging
import re

from mcplens.analyzer.analyzer import QueryAnalysis
from mcplens.registry.models import ScoredTool, ToolMetadata

logger = logging.getLogger(__name__)


class MetadataFilter:
    """Filters and scores tool candidates based on structured metadata.

    Applied after initial retrieval (semantic + BM25) to remove
    irrelevant tools and boost relevant ones based on:
    - Entity match
    - Operation match
    - Intent match
    - Permission check

    Example::

        filter = MetadataFilter()
        filtered = filter.apply(candidates, analysis, user_permissions)
    """

    def __init__(
        self,
        entity_boost: float = 0.2,
        operation_boost: float = 0.15,
        intent_boost: float = 0.1,
        relationship_boost: float = 0.3,
    ) -> None:
        self._entity_boost = entity_boost
        self._operation_boost = operation_boost
        self._intent_boost = intent_boost
        self._relationship_boost = relationship_boost

    def apply(
        self,
        candidates: list[ScoredTool],
        analysis: QueryAnalysis,
        user_permissions: list[str] | None = None,
    ) -> list[ScoredTool]:
        """Filter and score candidates based on metadata.

        Steps:
        1. Remove tools the user doesn't have permission for
        2. Remove tools with mismatched operations (e.g. delete when user wants read)
        3. Boost tools that match query entities
        4. Boost tools that match query relationships
        5. Boost tools that match query intents

        Args:
            candidates: Scored tool candidates from retrieval.
            analysis: Query analysis with extracted metadata.
            user_permissions: Optional list of permissions the user has.

        Returns:
            Filtered and re-scored list of ScoredTool.
        """
        filtered: list[ScoredTool] = []

        for candidate in candidates:
            tool = candidate.tool

            # Permission filter
            if user_permissions is not None and tool.permissions:
                if not any(p in user_permissions for p in tool.permissions):
                    logger.debug(
                        "Filtered out %s: missing permissions %s",
                        tool.name,
                        tool.permissions,
                    )
                    continue

            # Operation mismatch filter (soft — don't remove, just don't boost)
            operation_match = False
            query_ops = analysis.operations or ([analysis.operation] if analysis.operation else [])
            if query_ops and tool.operation:
                operation_match = (tool.operation in query_ops)

                # Hard filter: only filter out delete/write tools if query is strictly read-only (no action intent)
                has_action_intent = any(op in ("delete", "write", "admin", "update") for op in query_ops)
                if not has_action_intent and "read" in query_ops:
                    if tool.operation == "delete":
                        logger.debug("Filtered out %s: delete tool for read-only query", tool.name)
                        continue
                    if tool.operation == "write" and analysis.intents and analysis.intents[0] in ("count", "list", "find"):
                        logger.debug("Filtered out %s: write tool for read-only query", tool.name)
                        continue

            # Compute metadata scores
            scored = ScoredTool(
                tool=tool,
                score=candidate.score,
                semantic_score=candidate.semantic_score,
                keyword_score=candidate.keyword_score,
            )

            # Extract query content words (main words excluding stop words)
            stop_words = {
                "a", "an", "the", "is", "are", "was", "were", "in", "on", "at", "to", "for",
                "with", "from", "by", "of", "and", "or", "how", "what", "why", "where", "which",
                "who", "show", "list", "get", "fetch", "find", "all", "me", "my", "your", "some",
                "any", "do", "does", "did", "have", "has", "had", "be", "been", "being", "it",
                "this", "that", "these", "those", "can", "could", "should", "would", "please"
            }
            query_content_words = set(re.findall(r"[a-z0-9]+", analysis.original_query.lower())) - stop_words

            # Compute tool text content words
            tool_text = f"{tool.name} {tool.description} {tool.domain} {tool.resource} {' '.join(tool.entities)} {' '.join(tool.intents)}".lower()
            tool_words = set(re.findall(r"[a-z0-9]+", tool_text))

            # Calculate content word overlap
            matching_words = query_content_words & tool_words if query_content_words else set()

            # Entity match scoring
            if analysis.entities and tool.entities:
                matching = set(analysis.entities) & set(tool.entities)
                if matching:
                    entity_score = len(matching) / len(analysis.entities)
                    scored.entity_score = entity_score
                    scored.score += entity_score * self._entity_boost

            # Relationship match scoring
            if analysis.relationships and tool.relationships:
                matching = set(analysis.relationships) & set(tool.relationships)
                if matching:
                    rel_score = len(matching) / len(analysis.relationships)
                    scored.relationship_score = rel_score
                    scored.score += rel_score * self._relationship_boost

            # Main content word match boost / penalty
            if query_content_words:
                if matching_words:
                    word_ratio = len(matching_words) / len(query_content_words)
                    scored.keyword_score += word_ratio * 0.5
                    scored.score += word_ratio * 0.25
                elif scored.entity_score == 0:
                    # If 0 main content words match and no entity match, penalize heavily
                    scored.score *= 0.15
                    scored.semantic_score *= 0.2
                    scored.keyword_score *= 0.1

            # Operation match scoring (only boost if tool has baseline relevance)
            if operation_match and (matching_words or scored.entity_score > 0 or scored.semantic_score > 0.2):
                scored.operation_score = 1.0
                scored.score += self._operation_boost

            # Intent match scoring
            if analysis.intents and tool.intents:
                matching = set(analysis.intents) & set(tool.intents)
                if matching:
                    intent_score = len(matching) / len(analysis.intents)
                    scored.intent_score = intent_score
                    scored.score += intent_score * self._intent_boost

            filtered.append(scored)

        # Sort by updated score
        filtered.sort(key=lambda s: s.score, reverse=True)

        logger.debug(
            "Metadata filter: %d -> %d candidates",
            len(candidates),
            len(filtered),
        )

        return filtered
