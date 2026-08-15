"""
mcplens.retrieval.semantic
~~~~~~~~~~~~~~~~~~~~~~~~

Semantic retrieval using vector store embeddings.
"""

from __future__ import annotations

import logging
from typing import Any, Optional

from mcplens.embeddings.base import EmbeddingProvider
from mcplens.stores.base import SearchResult, VectorStore

logger = logging.getLogger(__name__)


class SemanticRetriever:
    """Performs semantic search over tool embeddings.

    Wraps the vector store search with query embedding generation.

    Example::

        retriever = SemanticRetriever(
            embedding_provider=my_embeddings,
            vector_store=my_store,
        )
        results = await retriever.search("get pod logs", top_k=10)
    """

    def __init__(
        self,
        embedding_provider: EmbeddingProvider,
        vector_store: VectorStore,
    ) -> None:
        self._embeddings = embedding_provider
        self._store = vector_store

    async def search(
        self,
        query: str,
        top_k: int = 30,
        filters: Optional[dict[str, Any]] = None,
    ) -> list[SearchResult]:
        """Embed the query and search the vector store.

        Args:
            query: Search query text.
            top_k: Maximum number of results.
            filters: Optional metadata filters.

        Returns:
            List of SearchResult sorted by similarity.
        """
        query_vector = await self._embeddings.embed(query)
        results = await self._store.search(
            vector=query_vector,
            top_k=top_k,
            filters=filters,
        )
        logger.debug("Semantic search returned %d results", len(results))
        return results
