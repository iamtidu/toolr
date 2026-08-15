"""
mcplens.core.router
~~~~~~~~~~~~~~~~~

The main ToolRouter — the central entry point for ToolR.
Orchestrates the full retrieval pipeline: analyze → embed →
hybrid search → filter → graph expand → rerank → token optimize.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from typing import Any, Optional

from mcplens.analyzer.analyzer import QueryAnalyzer, QueryAnalysis
from mcplens.analyzer.entities import EntityExtractor
from mcplens.analyzer.intents import IntentClassifier
from mcplens.core.config import ToolRConfig
from mcplens.core.state import TaskState
from mcplens.embeddings.base import EmbeddingProvider
from mcplens.embeddings.simple import SimpleEmbedding
from mcplens.graph.dependencies import DependencyGraph
from mcplens.graph.graph import ToolRelationshipGraph
from mcplens.mcp.discovery import MCPClient, MCPToolDiscovery
from mcplens.mcp.proxy import MCPProxy, MCPExecutor
from mcplens.registry.models import NormalizedTool, ScoredTool, ToolMetadata
from mcplens.registry.normalizer import MetadataNormalizer
from mcplens.registry.registry import ToolRegistry
from mcplens.retrieval.bm25 import BM25Index
from mcplens.retrieval.filters import MetadataFilter
from mcplens.retrieval.hybrid import HybridRetriever
from mcplens.retrieval.reranker import Reranker
from mcplens.retrieval.semantic import SemanticRetriever
from mcplens.retrieval.token_optimizer import TokenOptimizer
from mcplens.stores.base import VectorRecord, VectorStore
from mcplens.stores.memory import InMemoryVectorStore

logger = logging.getLogger(__name__)


@dataclass
class RetrievalMetrics:
    """Observability metrics from a single retrieval call."""

    tools_available: int = 0
    tools_retrieved_initial: int = 0
    tools_after_filter: int = 0
    tools_after_rerank: int = 0
    tools_final: int = 0
    total_latency_ms: float = 0.0
    analysis_latency_ms: float = 0.0
    embedding_latency_ms: float = 0.0
    search_latency_ms: float = 0.0
    filter_latency_ms: float = 0.0
    rerank_latency_ms: float = 0.0
    estimated_tokens_saved: int = 0

    def summary(self) -> str:
        """Generate a human-readable metrics summary."""
        return (
            f"Available: {self.tools_available} → "
            f"Retrieved: {self.tools_retrieved_initial} → "
            f"Filtered: {self.tools_after_filter} → "
            f"Final: {self.tools_final} | "
            f"Latency: {self.total_latency_ms:.1f}ms | "
            f"Tokens saved: ~{self.estimated_tokens_saved}"
        )


class ToolRouter:
    """The main entry point for ToolR.

    Manages tool registration, indexing, and intelligent retrieval.
    Orchestrates the full pipeline from query analysis through
    hybrid search, filtering, graph expansion, reranking, and
    token optimization to return the minimum set of relevant tools.

    Args:
        config: ToolR configuration. Uses defaults if None.
        embedding_provider: Custom embedding provider. If None,
            uses SimpleEmbedding (zero-dependency fallback).
        vector_store: Custom vector store. If None, uses
            InMemoryVectorStore (no database required).
        query_analyzer: Custom query analyzer. If None, uses
            default IntentClassifier + EntityExtractor.

    Example::

        from mcplens import ToolRouter, ToolMetadata

        router = ToolRouter()

        # Register tools
        router.register_tool(ToolMetadata(
            name="get_pods",
            description="List Kubernetes pods",
            domain="kubernetes",
            resource="pod",
            operation="read",
            entities=["pod"],
            intents=["list", "find"],
        ))

        # Index all registered tools
        await router.index()

        # Retrieve relevant tools for a query
        tools = await router.retrieve("Show me all pods")
    """

    def __init__(
        self,
        config: ToolRConfig | None = None,
        embedding_provider: EmbeddingProvider | None = None,
        vector_store: VectorStore | None = None,
        query_analyzer: QueryAnalyzer | None = None,
    ) -> None:
        self._config = config or ToolRConfig()

        # Core components
        self._registry = ToolRegistry()
        self._normalizer = MetadataNormalizer()
        self._graph = ToolRelationshipGraph()
        self._dep_graph = DependencyGraph()
        self._proxy = MCPProxy()
        self._discovery = MCPToolDiscovery(
            auto_normalize=self._config.auto_normalize,
        )

        # Embedding and vector store
        self._embeddings = embedding_provider or SimpleEmbedding()
        self._vector_store = vector_store or InMemoryVectorStore()

        # BM25 keyword index
        self._bm25 = BM25Index()

        # Retrieval pipeline components
        self._semantic_retriever = SemanticRetriever(
            embedding_provider=self._embeddings,
            vector_store=self._vector_store,
        )
        self._hybrid_retriever = HybridRetriever(
            semantic_retriever=self._semantic_retriever,
            bm25_index=self._bm25,
            semantic_weight=self._config.semantic_weight,
            keyword_weight=self._config.keyword_weight,
            rrf_k=self._config.rrf_k,
        )
        self._metadata_filter = MetadataFilter(
            entity_boost=self._config.entity_boost,
            operation_boost=self._config.operation_boost,
            intent_boost=self._config.intent_boost,
            relationship_boost=self._config.relationship_boost,
        )
        self._reranker = Reranker()
        self._token_optimizer = TokenOptimizer(
            max_tools=self._config.max_tools,
            max_tokens=self._config.max_tool_tokens,
        )

        # Query analyzer
        self._analyzer = query_analyzer or QueryAnalyzer()

        # State
        self._indexed = False
        self._last_metrics: RetrievalMetrics | None = None

    # ─── Properties ───────────────────────────────────────────────

    @property
    def registry(self) -> ToolRegistry:
        """Access the tool registry."""
        return self._registry

    @property
    def graph(self) -> ToolRelationshipGraph:
        """Access the relationship graph."""
        return self._graph

    @property
    def dependency_graph(self) -> DependencyGraph:
        """Access the dependency graph."""
        return self._dep_graph

    @property
    def proxy(self) -> MCPProxy:
        """Access the MCP proxy."""
        return self._proxy

    @property
    def analyzer(self) -> QueryAnalyzer:
        """Access the query analyzer."""
        return self._analyzer

    @property
    def last_metrics(self) -> RetrievalMetrics | None:
        """Metrics from the most recent retrieval call."""
        return self._last_metrics

    @property
    def config(self) -> ToolRConfig:
        """Access the configuration."""
        return self._config

    # ─── Tool Registration ────────────────────────────────────────

    def register_tool(self, tool: ToolMetadata) -> None:
        """Register a single tool with optional auto-normalization.

        If ``config.auto_normalize`` is True, missing metadata fields
        (domain, resource, operation, intents, entities) are automatically
        inferred from the tool name and description.

        Args:
            tool: Tool metadata to register.
        """
        if self._config.auto_normalize:
            tool = self._normalizer.normalize(tool)

        self._registry.add(tool)

        # Add to relationship graph
        self._graph.add_tool(tool)

        # Add dependencies
        if tool.dependencies:
            self._dep_graph.add(tool.name, tool.dependencies)

        # Auto-add entities to the analyzer's vocabulary
        for entity in tool.entities:
            self._analyzer.entity_extractor.add_entity(entity, [entity])

        self._indexed = False

    def register_tools(self, tools: list[ToolMetadata]) -> None:
        """Register multiple tools at once."""
        for tool in tools:
            self.register_tool(tool)

    async def register_mcp(
        self,
        name: str,
        client: Any,
    ) -> list[ToolMetadata]:
        """Discover and register all tools from an MCP server.

        Calls ``tools/list`` on the MCP server, normalizes the
        discovered tools, and registers them in the registry.

        Args:
            name: Server name identifier.
            client: MCP client with a ``list_tools()`` method.

        Returns:
            List of discovered and registered ToolMetadata.
        """
        tools = await self._discovery.discover(
            client=client,
            server_name=name,
        )

        for tool in tools:
            self.register_tool(tool)

        # Register proxy routing
        if isinstance(client, MCPExecutor):
            self._proxy.register_server(name, client)
            self._proxy.register_tools(
                [t.name for t in tools],
                name,
            )

        self._indexed = False

        logger.info(
            "Registered %d tools from MCP server '%s'",
            len(tools),
            name,
        )

        return tools

    # ─── Indexing ─────────────────────────────────────────────────

    async def index(self) -> None:
        """Build the search index for all registered tools.

        Creates embeddings and indexes all tools in the vector store
        and BM25 index. Must be called after registering tools and
        before retrieval.

        This method is idempotent — calling it multiple times
        rebuilds the index from scratch.
        """
        tools = self._registry.list_all()
        if not tools:
            logger.warning("No tools registered — nothing to index")
            return

        logger.info("Indexing %d tools...", len(tools))
        start = time.perf_counter()

        # Clear existing indices
        await self._vector_store.clear()
        self._bm25.clear()

        # Generate searchable documents
        documents: dict[str, str] = {}
        for tool in tools:
            doc_text = tool.to_searchable_document()
            documents[tool.name] = doc_text

        # Create embeddings in batch
        doc_texts = list(documents.values())
        doc_ids = list(documents.keys())

        embeddings = await self._embeddings.embed_batch(doc_texts)

        # Upsert into vector store
        records = []
        for tool_name, embedding, doc_text in zip(doc_ids, embeddings, doc_texts):
            tool = self._registry.get(tool_name)
            metadata = {}
            if tool:
                metadata = {
                    "domain": tool.domain,
                    "resource": tool.resource,
                    "operation": tool.operation,
                    "server": tool.server,
                    "risk": tool.risk,
                    "entities": tool.entities,
                }

            records.append(VectorRecord(
                id=tool_name,
                vector=embedding,
                metadata=metadata,
                text=doc_text,
            ))

        await self._vector_store.upsert(records)

        # Build BM25 index
        self._bm25.add_many(documents)

        elapsed = (time.perf_counter() - start) * 1000
        self._indexed = True

        logger.info(
            "Indexed %d tools in %.1fms",
            len(tools),
            elapsed,
        )

    # ─── Retrieval ────────────────────────────────────────────────

    async def retrieve(
        self,
        query: str,
        user_permissions: list[str] | None = None,
        exclude_tools: list[str] | None = None,
        max_tools: int | None = None,
    ) -> list[NormalizedTool]:
        """Retrieve the minimum set of relevant tools for a query.

        This is the core method of ToolR. It runs the full retrieval
        pipeline:

        1. Analyze query (intent, entities, relationships)
        2. Hybrid search (semantic + BM25 + RRF)
        3. Metadata filtering (entity, operation, permission)
        4. Graph expansion (relationship-based discovery)
        5. Reranking (multi-signal weighted scoring)
        6. Token optimization (budget-aware selection)

        Args:
            query: Natural language query describing the task.
            user_permissions: Optional list of user permissions
                for permission-based filtering.
            exclude_tools: Optional tool names to exclude
                (e.g. already-executed tools in multi-step sessions).
            max_tools: Override the default max_tools limit.

        Returns:
            List of NormalizedTool — only these should be sent to the LLM.
        """
        if not self._indexed:
            await self.index()

        total_start = time.perf_counter()
        metrics = RetrievalMetrics(tools_available=self._registry.count)

        # ── Step 1: Query Analysis ──
        t0 = time.perf_counter()
        analysis = self._analyzer.analyze(query)
        metrics.analysis_latency_ms = (time.perf_counter() - t0) * 1000

        logger.debug(
            "Query analysis: intents=%s, entities=%s, operation=%s",
            analysis.intents,
            analysis.entities,
            analysis.operation,
        )

        # ── Step 2: Hybrid Search ──
        t0 = time.perf_counter()
        hybrid_results = await self._hybrid_retriever.search(
            query=query,
            search_text=analysis.search_text,
            top_k=self._config.top_k_candidates,
        )
        metrics.search_latency_ms = (time.perf_counter() - t0) * 1000
        metrics.tools_retrieved_initial = len(hybrid_results)

        # Convert to ScoredTool objects
        candidates: list[ScoredTool] = []
        for result in hybrid_results:
            tool = self._registry.get(result.id)
            if not tool:
                continue

            # Skip excluded tools
            if exclude_tools and tool.name in exclude_tools:
                continue

            candidates.append(ScoredTool(
                tool=tool,
                score=result.score,
                semantic_score=result.semantic_score,
                keyword_score=result.keyword_score,
            ))

        # ── Step 3: Metadata Filtering ──
        t0 = time.perf_counter()
        candidates = self._metadata_filter.apply(
            candidates,
            analysis,
            user_permissions=user_permissions,
        )
        metrics.filter_latency_ms = (time.perf_counter() - t0) * 1000
        metrics.tools_after_filter = len(candidates)

        # ── Step 4: Graph Expansion ──
        all_tool_dict = {t.name: t for t in self._registry.list_all()}
        candidates = self._graph.expand(
            candidates,
            analysis,
            all_tools=all_tool_dict,
        )

        # ── Step 5: Reranking ──
        t0 = time.perf_counter()
        effective_max = max_tools or self._config.max_tools
        candidates = self._reranker.rerank(
            candidates,
            top_k=effective_max * 2,  # Over-retrieve for token optimizer
        )
        metrics.rerank_latency_ms = (time.perf_counter() - t0) * 1000
        metrics.tools_after_rerank = len(candidates)

        # ── Step 6: Token Optimization ──
        optimizer = TokenOptimizer(
            max_tools=effective_max,
            max_tokens=self._config.max_tool_tokens,
            min_score_threshold=self._config.min_score_threshold,
            min_score_ratio=self._config.min_score_ratio,
        )
        selected = optimizer.select(candidates)
        metrics.tools_final = len(selected)

        # ── Step 7: Dependency Expansion ──
        selected_names = [s.tool.name for s in selected]
        expanded_names = self._dep_graph.expand_tools(selected_names)

        # ── Compute metrics ──
        total_available_tokens = sum(
            t.estimate_tokens() for t in self._registry.list_all()
        )
        selected_tokens = sum(s.tool.estimate_tokens() for s in selected)
        metrics.estimated_tokens_saved = total_available_tokens - selected_tokens
        metrics.total_latency_ms = (time.perf_counter() - total_start) * 1000
        self._last_metrics = metrics

        logger.info("Retrieval: %s", metrics.summary())

        # Build final list of NormalizedTool objects in topological order (dependencies first)
        final_tools: list[NormalizedTool] = []
        already_added: set[str] = set()

        for name in expanded_names:
            if name not in already_added:
                already_added.add(name)
                tool_meta = self._registry.get(name)
                if tool_meta:
                    final_tools.append(NormalizedTool.from_tool_metadata(tool_meta))

        return final_tools

    async def retrieve_with_analysis(
        self,
        query: str,
        user_permissions: list[str] | None = None,
    ) -> tuple[list[NormalizedTool], QueryAnalysis, RetrievalMetrics]:
        """Retrieve tools and also return the analysis and metrics.

        Useful for debugging and observability.

        Returns:
            Tuple of (tools, analysis, metrics).
        """
        analysis = self._analyzer.analyze(query)
        tools = await self.retrieve(query, user_permissions)
        metrics = self._last_metrics or RetrievalMetrics()
        return tools, analysis, metrics

    # ─── Session ──────────────────────────────────────────────────

    def create_session(
        self,
        query: str,
        user_permissions: list[str] | None = None,
    ):
        """Create a multi-step retrieval session.

        Sessions track task state across multiple retrieval rounds,
        enabling dynamic tool discovery.

        Args:
            query: The initial user query.
            user_permissions: Optional user permissions.

        Returns:
            A Session object.
        """
        from mcplens.runtime.session import Session
        return Session(
            router=self,
            query=query,
            user_permissions=user_permissions,
        )

    # ─── Utilities ────────────────────────────────────────────────

    def get_stats(self) -> dict[str, Any]:
        """Get statistics about the current router state."""
        return {
            "total_tools": self._registry.count,
            "domains": list(self._registry.get_all_domains()),
            "entities": list(self._registry.get_all_entities()),
            "indexed": self._indexed,
            "config": {
                "max_tools": self._config.max_tools,
                "max_tool_tokens": self._config.max_tool_tokens,
                "semantic_weight": self._config.semantic_weight,
                "keyword_weight": self._config.keyword_weight,
                "vector_store": self._config.vector_store,
                "embedding_model": self._config.embedding_model,
            },
        }

    async def close(self) -> None:
        """Clean up resources (e.g. close database connections)."""
        if hasattr(self._vector_store, "close"):
            await self._vector_store.close()
