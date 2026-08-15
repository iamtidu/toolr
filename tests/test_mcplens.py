"""
Tests for the ToolR library — end-to-end retrieval pipeline.
"""

import asyncio
import pytest

from mcplens import ToolRouter, ToolRConfig, ToolMetadata, NormalizedTool
from mcplens.analyzer.analyzer import QueryAnalyzer
from mcplens.analyzer.entities import EntityExtractor
from mcplens.analyzer.intents import IntentClassifier
from mcplens.registry.registry import ToolRegistry
from mcplens.registry.normalizer import MetadataNormalizer
from mcplens.registry.models import ScoredTool
from mcplens.retrieval.bm25 import BM25Index
from mcplens.retrieval.filters import MetadataFilter
from mcplens.retrieval.reranker import Reranker
from mcplens.retrieval.token_optimizer import TokenOptimizer
from mcplens.graph.graph import ToolRelationshipGraph
from mcplens.graph.dependencies import DependencyGraph
from mcplens.embeddings.simple import SimpleEmbedding
from mcplens.stores.memory import InMemoryVectorStore
from mcplens.stores.base import VectorRecord
from mcplens.core.state import TaskState
from mcplens.mcp.proxy import MCPProxy


# ──────────────────────────────────────────────────────────────
# Fixtures
# ──────────────────────────────────────────────────────────────

SAMPLE_TOOLS = [
    ToolMetadata(
        name="get_jobs",
        server="jobs-mcp",
        description="Returns all jobs",
        domain="jobs",
        resource="job",
        operation="read",
        intents=["list", "find"],
        entities=["job"],
    ),
    ToolMetadata(
        name="get_group_jobs",
        server="jobs-mcp",
        description="Returns jobs associated with a group",
        domain="jobs",
        resource="job",
        operation="read",
        intents=["list", "count", "find"],
        entities=["job", "group"],
        relationships=["job_belongs_to_group"],
    ),
    ToolMetadata(
        name="create_job",
        server="jobs-mcp",
        description="Creates a new job",
        domain="jobs",
        resource="job",
        operation="write",
        intents=["create"],
        entities=["job"],
    ),
    ToolMetadata(
        name="delete_job",
        server="jobs-mcp",
        description="Deletes a job by ID",
        domain="jobs",
        resource="job",
        operation="delete",
        intents=["delete", "remove"],
        entities=["job"],
    ),
    ToolMetadata(
        name="get_devices",
        server="devices-mcp",
        description="Returns all devices",
        domain="devices",
        resource="device",
        operation="read",
        intents=["list", "find"],
        entities=["device"],
    ),
    ToolMetadata(
        name="get_groups",
        server="groups-mcp",
        description="Returns all groups",
        domain="groups",
        resource="group",
        operation="read",
        intents=["list", "find"],
        entities=["group"],
    ),
    ToolMetadata(
        name="add_job_to_group",
        server="jobs-mcp",
        description="Adds a job to a group",
        domain="jobs",
        resource="job",
        operation="write",
        intents=["create", "add"],
        entities=["job", "group"],
        relationships=["job_belongs_to_group"],
    ),
    ToolMetadata(
        name="delete_kafka_topic",
        server="kafka-mcp",
        description="Deletes a Kafka topic",
        domain="kafka",
        resource="topic",
        operation="delete",
        intents=["delete", "remove"],
        entities=["topic", "kafka"],
        risk="high",
    ),
    ToolMetadata(
        name="get_consumer_lag",
        server="kafka-mcp",
        description="Returns consumer lag for a Kafka consumer group",
        domain="kafka",
        resource="consumer",
        operation="read",
        intents=["list", "find", "count"],
        entities=["consumer", "kafka"],
    ),
    ToolMetadata(
        name="get_pod_logs",
        server="kubernetes-mcp",
        description="Returns logs for a Kubernetes pod",
        domain="kubernetes",
        resource="pod",
        operation="read",
        intents=["list", "find"],
        entities=["pod", "log"],
    ),
    ToolMetadata(
        name="get_pods",
        server="kubernetes-mcp",
        description="Lists all pods in a namespace",
        domain="kubernetes",
        resource="pod",
        operation="read",
        intents=["list", "find"],
        entities=["pod"],
    ),
    ToolMetadata(
        name="restart_service",
        server="kubernetes-mcp",
        description="Restarts a Kubernetes service deployment",
        domain="kubernetes",
        resource="service",
        operation="admin",
        intents=["restart"],
        entities=["service"],
        risk="medium",
    ),
]


