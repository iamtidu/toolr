"""
mcplens.embeddings.sentence_transformers
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Embedding provider using the ``sentence-transformers`` library.
Install with: ``pip install toolr[sentence-transformers]``
"""

from __future__ import annotations

from typing import Optional

from mcplens.embeddings.base import EmbeddingProvider


class SentenceTransformerEmbedding(EmbeddingProvider):
    """High-quality local embedding using sentence-transformers models.

    This is the recommended embedding provider for production use.
    It runs locally — no API calls, no data leaves your machine.

    Args:
        model_name: HuggingFace model identifier.
            Default: ``all-MiniLM-L6-v2`` (fast, 384 dimensions).
            Alternative: ``BAAI/bge-small-en-v1.5`` (better quality, 384 dim).
        device: Torch device ('cpu', 'cuda', 'mps'). None = auto-detect.

    Example::

        embedding = SentenceTransformerEmbedding("BAAI/bge-small-en-v1.5")
        vec = await embedding.embed("get kubernetes pod logs")
    """

    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        device: Optional[str] = None,
    ) -> None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            raise ImportError(
                "sentence-transformers is required for SentenceTransformerEmbedding. "
                "Install it with: pip install toolr[sentence-transformers]"
            )

        self._model = SentenceTransformer(model_name, device=device)
        self._dimension = self._model.get_sentence_embedding_dimension()

    @property
    def dimension(self) -> int:
        return self._dimension

    async def embed(self, text: str) -> list[float]:
        """Embed a single text using the sentence-transformer model."""
        vector = self._model.encode(text, normalize_embeddings=True)
        return vector.tolist()

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Embed multiple texts in a single batched call."""
        vectors = self._model.encode(
            texts,
            normalize_embeddings=True,
            batch_size=32,
        )
        return [v.tolist() for v in vectors]
