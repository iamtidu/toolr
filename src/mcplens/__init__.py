"""
ToolR — Tool Intelligence & Context Optimization Library

A model-agnostic, MCP-compatible tool intelligence and retrieval library
that uses RAG, hybrid search, metadata filtering, and reranking to expose
only the minimum set of relevant tools to an LLM.
"""

from mcplens.core.router import ToolRouter
from mcplens.core.config import ToolRConfig, MCPLensConfig
from mcplens.core.state import TaskState
from mcplens.registry.models import ToolMetadata, NormalizedTool
from mcplens.embeddings.base import EmbeddingProvider
from mcplens.stores.base import VectorStore
from mcplens.analyzer.analyzer import QueryAnalyzer, QueryAnalysis

__version__ = "0.1.0"

__all__ = [
    "ToolRouter",
    "ToolRConfig",
    "MCPLensConfig",
    "TaskState",
    "ToolMetadata",
    "NormalizedTool",
    "EmbeddingProvider",
    "VectorStore",
    "QueryAnalyzer",
    "QueryAnalysis",
]