# ──────────────────────────────────────────────────────────────
# Unit Tests
# ──────────────────────────────────────────────────────────────

class TestIntentClassifier:
    def test_count_intent(self):
        classifier = IntentClassifier()
        intents = classifier.classify("How many jobs are there?")
        assert "count" in intents

    def test_list_intent(self):
        classifier = IntentClassifier()
        intents = classifier.classify("Show me all devices")
        assert "list" in intents

    def test_delete_intent(self):
        classifier = IntentClassifier()
        intents = classifier.classify("Delete the old topic")
        assert "delete" in intents

    def test_create_intent(self):
        classifier = IntentClassifier()
        intents = classifier.classify("Create a new job for deployment")
        assert "create" in intents

    def test_diagnose_intent(self):
        classifier = IntentClassifier()
        intents = classifier.classify("Why is the payment service failing?")
        assert "diagnose" in intents

    def test_operation_from_intent(self):
        classifier = IntentClassifier()
        assert classifier.get_operation(["count"]) == "read"
        assert classifier.get_operation(["create"]) == "write"
        assert classifier.get_operation(["delete"]) == "delete"
        assert classifier.get_operation(["restart"]) == "admin"

    def test_empty_query(self):
        classifier = IntentClassifier()
        intents = classifier.classify("")
        assert intents == []


class TestEntityExtractor:
    def test_extract_job(self):
        extractor = EntityExtractor()
        entities = extractor.extract_entities("How many jobs are there?")
        assert "job" in entities

    def test_extract_multiple(self):
        extractor = EntityExtractor()
        entities = extractor.extract_entities("Jobs in groups")
        assert "job" in entities
        assert "group" in entities

    def test_extract_relationships(self):
        extractor = EntityExtractor()
        rels = extractor.extract_relationships(["job", "group"])
        assert "job_belongs_to_group" in rels

    def test_custom_entity(self):
        extractor = EntityExtractor()
        extractor.add_entity("workflow", ["workflow", "workflows", "pipeline"])
        entities = extractor.extract_entities("Show me all workflows")
        assert "workflow" in entities

    def test_no_entities(self):
        extractor = EntityExtractor()
        entities = extractor.extract_entities("Hello world")
        assert len(entities) == 0


class TestQueryAnalyzer:
    def test_full_analysis(self):
        analyzer = QueryAnalyzer()
        analysis = analyzer.analyze(
            "How many jobs do I have which are added to some groups?"
        )
        assert "count" in analysis.intents
        assert "job" in analysis.entities
        assert "group" in analysis.entities
        assert "job_belongs_to_group" in analysis.relationships
        assert analysis.operation == "read"

    def test_delete_analysis(self):
        analyzer = QueryAnalyzer()
        analysis = analyzer.analyze("Delete the old Kafka topic")
        assert "delete" in analysis.intents
        assert analysis.operation == "delete"

    def test_search_text_enriched(self):
        analyzer = QueryAnalyzer()
        analysis = analyzer.analyze("Show me all pods")
        assert "pod" in analysis.search_text.lower()


class TestBM25Index:
    def test_basic_search(self):
        index = BM25Index()
        index.add("doc1", "get group jobs returns jobs for a group")
        index.add("doc2", "delete kafka topic removes a topic")
        index.add("doc3", "get devices returns all devices")

        results = index.search("jobs in groups", top_k=3)
        assert len(results) > 0
        assert results[0].id == "doc1"

    def test_empty_index(self):
        index = BM25Index()
        results = index.search("test query")
        assert results == []

    def test_remove_document(self):
        index = BM25Index()
        index.add("doc1", "hello world")
        index.remove("doc1")
        results = index.search("hello")
        assert len(results) == 0


