"""
mcplens.embeddings.simple
~~~~~~~~~~~~~~~~~~~~~~~

Zero-dependency TF-IDF style embedding provider for quick-start usage.
No external model downloads required.
"""

from __future__ import annotations

import hashlib
import math
import re
from collections import Counter

from mcplens.embeddings.base import EmbeddingProvider

# Default dimension for simple embeddings
_DEFAULT_DIM = 256


class SimpleEmbedding(EmbeddingProvider):
    """A lightweight, zero-dependency embedding provider.

    Uses a hash-based bag-of-words approach to produce fixed-dimension
    vectors. Good enough for small tool sets (< 100 tools) and local
    development. For production, use ``SentenceTransformerEmbedding``.

    The embedding captures word frequency and position information
    using deterministic hashing — no model download needed.

    Args:
        dimension: Size of the output embedding vector.

    Example::

        embedding = SimpleEmbedding(dimension=256)
        vec = await embedding.embed("get pod logs kubernetes")
    """

    def __init__(self, dimension: int = _DEFAULT_DIM) -> None:
        self._dimension = dimension

    @property
    def dimension(self) -> int:
        return self._dimension

    async def embed(self, text: str) -> list[float]:
        """Produce a hash-based embedding vector for the given text."""
        tokens = self._tokenize(text)
        if not tokens:
            return [0.0] * self._dimension

        # Build a frequency vector using hash projection
        vector = [0.0] * self._dimension
        token_counts = Counter(tokens)
        total = sum(token_counts.values())

        # Common stop words and generic action verbs to downweight in embeddings
        common_words = {
            "a", "an", "the", "is", "are", "was", "were", "in", "on", "at", "to", "for",
            "with", "from", "by", "of", "and", "or", "how", "what", "why", "where", "which",
            "who", "show", "list", "get", "fetch", "find", "all", "me", "my", "your", "some",
            "any", "do", "does", "did", "have", "has", "had", "be", "been", "being", "it",
            "this", "that", "these", "those", "can", "could", "should", "would", "please"
        }

        for token, count in token_counts.items():
            # Deterministic hash to a bucket
            bucket = self._hash_to_bucket(token)
            # Downweight generic common words so domain content words dominate
            weight = 0.15 if token in common_words else 1.0
            # TF component: log-scaled frequency
            tf = (1.0 + math.log(count)) * weight
            # Use hash sign for random sign projection
            sign = 1.0 if self._hash_sign(token) else -1.0
            vector[bucket] += sign * tf / total

        # Also add bigrams for basic phrase awareness
        for i in range(len(tokens) - 1):
            bigram = f"{tokens[i]}_{tokens[i + 1]}"
            bucket = self._hash_to_bucket(bigram)
            sign = 1.0 if self._hash_sign(bigram) else -1.0
            vector[bucket] += sign * 0.5 / total

        # L2 normalize
        norm = math.sqrt(sum(v * v for v in vector))
        if norm > 0:
            vector = [v / norm for v in vector]

        return vector

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Embed multiple texts."""
        return [await self.embed(text) for text in texts]

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        """Simple whitespace + punctuation tokenizer with lowercasing."""
        text = text.lower()
        tokens = re.findall(r"[a-z0-9]+", text)
        return tokens

    def _hash_to_bucket(self, token: str) -> int:
        """Map a token to a vector bucket index via SHA-256."""
        h = hashlib.sha256(token.encode()).hexdigest()
        return int(h[:8], 16) % self._dimension

    @staticmethod
    def _hash_sign(token: str) -> bool:
        """Determine sign via hash for random projection."""
        h = hashlib.md5(token.encode()).hexdigest()
        return int(h[0], 16) % 2 == 0
