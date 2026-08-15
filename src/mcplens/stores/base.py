"""
mcplens.stores.base
~~~~~~~~~~~~~~~~~

Abstract base class for vector stores.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class VectorRecord:
    """A single record in the vector store."""

    id: str
    vector: list[float]
    metadata: dict[str, Any] = field(default_factory=dict)
    text: str = ""


@dataclass
class SearchResult:
    """A single search result with similarity score."""

    id: str
    score: float
    metadata: dict[str, Any] = field(default_factory=dict)
    text: str = ""


class VectorStore(ABC):
    """Abstract base for vector store backends.

    ToolR provides ``InMemoryVectorStore`` (default, no deps) and
    ``PgVectorStore`` (PostgreSQL + pgvector for production).

    Example::

        class MyStore(VectorStore):
            async def upsert(self, records): ...
            async def search(self, vector, top_k, filters): ...
            async def delete(self, ids): ...
            async def clear(self): ...
    """

    @abstractmethod
    async def upsert(self, records: list[VectorRecord]) -> None:
        """Insert or update records."""
        ...

    @abstractmethod
    async def search(
        self,
        vector: list[float],
        top_k: int = 10,
        filters: Optional[dict[str, Any]] = None,
    ) -> list[SearchResult]:
        """Search for the most similar vectors.

        Args:
            vector: Query vector.
            top_k: Maximum results to return.
            filters: Optional metadata filters (key-value equality).

        Returns:
            List of SearchResult sorted by descending similarity.
        """
        ...

    @abstractmethod
    async def delete(self, ids: list[str]) -> None:
        """Delete records by their IDs."""
        ...

    @abstractmethod
    async def clear(self) -> None:
        """Remove all records from the store."""
        ...

    async def count(self) -> int:
        """Return the number of records. Not all backends support this."""
        raise NotImplementedError