class TestMetadataNormalizer:
    def test_normalize_get_operation(self):
        normalizer = MetadataNormalizer()
        tool = ToolMetadata(name="get_group_jobs", description="Returns jobs")
        result = normalizer.normalize(tool)
        assert result.operation == "read"

    def test_normalize_delete_operation(self):
        normalizer = MetadataNormalizer()
        tool = ToolMetadata(name="delete_user", description="Deletes a user")
        result = normalizer.normalize(tool)
        assert result.operation == "delete"

    def test_normalize_entities(self):
        normalizer = MetadataNormalizer()
        tool = ToolMetadata(name="get_group_jobs", description="Returns jobs")
        result = normalizer.normalize(tool)
        assert "group" in result.entities
        assert "job" in result.entities

    def test_normalize_preserves_existing(self):
        normalizer = MetadataNormalizer()
        tool = ToolMetadata(
            name="get_pods",
            operation="read",
            entities=["custom_entity"],
        )
        result = normalizer.normalize(tool)
        assert result.operation == "read"
        assert result.entities == ["custom_entity"]


class TestToolRegistry:
    def test_add_and_get(self):
        registry = ToolRegistry()
        tool = ToolMetadata(name="test_tool", description="test")
        registry.add(tool)
        assert registry.get("test_tool") is not None
        assert registry.count == 1

    def test_remove(self):
        registry = ToolRegistry()
        registry.add(ToolMetadata(name="test", description="test"))
        assert registry.remove("test") is True
        assert registry.get("test") is None

    def test_list_by_domain(self):
        registry = ToolRegistry()
        registry.add(ToolMetadata(name="t1", domain="kafka"))
        registry.add(ToolMetadata(name="t2", domain="k8s"))
        result = registry.list_by_domain("kafka")
        assert len(result) == 1
        assert result[0].name == "t1"


class TestToolRelationshipGraph:
    def test_add_and_find(self):
        graph = ToolRelationshipGraph()
        tool = ToolMetadata(
            name="get_group_jobs",
            entities=["job", "group"],
            relationships=["job_belongs_to_group"],
        )
        graph.add_tool(tool)
        related = graph.get_related_tools(["job", "group"])
        assert "get_group_jobs" in related

    def test_relationship_lookup(self):
        graph = ToolRelationshipGraph()
        graph.add_tool(ToolMetadata(
            name="get_group_jobs",
            entities=["job", "group"],
            relationships=["job_belongs_to_group"],
        ))
        related = graph.get_related_tools(
            [], relationships=["job_belongs_to_group"]
        )
        assert "get_group_jobs" in related


class TestDependencyGraph:
    def test_dependency_chain(self):
        deps = DependencyGraph()
        deps.add("create_jira", ["get_pod_logs"])
        deps.add("get_pod_logs", ["get_pods"])

        chain = deps.get_dependency_chain("create_jira")
        assert chain.index("get_pods") < chain.index("get_pod_logs")
        assert chain.index("get_pod_logs") < chain.index("create_jira")

    def test_expand_tools(self):
        deps = DependencyGraph()
        deps.add("tool_c", ["tool_b"])
        deps.add("tool_b", ["tool_a"])

        expanded = deps.expand_tools(["tool_c"])
        assert "tool_a" in expanded
        assert "tool_b" in expanded
        assert "tool_c" in expanded


class TestTokenOptimizer:
    def test_respects_max_tools(self):
        optimizer = TokenOptimizer(max_tools=2, max_tokens=100000)
        candidates = [
            ScoredTool(tool=ToolMetadata(name=f"tool_{i}", description="x"), score=1.0)
            for i in range(10)
        ]
        selected = optimizer.select(candidates)
        assert len(selected) <= 2

    def test_respects_token_budget(self):
        optimizer = TokenOptimizer(max_tools=10, max_tokens=50)
        candidates = [
            ScoredTool(
                tool=ToolMetadata(
                    name=f"tool_{i}",
                    description="A" * 200,  # ~50+ tokens each
                ),
                score=1.0,
            )
            for i in range(5)
        ]
        selected = optimizer.select(candidates)
        # Should be limited by token budget
        assert len(selected) < 5


class TestReranker:
    def test_rerank_ordering(self):
        reranker = Reranker()
        candidates = [
            ScoredTool(
                tool=ToolMetadata(name="low", description=""),
                semantic_score=0.1,
                keyword_score=0.1,
            ),
            ScoredTool(
                tool=ToolMetadata(name="high", description=""),
                semantic_score=0.9,
                keyword_score=0.9,
                entity_score=1.0,
            ),
        ]
        result = reranker.rerank(candidates, top_k=2)
        assert result[0].tool.name == "high"


