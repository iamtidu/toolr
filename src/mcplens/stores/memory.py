"""
mcplens.stores.memory
~~~~~~~~~~~~~~~~~~~

In-memory vector store using numpy cosine similarity.
No external database required — ideal for development and small tool sets.
"""

from __future__ import annotations

import logging
from typing import Any, Optional

import numpy as np

from mcplens.stores.base import SearchResult, VectorRecord, VectorStore

logger = logging.getLogger(__name__)


class InMemoryVectorStore(VectorStore):
    """In-memory vector store backed by numpy arrays.

    Performs brute-force cosine similarity search. Suitable for
    up to ~10,000 tools. For larger deployments use ``PgVectorStore``.

    Example::

        store = InMemoryVectorStore()
        await store.upsert([
            VectorRecord(id="tool_1", vector=[0.1, 0.2, ...], metadata={...})
        ])
        results = await store.search(query_vector, top_k=5)
    """

    def __init__(self) -> None:
        self._records: dict[str, VectorRecord] = {}

    async def upsert(self, records: list[VectorRecord]) -> None:
        """Insert or update records in memory."""
        for record in records:
            self._records[record.id] = record
        logger.debug("Upserted %d records (total: %d)", len(records), len(self._records))

    async def search(
        self,
        vector: list[float],
        top_k: int = 10,
        filters: Optional[dict[str, Any]] = None,
    ) -> list[SearchResult]:
        """Brute-force cosine similarity search.

        Args:
            vector: Query embedding vector.
            top_k: Number of results to return.
            filters: Optional metadata key-value filters (equality match).

        Returns:
            List of SearchResult sorted by descending similarity score.
        """
        if not self._records:
            return []

        query_vec = np.array(vector, dtype=np.float32)
        query_norm = np.linalg.norm(query_vec)
        if query_norm == 0:
            return []
        query_vec = query_vec / query_norm

        results: list[SearchResult] = []

        for record in self._records.values():
            # Apply metadata filters
            if filters:
                skip = False
                for key, value in filters.items():
                    record_val = record.metadata.get(key)
                    if isinstance(value, list):
                        # Check if any filter value matches
                        if record_val not in value:
                            skip = True
                            break
                    elif record_val != value:
                        skip = True
                        break
                if skip:
                    continue

            # Cosine similarity
            rec_vec = np.array(record.vector, dtype=np.float32)
            rec_norm = np.linalg.norm(rec_vec)
            if rec_norm == 0:
                continue
            rec_vec = rec_vec / rec_norm

            similarity = float(np.dot(query_vec, rec_vec))

            results.append(SearchResult(
                id=record.id,
                score=similarity,
                metadata=record.metadata,
                text=record.text,
            ))

        # Sort by descending score
        results.sort(key=lambda r: r.score, reverse=True)
        return results[:top_k]

    async def delete(self, ids: list[str]) -> None:
        """Delete records by ID."""
        for id_ in ids:
            self._records.pop(id_, None)

    async def clear(self) -> None:
        """Remove all records."""
        self._records.clear()

    async def count(self) -> int:
        """Return the number of stored records."""
        return len(self._records)
