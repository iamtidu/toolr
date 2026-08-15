"""
mcplens.retrieval.bm25
~~~~~~~~~~~~~~~~~~~~

Pure Python BM25 (Okapi BM25) keyword search implementation.
No external dependencies required.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field


@dataclass
class BM25Result:
    """A single BM25 search result."""

    id: str
    score: float


class BM25Index:
    """Okapi BM25 keyword search index.

    Provides lexical retrieval to complement semantic search.
    BM25 is especially effective at matching exact tool names,
    entity keywords, and domain-specific terms that embedding
    models may not capture well.

    Args:
        k1: Term frequency saturation parameter. Default 1.5.
        b: Document length normalization. Default 0.75.

    Example::

        index = BM25Index()
        index.add("tool_1", "get group jobs returns jobs for a group")
        index.add("tool_2", "delete kafka topic removes a topic")

        results = index.search("jobs in groups", top_k=5)
    """

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self._k1 = k1
        self._b = b
        self._docs: dict[str, list[str]] = {}
        self._doc_lengths: dict[str, int] = {}
        self._avg_doc_length: float = 0.0
        self._df: dict[str, int] = {}  # document frequency per term
        self._n_docs: int = 0

    def add(self, doc_id: str, text: str) -> None:
        """Add a document to the index.

        Args:
            doc_id: Unique document identifier (usually tool name).
            text: Full text content of the document.
        """
        tokens = self._tokenize(text)
        self._docs[doc_id] = tokens
        self._doc_lengths[doc_id] = len(tokens)

        # Update document frequency
        unique_tokens = set(tokens)
        for token in unique_tokens:
            self._df[token] = self._df.get(token, 0) + 1

        self._n_docs = len(self._docs)
        self._avg_doc_length = (
            sum(self._doc_lengths.values()) / self._n_docs
            if self._n_docs > 0
            else 0.0
        )

    def add_many(self, documents: dict[str, str]) -> None:
        """Add multiple documents at once.

        Args:
            documents: Mapping of doc_id -> text.
        """
        for doc_id, text in documents.items():
            tokens = self._tokenize(text)
            self._docs[doc_id] = tokens
            self._doc_lengths[doc_id] = len(tokens)

            unique_tokens = set(tokens)
            for token in unique_tokens:
                self._df[token] = self._df.get(token, 0) + 1

        self._n_docs = len(self._docs)
        self._avg_doc_length = (
            sum(self._doc_lengths.values()) / self._n_docs
            if self._n_docs > 0
            else 0.0
        )

    def remove(self, doc_id: str) -> None:
        """Remove a document from the index."""
        if doc_id not in self._docs:
            return

        tokens = self._docs[doc_id]
        unique_tokens = set(tokens)
        for token in unique_tokens:
            self._df[token] = max(0, self._df.get(token, 1) - 1)

        del self._docs[doc_id]
        del self._doc_lengths[doc_id]

        self._n_docs = len(self._docs)
        self._avg_doc_length = (
            sum(self._doc_lengths.values()) / self._n_docs
            if self._n_docs > 0
            else 0.0
        )

    def search(self, query: str, top_k: int = 10) -> list[BM25Result]:
        """Search the index using BM25 scoring.

        Args:
            query: Search query text.
            top_k: Maximum number of results.

        Returns:
            List of BM25Result sorted by descending score.
        """
        if not self._docs:
            return []

        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []

        scores: dict[str, float] = {}

        for token in query_tokens:
            if token not in self._df:
                continue

            # IDF component
            df = self._df[token]
            idf = math.log(
                (self._n_docs - df + 0.5) / (df + 0.5) + 1.0
            )

            for doc_id, doc_tokens in self._docs.items():
                # Term frequency in this document
                tf = Counter(doc_tokens)[token]
                if tf == 0:
                    continue

                doc_len = self._doc_lengths[doc_id]

                # BM25 score component
                numerator = tf * (self._k1 + 1)
                denominator = tf + self._k1 * (
                    1 - self._b + self._b * doc_len / self._avg_doc_length
                )

                score = idf * numerator / denominator
                scores[doc_id] = scores.get(doc_id, 0.0) + score

        # Sort by score descending
        sorted_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [
            BM25Result(id=doc_id, score=score)
            for doc_id, score in sorted_results[:top_k]
        ]

    def clear(self) -> None:
        """Remove all documents from the index."""
        self._docs.clear()
        self._doc_lengths.clear()
        self._df.clear()
        self._n_docs = 0
        self._avg_doc_length = 0.0

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        """Simple whitespace + punctuation tokenizer with lowercasing."""
        return re.findall(r"[a-z0-9]+", text.lower())
