"""
ToolR — Tool Intelligence & Context Optimization Library

A model-agnostic, MCP-compatible tool intelligence and retrieval library
that uses RAG, hybrid search, metadata filtering, and reranking to expose
only the minimum set of relevant tools to an LLM.
"""

from toolr.core.router import ToolRouter
from toolr.core.config import ToolRConfig
from toolr.core.state import TaskState
from toolr.registry.models import ToolMetadata, NormalizedTool
from toolr.embeddings.base import EmbeddingProvider
from toolr.stores.base import VectorStore
from toolr.analyzer.analyzer import QueryAnalyzer, QueryAnalysis

__version__ = "0.1.0"

__all__ = [
    "ToolRouter",
    "ToolRConfig",
    "TaskState",
    "ToolMetadata",
    "NormalizedTool",
    "EmbeddingProvider",
    "VectorStore",
    "QueryAnalyzer",
    "QueryAnalysis",
]
