"""
mcplens.analyzer.entities
~~~~~~~~~~~~~~~~~~~~~~~

Entity extraction from user queries using vocabulary matching.
"""

from __future__ import annotations

import re


# Default entity synonym dictionary.
# Users should extend this with their own domain entities.
DEFAULT_ENTITY_SYNONYMS: dict[str, list[str]] = {
    "job": ["job", "jobs", "task", "tasks", "workload", "workloads"],
    "group": ["group", "groups", "team", "teams", "cluster"],
    "device": ["device", "devices", "machine", "machines", "node", "nodes"],
    "user": ["user", "users", "account", "accounts", "member", "members"],
    "pod": ["pod", "pods", "container", "containers"],
    "service": ["service", "services", "svc", "microservice", "microservices"],
    "topic": ["topic", "topics", "queue", "queues", "stream", "streams"],
    "consumer": ["consumer", "consumers", "subscriber", "subscribers"],
    "producer": ["producer", "producers", "publisher", "publishers"],
    "deployment": ["deployment", "deployments", "release", "releases"],
    "namespace": ["namespace", "namespaces", "ns"],
    "ticket": ["ticket", "tickets", "issue", "issues", "bug", "bugs"],
    "repository": ["repository", "repositories", "repo", "repos"],
    "pipeline": ["pipeline", "pipelines", "workflow", "workflows"],
    "database": ["database", "databases", "db", "dbs", "table", "tables"],
    "log": ["log", "logs", "logging"],
    "metric": ["metric", "metrics", "measurement", "measurements"],
    "alert": ["alert", "alerts", "alarm", "alarms", "notification"],
    "config": ["config", "configs", "configuration", "configurations", "setting", "settings"],
    "secret": ["secret", "secrets", "credential", "credentials", "key", "keys"],
    "permission": ["permission", "permissions", "role", "roles", "access"],
}

# Common relationship patterns between entities
DEFAULT_RELATIONSHIP_PATTERNS: dict[str, list[str]] = {
    "job_belongs_to_group": ["job", "group"],
    "job_assigned_to_user": ["job", "user"],
    "job_runs_on_device": ["job", "device"],
    "pod_in_namespace": ["pod", "namespace"],
    "service_in_namespace": ["service", "namespace"],
    "consumer_reads_topic": ["consumer", "topic"],
    "producer_writes_topic": ["producer", "topic"],
    "ticket_for_service": ["ticket", "service"],
    "deployment_of_service": ["deployment", "service"],
    "log_of_pod": ["log", "pod"],
    "log_of_service": ["log", "service"],
    "metric_of_service": ["metric", "service"],
    "alert_for_service": ["alert", "service"],
    "config_of_service": ["config", "service"],
    "permission_for_user": ["permission", "user"],
}


class EntityExtractor:
    """Extracts entities and relationships from user queries.

    Uses a vocabulary of known entity synonyms to identify which
    entities a query refers to, then infers relationships between
    detected entities.

    Args:
        entity_synonyms: Custom entity synonym dictionary.
            If None, uses the built-in defaults.
        relationship_patterns: Custom relationship pattern dictionary.
            If None, uses the built-in defaults.

    Example::

        extractor = EntityExtractor()
        entities = extractor.extract_entities(
            "How many jobs are in groups?"
        )
        # entities == ["job", "group"]

        relationships = extractor.extract_relationships(
            ["job", "group"]
        )
        # relationships == ["job_belongs_to_group"]
    """

    def __init__(
        self,
        entity_synonyms: dict[str, list[str]] | None = None,
        relationship_patterns: dict[str, list[str]] | None = None,
    ) -> None:
        self._synonyms = entity_synonyms or dict(DEFAULT_ENTITY_SYNONYMS)
        self._relationships = relationship_patterns or dict(DEFAULT_RELATIONSHIP_PATTERNS)

        # Build a reverse index: synonym -> canonical entity
        self._reverse_index: dict[str, str] = {}
        for entity, synonyms in self._synonyms.items():
            for synonym in synonyms:
                self._reverse_index[synonym.lower()] = entity

        # Sort by length (longest first) for greedy matching
        self._sorted_synonyms = sorted(
            self._reverse_index.keys(),
            key=len,
            reverse=True,
        )

    def add_entity(self, canonical: str, synonyms: list[str]) -> None:
        """Register a new entity with its synonyms.

        This is useful when discovering tools from MCP servers —
        the entities found in tool metadata can be automatically
        added to the extractor's vocabulary.
        """
        self._synonyms[canonical] = synonyms
        for synonym in synonyms:
            self._reverse_index[synonym.lower()] = canonical
        # Rebuild sorted list
        self._sorted_synonyms = sorted(
            self._reverse_index.keys(),
            key=len,
            reverse=True,
        )

    def extract_entities(self, query: str) -> list[str]:
        """Extract canonical entity names from a query.

        Returns a deduplicated list of detected entity names.
        """
        query_lower = query.lower()
        # Tokenize to find word boundaries
        words = set(re.findall(r"[a-z0-9]+", query_lower))

        detected: list[str] = []
        for synonym in self._sorted_synonyms:
            # Check for multi-word synonyms as substrings
            if " " in synonym:
                if synonym in query_lower:
                    entity = self._reverse_index[synonym]
                    if entity not in detected:
                        detected.append(entity)
            else:
                # Single word: check against tokenized words
                if synonym in words:
                    entity = self._reverse_index[synonym]
                    if entity not in detected:
                        detected.append(entity)

        return detected

    def extract_relationships(self, entities: list[str]) -> list[str]:
        """Infer relationships between detected entities.

        Checks all known relationship patterns and returns those
        whose required entities are all present.
        """
        entity_set = set(entities)
        detected: list[str] = []

        for rel_name, required_entities in self._relationships.items():
            if all(e in entity_set for e in required_entities):
                detected.append(rel_name)

        return detected

    def add_relationship(self, name: str, entities: list[str]) -> None:
        """Register a new relationship pattern."""
        self._relationships[name] = entities