class TestTaskState:
    def test_update_after_execution(self):
        state = TaskState(original_query="test")
        state.update_after_execution("tool_1", "result_1", success=True)
        assert "tool_1" in state.executed_tools
        assert "result_1" in state.observations

    def test_failed_execution(self):
        state = TaskState()
        state.update_after_execution("tool_1", "", success=False)
        assert "tool_1" in state.failed_tools


# ──────────────────────────────────────────────────────────────
# Async Tests
# ──────────────────────────────────────────────────────────────

class TestSimpleEmbedding:
    @pytest.mark.asyncio
    async def test_embed_produces_vector(self):
        emb = SimpleEmbedding(dimension=128)
        vec = await emb.embed("test query")
        assert len(vec) == 128
        assert any(v != 0.0 for v in vec)

    @pytest.mark.asyncio
    async def test_embed_batch(self):
        emb = SimpleEmbedding(dimension=64)
        vecs = await emb.embed_batch(["hello", "world"])
        assert len(vecs) == 2
        assert len(vecs[0]) == 64

    @pytest.mark.asyncio
    async def test_similar_texts_close(self):
        emb = SimpleEmbedding(dimension=256)
        v1 = await emb.embed("get kubernetes pod logs")
        v2 = await emb.embed("fetch kubernetes pod logs")
        v3 = await emb.embed("delete kafka topic")

        import numpy as np
        sim_12 = float(np.dot(v1, v2))
        sim_13 = float(np.dot(v1, v3))

        # Similar texts should have higher similarity
        assert sim_12 > sim_13


class TestInMemoryVectorStore:
    @pytest.mark.asyncio
    async def test_upsert_and_search(self):
        store = InMemoryVectorStore()
        await store.upsert([
            VectorRecord(id="a", vector=[1.0, 0.0, 0.0]),
            VectorRecord(id="b", vector=[0.0, 1.0, 0.0]),
            VectorRecord(id="c", vector=[0.9, 0.1, 0.0]),
        ])

        results = await store.search([1.0, 0.0, 0.0], top_k=2)
        assert len(results) == 2
        assert results[0].id == "a"
        assert results[1].id == "c"

    @pytest.mark.asyncio
    async def test_delete(self):
        store = InMemoryVectorStore()
        await store.upsert([VectorRecord(id="x", vector=[1.0, 0.0])])
        await store.delete(["x"])
        assert await store.count() == 0

    @pytest.mark.asyncio
    async def test_metadata_filter(self):
        store = InMemoryVectorStore()
        await store.upsert([
            VectorRecord(id="a", vector=[1.0, 0.0], metadata={"domain": "kafka"}),
            VectorRecord(id="b", vector=[0.9, 0.1], metadata={"domain": "k8s"}),
        ])

        results = await store.search(
            [1.0, 0.0], top_k=10, filters={"domain": "kafka"}
        )
        assert len(results) == 1
        assert results[0].id == "a"


class TestMetadataFilter:
    def test_removes_delete_for_read(self):
        filt = MetadataFilter()
        from mcplens.analyzer.analyzer import QueryAnalysis

        candidates = [
            ScoredTool(
                tool=ToolMetadata(name="get_jobs", operation="read", entities=["job"]),
                score=0.8,
            ),
            ScoredTool(
                tool=ToolMetadata(name="delete_job", operation="delete", entities=["job"]),
                score=0.7,
            ),
        ]
        analysis = QueryAnalysis(
            intents=["count"],
            entities=["job"],
            operation="read",
        )
        result = filt.apply(candidates, analysis)
        names = [r.tool.name for r in result]
        assert "delete_job" not in names
        assert "get_jobs" in names


# ──────────────────────────────────────────────────────────────
# Integration Test — Full Pipeline
# ──────────────────────────────────────────────────────────────

