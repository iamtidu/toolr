"""
mcplens.graph.graph
~~~~~~~~~~~~~~~~~

Tool relationship graph for entity-relationship-based retrieval.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from dataclasses import dataclass, field

from mcplens.analyzer.analyzer import QueryAnalysis
from mcplens.registry.models import ScoredTool, ToolMetadata

logger = logging.getLogger(__name__)


@dataclass
class EntityNode:
    """A node in the entity relationship graph."""

    name: str
    connected_entities: set[str] = field(default_factory=set)
    tools: set[str] = field(default_factory=set)


class ToolRelationshipGraph:
    """Maintains relationships between entities and tools.

    The graph connects entities (job, group, device) through
    relationships (job_belongs_to_group) and associates tools
    with these relationships. This enables retrieval of tools
    that are semantically related through shared entities even
    when their text descriptions aren't similar.

    Example::

        graph = ToolRelationshipGraph()
        graph.add_tool(ToolMetadata(
            name="get_group_jobs",
            entities=["job", "group"],
            relationships=["job_belongs_to_group"],
        ))

        related = graph.expand(candidates, analysis)
    """

    def __init__(self) -> None:
        self._entities: dict[str, EntityNode] = {}
        self._relationships: dict[str, set[str]] = defaultdict(set)  # rel -> tool names
        self._tool_entities: dict[str, set[str]] = {}  # tool_name -> entities

    def add_tool(self, tool: ToolMetadata) -> None:
        """Register a tool's entities and relationships in the graph."""
        # Track tool -> entities
        self._tool_entities[tool.name] = set(tool.entities)

        # Add entity nodes
        for entity in tool.entities:
            if entity not in self._entities:
                self._entities[entity] = EntityNode(name=entity)
            self._entities[entity].tools.add(tool.name)

        # Add entity connections
        for i, entity_a in enumerate(tool.entities):
            for entity_b in tool.entities[i + 1:]:
                if entity_a in self._entities:
                    self._entities[entity_a].connected_entities.add(entity_b)
                if entity_b in self._entities:
                    self._entities[entity_b].connected_entities.add(entity_a)

        # Add relationships
        for rel in tool.relationships:
            self._relationships[rel].add(tool.name)

    def remove_tool(self, tool_name: str) -> None:
        """Remove a tool from the graph."""
        entities = self._tool_entities.pop(tool_name, set())
        for entity in entities:
            if entity in self._entities:
                self._entities[entity].tools.discard(tool_name)

        for rel_tools in self._relationships.values():
            rel_tools.discard(tool_name)

    def get_related_tools(
        self,
        entities: list[str],
        relationships: list[str] | None = None,
    ) -> set[str]:
        """Find tools related to the given entities and relationships.

        Args:
            entities: Entity names to search for.
            relationships: Optional relationship names to search for.

        Returns:
            Set of tool names that are connected to the given entities.
        """
        related_tools: set[str] = set()

        # Find tools that share entities
        for entity in entities:
            if entity in self._entities:
                related_tools.update(self._entities[entity].tools)

        # Find tools that match relationships
        if relationships:
            for rel in relationships:
                if rel in self._relationships:
                    related_tools.update(self._relationships[rel])

        return related_tools

    def expand(
        self,
        candidates: list[ScoredTool],
        analysis: QueryAnalysis,
        all_tools: dict[str, ToolMetadata] | None = None,
        boost: float = 0.1,
    ) -> list[ScoredTool]:
        """Expand candidates with graph-related tools and boost scores.

        If the analysis contains relationships, finds tools connected
        through the graph that may not have appeared in the initial
        retrieval results.

        Args:
            candidates: Current scored candidates.
            analysis: Query analysis with entities and relationships.
            all_tools: Full tool registry for looking up newly found tools.
            boost: Score boost for graph-discovered tools.

        Returns:
            Expanded and boosted candidate list.
        """
        if not analysis.entities and not analysis.relationships:
            return candidates

        # Find related tools through the graph
        related_tool_names = self.get_related_tools(
            analysis.entities,
            analysis.relationships,
        )

        # Boost existing candidates that appear in graph results
        candidate_names = {c.tool.name for c in candidates}
        for candidate in candidates:
            if candidate.tool.name in related_tool_names:
                candidate.relationship_score += 0.5
                candidate.score += boost

        # Add newly discovered tools from graph
        if all_tools:
            for tool_name in related_tool_names:
                if tool_name not in candidate_names and tool_name in all_tools:
                    new_candidate = ScoredTool(
                        tool=all_tools[tool_name],
                        score=boost,
                        relationship_score=0.5,
                    )
                    candidates.append(new_candidate)
                    logger.debug(
                        "Graph expansion added: %s",
                        tool_name,
                    )

        return candidates

    def clear(self) -> None:
        """Clear the entire graph."""
        self._entities.clear()
        self._relationships.clear()
        self._tool_entities.clear()
