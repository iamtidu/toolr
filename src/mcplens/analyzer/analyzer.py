"""
mcplens.analyzer.analyzer
~~~~~~~~~~~~~~~~~~~~~~~

Query analyzer that combines intent classification and entity extraction.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from mcplens.analyzer.entities import EntityExtractor
from mcplens.analyzer.intents import IntentClassifier


class QueryAnalysis(BaseModel):
    """Structured analysis of a user query.

    Contains the extracted intents, entities, relationships, and
    inferred operations — used downstream for filtering and ranking.
    """

    original_query: str = ""
    intents: list[str] = Field(default_factory=list)
    entities: list[str] = Field(default_factory=list)
    relationships: list[str] = Field(default_factory=list)
    operation: str = ""
    operations: list[str] = Field(default_factory=list)
    search_text: str = ""

    def __repr__(self) -> str:
        return (
            f"QueryAnalysis(intents={self.intents}, "
            f"entities={self.entities}, "
            f"relationships={self.relationships}, "
            f"operations={self.operations})"
        )


class QueryAnalyzer:
    """Analyzes user queries to extract structured metadata.

    Combines ``IntentClassifier`` and ``EntityExtractor`` to produce
    a ``QueryAnalysis`` without any LLM calls. This analysis drives
    metadata filtering and ranking in the retrieval pipeline.

    Args:
        intent_classifier: Custom intent classifier. Uses default if None.
        entity_extractor: Custom entity extractor. Uses default if None.

    Example::

        analyzer = QueryAnalyzer()
        analysis = analyzer.analyze(
            "How many jobs do I have which are added to some groups?"
        )
        # analysis.intents == ["count"]
        # analysis.entities == ["job", "group"]
        # analysis.relationships == ["job_belongs_to_group"]
        # analysis.operation == "read"
    """

    def __init__(
        self,
        intent_classifier: IntentClassifier | None = None,
        entity_extractor: EntityExtractor | None = None,
    ) -> None:
        self._intent_classifier = intent_classifier or IntentClassifier()
        self._entity_extractor = entity_extractor or EntityExtractor()

    @property
    def entity_extractor(self) -> EntityExtractor:
        """Access the entity extractor (e.g. to add entities at runtime)."""
        return self._entity_extractor

    @property
    def intent_classifier(self) -> IntentClassifier:
        """Access the intent classifier."""
        return self._intent_classifier

    def analyze(self, query: str) -> QueryAnalysis:
        """Analyze a query and return structured metadata.

        Steps:
        1. Classify intents (count, list, create, delete, ...)
        2. Extract entities (job, group, device, ...)
        3. Infer relationships between entities
        4. Determine operation types from intents
        5. Build an enriched search text for embedding

        Args:
            query: The user's natural language query.

        Returns:
            A QueryAnalysis containing all extracted metadata.
        """
        intents = self._intent_classifier.classify(query)
        entities = self._entity_extractor.extract_entities(query)
        relationships = self._entity_extractor.extract_relationships(entities)
        operations = self._intent_classifier.get_operations(intents)
        operation = operations[0] if operations else ""

        # Build enriched search text
        search_parts = [query]
        if entities:
            search_parts.append(f"Entities: {' '.join(entities)}")
        if operations:
            search_parts.append(f"Operations: {' '.join(operations)}")
        if intents:
            search_parts.append(f"Intent: {' '.join(intents)}")

        search_text = "\n".join(search_parts)

        return QueryAnalysis(
            original_query=query,
            intents=intents,
            entities=entities,
            relationships=relationships,
            operation=operation,
            operations=operations,
            search_text=search_text,
        )
