"""
mcplens.stores.pgvector
~~~~~~~~~~~~~~~~~~~~~

PostgreSQL + pgvector vector store for production deployments.
Install with: ``pip install toolr[pgvector]``

Requires a PostgreSQL database with the ``pgvector`` extension enabled.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Optional

from mcplens.stores.base import SearchResult, VectorRecord, VectorStore

logger = logging.getLogger(__name__)


class PgVectorStore(VectorStore):
    """PostgreSQL + pgvector vector store.

    Uses ``asyncpg`` for async database access and the ``pgvector``
    extension for vector similarity search with metadata filtering.

    Args:
        dsn: PostgreSQL connection string
            (e.g. ``postgresql://user:pass@localhost:5432/toolr``).
        table_name: Name of the table to store vectors in.
        dimension: Dimensionality of the embedding vectors.

    Example::

        store = PgVectorStore(
            dsn="postgresql://user:pass@localhost:5432/toolr",
            dimension=384,
        )
        await store.initialize()  # Creates table + index
        await store.upsert([...])
        results = await store.search(query_vector, top_k=5)
    """

    def __init__(
        self,
        dsn: str = "postgresql://localhost:5432/toolr",
        table_name: str = "tool_embeddings",
        dimension: int = 384,
    ) -> None:
        self._dsn = dsn
        self._table_name = table_name
        self._dimension = dimension
        self._pool = None

    async def initialize(self) -> None:
        """Create the database table and vector index if they don't exist.

        Call this once before using the store. It enables the pgvector
        extension and creates the embeddings table with an IVFFlat index.
        """
        try:
            import asyncpg
        except ImportError:
            raise ImportError(
                "asyncpg is required for PgVectorStore. "
                "Install it with: pip install toolr[pgvector]"
            )

        self._pool = await asyncpg.create_pool(self._dsn, min_size=2, max_size=10)

        async with self._pool.acquire() as conn:
            # Enable pgvector extension
            await conn.execute("CREATE EXTENSION IF NOT EXISTS vector;")

            # Create table
            await conn.execute(f"""
                CREATE TABLE IF NOT EXISTS {self._table_name} (
                    id TEXT PRIMARY KEY,
                    embedding vector({self._dimension}),
                    metadata JSONB DEFAULT '{{}}'::jsonb,
                    content TEXT DEFAULT ''
                );
            """)

            # Create IVFFlat index for approximate nearest neighbor search
            # Only create if enough rows exist (IVFFlat needs data)
            count = await conn.fetchval(
                f"SELECT COUNT(*) FROM {self._table_name}"
            )
            if count and count >= 100:
                await conn.execute(f"""
                    CREATE INDEX IF NOT EXISTS {self._table_name}_embedding_idx
                    ON {self._table_name}
                    USING ivfflat (embedding vector_cosine_ops)
                    WITH (lists = {max(1, count // 10)});
                """)

        logger.info(
            "PgVectorStore initialized: table=%s, dimension=%d",
            self._table_name,
            self._dimension,
        )

    async def _ensure_pool(self) -> None:
        """Ensure the connection pool is initialized."""
        if self._pool is None:
            await self.initialize()

    async def upsert(self, records: list[VectorRecord]) -> None:
        """Insert or update vector records.

        Uses PostgreSQL's ON CONFLICT ... DO UPDATE for upsert semantics.
        """
        await self._ensure_pool()
        assert self._pool is not None

        async with self._pool.acquire() as conn:
            for record in records:
                vec_str = "[" + ",".join(str(v) for v in record.vector) + "]"
                metadata_json = json.dumps(record.metadata)

                await conn.execute(
                    f"""
                    INSERT INTO {self._table_name} (id, embedding, metadata, content)
                    VALUES ($1, $2::vector, $3::jsonb, $4)
                    ON CONFLICT (id) DO UPDATE SET
                        embedding = EXCLUDED.embedding,
                        metadata = EXCLUDED.metadata,
                        content = EXCLUDED.content;
                    """,
                    record.id,
                    vec_str,
                    metadata_json,
                    record.text,
                )

        logger.debug("Upserted %d records to pgvector", len(records))

    async def search(
        self,
        vector: list[float],
        top_k: int = 10,
        filters: Optional[dict[str, Any]] = None,
    ) -> list[SearchResult]:
        """Search for similar vectors using cosine distance.

        Args:
            vector: Query embedding vector.
            top_k: Maximum results to return.
            filters: Optional metadata filters (JSONB key-value equality).

        Returns:
            List of SearchResult sorted by descending similarity.
        """
        await self._ensure_pool()
        assert self._pool is not None

        vec_str = "[" + ",".join(str(v) for v in vector) + "]"

        # Build filter clause
        where_clauses = []
        params: list[Any] = [vec_str, top_k]
        param_idx = 3

        if filters:
            for key, value in filters.items():
                if isinstance(value, list):
                    placeholders = []
                    for v in value:
                        placeholders.append(f"${param_idx}")
                        params.append(json.dumps(v))
                        param_idx += 1
                    where_clauses.append(
                        f"metadata->>'{key}' IN ({','.join(placeholders)})"
                    )
                else:
                    where_clauses.append(f"metadata->>'{key}' = ${param_idx}")
                    params.append(str(value))
                    param_idx += 1

        where_sql = ""
        if where_clauses:
            where_sql = "WHERE " + " AND ".join(where_clauses)

        query = f"""
            SELECT id, metadata, content,
                   1 - (embedding <=> $1::vector) AS similarity
            FROM {self._table_name}
            {where_sql}
            ORDER BY embedding <=> $1::vector
            LIMIT $2;
        """

        async with self._pool.acquire() as conn:
            rows = await conn.fetch(query, *params)

        results = []
        for row in rows:
            metadata = json.loads(row["metadata"]) if isinstance(row["metadata"], str) else dict(row["metadata"])
            results.append(SearchResult(
                id=row["id"],
                score=float(row["similarity"]),
                metadata=metadata,
                text=row["content"] or "",
            ))

        return results

    async def delete(self, ids: list[str]) -> None:
        """Delete records by their IDs."""
        await self._ensure_pool()
        assert self._pool is not None

        async with self._pool.acquire() as conn:
            await conn.execute(
                f"DELETE FROM {self._table_name} WHERE id = ANY($1::text[])",
                ids,
            )

    async def clear(self) -> None:
        """Remove all records from the table."""
        await self._ensure_pool()
        assert self._pool is not None

        async with self._pool.acquire() as conn:
            await conn.execute(f"TRUNCATE {self._table_name};")

    async def count(self) -> int:
        """Return the total number of stored vectors."""
        await self._ensure_pool()
        assert self._pool is not None

        async with self._pool.acquire() as conn:
            return await conn.fetchval(f"SELECT COUNT(*) FROM {self._table_name}")

    async def close(self) -> None:
        """Close the connection pool."""
        if self._pool:
            await self._pool.close()
            self._pool = None
