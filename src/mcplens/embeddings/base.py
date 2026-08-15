"""
mcplens.embeddings.base
~~~~~~~~~~~~~~~~~~~~~

Abstract base class for embedding providers.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class EmbeddingProvider(ABC):
    """Abstract base for all embedding providers.

    Subclass this to integrate any embedding model or API.
    ToolR ships with a zero-dependency ``SimpleEmbedding``
    and an optional ``SentenceTransformerEmbedding``.

    Example::

        class MyEmbedding(EmbeddingProvider):
            async def embed(self, text: str) -> list[float]:
                return my_model.encode(text).tolist()
    """

    @abstractmethod
    async def embed(self, text: str) -> list[float]:
        """Produce an embedding vector for a single text."""
        ...

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Produce embeddings for multiple texts.

        Default implementation calls ``embed()`` sequentially.
        Override for batched / parallelized implementations.
        """
        return [await self.embed(text) for text in texts]

    @property
    def dimension(self) -> int:
        """Return the dimensionality of the embedding vectors.

        Subclasses should override this if the dimension is known
        ahead of time (avoids needing a probe call).
        """
        raise NotImplementedError(
            "Override `dimension` or call embed() to determine it."
        )