class TestToolRouterIntegration:
    @pytest.mark.asyncio
    async def test_full_pipeline(self):
        """End-to-end test: register tools → index → retrieve."""
        router = ToolRouter(config=ToolRConfig(max_tools=3))

        # Register all sample tools
        router.register_tools(SAMPLE_TOOLS)

        # Index
        await router.index()

        # Retrieve
        tools = await router.retrieve(
            "How many jobs do I have which are added to some groups?"
        )

        assert len(tools) > 0
        assert len(tools) <= 3

        tool_names = [t.name for t in tools]
        # get_group_jobs should be highly ranked for this query
        assert "get_group_jobs" in tool_names

        # Destructive tools should NOT appear for a read query
        assert "delete_job" not in tool_names
        assert "create_job" not in tool_names

    @pytest.mark.asyncio
    async def test_delete_query(self):
        """Delete queries should return delete tools."""
        router = ToolRouter(config=ToolRConfig(max_tools=3))
        router.register_tools(SAMPLE_TOOLS)
        await router.index()

        tools = await router.retrieve("Delete the payment Kafka topic")
        tool_names = [t.name for t in tools]
        assert "delete_kafka_topic" in tool_names

    @pytest.mark.asyncio
    async def test_kubernetes_query(self):
        """K8s queries should return K8s tools."""
        router = ToolRouter(config=ToolRConfig(max_tools=3))
        router.register_tools(SAMPLE_TOOLS)
        await router.index()

        tools = await router.retrieve("Show logs of the payment pod")
        tool_names = [t.name for t in tools]
        assert any("pod" in name for name in tool_names)

    @pytest.mark.asyncio
    async def test_metrics(self):
        """Retrieval should produce meaningful metrics."""
        router = ToolRouter(config=ToolRConfig(max_tools=3))
        router.register_tools(SAMPLE_TOOLS)
        await router.index()

        await router.retrieve("List all devices")
        metrics = router.last_metrics

        assert metrics is not None
        assert metrics.tools_available == len(SAMPLE_TOOLS)
        assert metrics.tools_final > 0
        assert metrics.total_latency_ms > 0

    @pytest.mark.asyncio
    async def test_exclude_tools(self):
        """Excluded tools should not appear in results."""
        router = ToolRouter(config=ToolRConfig(max_tools=5))
        router.register_tools(SAMPLE_TOOLS)
        await router.index()

        tools = await router.retrieve(
            "Show me all jobs",
            exclude_tools=["get_jobs"],
        )
        tool_names = [t.name for t in tools]
        assert "get_jobs" not in tool_names

    @pytest.mark.asyncio
    async def test_normalized_tool_format(self):
        """Retrieved tools should be NormalizedTool instances."""
        router = ToolRouter(config=ToolRConfig(max_tools=3))
        router.register_tools(SAMPLE_TOOLS)
        await router.index()

        tools = await router.retrieve("Show pods")
        for tool in tools:
            assert isinstance(tool, NormalizedTool)
            assert tool.name
            assert isinstance(tool.input_schema, dict)

    @pytest.mark.asyncio
    async def test_get_stats(self):
        """Router stats should reflect registered tools."""
        router = ToolRouter()
        router.register_tools(SAMPLE_TOOLS)
        stats = router.get_stats()
        assert stats["total_tools"] == len(SAMPLE_TOOLS)
        assert len(stats["domains"]) > 0

    @pytest.mark.asyncio
    async def test_returns_minimum_tools_when_sparse_match(self):
        """Even if max_tools=10, only return tools that genuinely match the query description/words."""
        router = ToolRouter(config=ToolRConfig(max_tools=10, min_score_threshold=0.15, min_score_ratio=0.35))
        router.register_tools(SAMPLE_TOOLS)
        await router.index()

        # Query specifically about Kafka topic deletion
        tools = await router.retrieve("Delete the payment Kafka topic")
        # Should return only the 1 relevant delete kafka topic tool, not padded to 10 tools
        tool_names = [t.name for t in tools]
        assert "delete_kafka_topic" in tool_names
        assert len(tools) < 5


class TestMCPDiscoveryIntegration:
    @pytest.mark.asyncio
    async def test_register_mock_mcp(self):
        """Test MCP discovery with a mock client."""

        class MockMCPClient:
            async def list_tools(self):
                return [
                    {
                        "name": "mock_get_items",
                        "description": "Returns all items",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "limit": {"type": "integer"}
                            },
                        },
                    },
                    {
                        "name": "mock_create_item",
                        "description": "Creates a new item",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"}
                            },
                        },
                    },
                ]

        router = ToolRouter()
        tools = await router.register_mcp(
            name="mock-mcp",
            client=MockMCPClient(),
        )

        assert len(tools) == 2
        assert router.registry.count == 2

        # Auto-normalization should have inferred operation
        mock_get = router.registry.get("mock_get_items")
        assert mock_get is not None
        assert mock_get.operation == "read"
        assert mock_get.server == "mock-mcp"
