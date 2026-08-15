# ToolR — Tool Intelligence & Context Optimization Library

> A model-agnostic, MCP-compatible tool intelligence and retrieval library that uses RAG, hybrid search, metadata filtering, and reranking to expose only the minimum set of relevant tools to an LLM.

```
1000 available tools  →  ToolR  →  2-5 relevant tools  →  LLM
```

## The Problem

Modern AI agents can have hundreds or thousands of tools available through MCP servers. Sending all tool definitions to the LLM causes:

- **High token usage** — 1000 tools × ~50 tokens each = 50,000+ tokens
- **Higher latency** — more context = slower inference
- **Higher cost** — more tokens = more money
- **Worse tool selection** — LLMs struggle to pick the right tool from too many options

**ToolR solves this** by sitting between your MCP servers and the LLM, intelligently selecting only the 2–5 tools most relevant to the current query.

---

## Installation

```bash
# Core library (zero external services required)
pip install toolr

# With PostgreSQL + pgvector support
pip install toolr[pgvector]

# With sentence-transformers for production-quality embeddings
pip install toolr[sentence-transformers]

# With Gemini support
pip install toolr[gemini]

# With Anthropic support
pip install toolr[anthropic]

# Everything
pip install toolr[all]
```

### Development Install (from source)

```bash
git clone https://github.com/toolr/toolr.git
cd toolr
pip install -e ".[dev]"
```

---

## Quick Start

### 1. Basic Usage — Register Tools and Retrieve

```python
import asyncio
from toolr import ToolRouter, ToolMetadata, ToolRConfig

async def main():
    # Create a router (works out-of-the-box with zero config)
    router = ToolRouter()

    # Register tools with metadata
    router.register_tools([
        ToolMetadata(
            name="get_jobs",
            description="Returns all jobs",
            domain="jobs",
            resource="job",
            operation="read",
            intents=["list", "find"],
            entities=["job"],
        ),
        ToolMetadata(
            name="get_group_jobs",
            description="Returns jobs associated with a group",
            domain="jobs",
            resource="job",
            operation="read",
            intents=["list", "count", "find"],
            entities=["job", "group"],
            relationships=["job_belongs_to_group"],
        ),
        ToolMetadata(
            name="delete_job",
            description="Deletes a job by ID",
            domain="jobs",
            resource="job",
            operation="delete",
            intents=["delete"],
            entities=["job"],
        ),
        ToolMetadata(
            name="get_devices",
            description="Returns all devices",
            domain="devices",
            resource="device",
            operation="read",
            entities=["device"],
        ),
    ])

    # Index all tools (builds embeddings + BM25 index)
    await router.index()

    # Retrieve relevant tools
    tools = await router.retrieve(
        "How many jobs do I have which are added to some groups?"
    )

    print(f"Found {len(tools)} relevant tools:")
    for tool in tools:
        print(f"  - {tool.name}: {tool.description}")

    # Check metrics
    metrics = router.last_metrics
    print(f"\n{metrics.summary()}")

asyncio.run(main())
```

**Output:**
```
Found 2 relevant tools:
  - get_group_jobs: Returns jobs associated with a group
  - get_jobs: Returns all jobs

Available: 4 → Retrieved: 4 → Filtered: 2 → Final: 2 | Latency: 12.3ms | Tokens saved: ~85
```

### 2. MCP Server Integration

```python
from toolr import ToolRouter

router = ToolRouter()

# Automatically discover and register tools from MCP servers
await router.register_mcp(name="kubernetes", client=k8s_mcp_client)
await router.register_mcp(name="kafka", client=kafka_mcp_client)
await router.register_mcp(name="jira", client=jira_mcp_client)

# Index all discovered tools
await router.index()

# Retrieve — ToolR returns only relevant tools
tools = await router.retrieve(
    "Why is my payment Kafka consumer slow?"
)
# Returns: [kafka_get_consumer_lag, kafka_get_consumer_status]
```

Any object with a `list_tools()` method works as an MCP client:

```python
class MyMCPClient:
    async def list_tools(self):
        return [
            {
                "name": "my_tool",
                "description": "Does something useful",
                "inputSchema": {"type": "object", "properties": {...}},
            },
        ]
```

### 3. Auto-Normalization

ToolR can automatically infer metadata from tool names:

```python
from toolr import ToolRouter, ToolMetadata

router = ToolRouter()  # auto_normalize=True by default

# Only provide name and description
router.register_tool(ToolMetadata(
    name="get_group_jobs",
    description="Returns jobs associated with a group",
))

# ToolR auto-infers:
#   operation = "read"      (from "get" prefix)
#   entities = ["group", "job"]  (from name parts)
#   resource = "job"        (last entity)
#   intents = ["list", "find"]   (from "get" prefix)
```

---

## Configuration

```python
from toolr import ToolRouter, ToolRConfig

router = ToolRouter(config=ToolRConfig(
    # Retrieval limits
    max_tools=5,              # Max tools to return
    max_tool_tokens=4000,     # Max total token budget

    # Hybrid search weights
    semantic_weight=0.6,      # Weight for embedding similarity
    keyword_weight=0.4,       # Weight for BM25 keyword match

    # Scoring boosts
    entity_boost=0.2,         # Boost for entity match
    relationship_boost=0.3,   # Boost for relationship match
    operation_boost=0.15,     # Boost for operation match
    intent_boost=0.1,         # Boost for intent match

    # Dynamic minimum tool selection thresholds
    min_score_threshold=0.15, # Minimum score required for a tool to be returned
    min_score_ratio=0.35,     # Minimum score ratio relative to the top match

    # Pipeline settings
    top_k_candidates=30,      # Candidates before reranking
    auto_normalize=True,      # Auto-infer metadata
    rrf_k=60,                 # RRF fusion constant
))
```

---

## Embedding Providers

### SimpleEmbedding (Default — Zero Dependencies)

```python
from toolr.embeddings.simple import SimpleEmbedding

router = ToolRouter(
    embedding_provider=SimpleEmbedding(dimension=256)
)
```

Good for development and small tool sets (< 100 tools).

### SentenceTransformerEmbedding (Production)

```bash
pip install toolr[sentence-transformers]
```

```python
from toolr.embeddings.sentence_transformers import SentenceTransformerEmbedding

router = ToolRouter(
    embedding_provider=SentenceTransformerEmbedding(
        model_name="BAAI/bge-small-en-v1.5"
    )
)
```

Runs locally — no API calls, no data leaves your machine.

### Custom Embedding Provider

```python
from toolr.embeddings.base import EmbeddingProvider

class MyEmbedding(EmbeddingProvider):
    async def embed(self, text: str) -> list[float]:
        return my_model.encode(text).tolist()

    @property
    def dimension(self) -> int:
        return 384

router = ToolRouter(embedding_provider=MyEmbedding())
```

---

## Vector Stores

### InMemoryVectorStore (Default)

```python
from toolr.stores.memory import InMemoryVectorStore

router = ToolRouter(
    vector_store=InMemoryVectorStore()
)
```

No external database. Good for up to ~10,000 tools.

### PgVectorStore (PostgreSQL + pgvector)

```bash
pip install toolr[pgvector]
```

```python
from toolr.stores.pgvector import PgVectorStore

store = PgVectorStore(
    dsn="postgresql://user:pass@localhost:5432/toolr",
    dimension=384,  # Must match your embedding dimension
)
await store.initialize()  # Creates table + index

router = ToolRouter(vector_store=store)
```

### Custom Vector Store

```python
from toolr.stores.base import VectorStore, VectorRecord, SearchResult

class MyVectorStore(VectorStore):
    async def upsert(self, records: list[VectorRecord]) -> None: ...
    async def search(self, vector, top_k=10, filters=None) -> list[SearchResult]: ...
    async def delete(self, ids: list[str]) -> None: ...
    async def clear(self) -> None: ...
```

---

## LLM Adapters

ToolR is model-agnostic. Use any LLM provider.

### Google Gemini

```bash
pip install toolr[gemini]
```

```python
from toolr.llm.gemini import GeminiAdapter

llm = GeminiAdapter(
    api_key="your-api-key",
    model="gemini-2.0-flash",
)

# Retrieve tools, then call LLM
tools = await router.retrieve("Show my pods")
response = await llm.generate(
    messages=[{"role": "user", "content": "Show my pods"}],
    tools=tools,
)
```

### Anthropic Claude

```bash
pip install toolr[anthropic]
```

```python
from toolr.llm.anthropic import AnthropicAdapter

llm = AnthropicAdapter(
    api_key="your-api-key",
    model="claude-sonnet-4-20250514",
)
```

### Self-Hosted / OpenAI-Compatible (Ollama, vLLM, etc.)

```python
from toolr.llm.generic import GenericAdapter

# Ollama
llm = GenericAdapter(
    base_url="http://localhost:11434/v1",
    model="llama3.1",
    api_key="none",
)

# vLLM
llm = GenericAdapter(
    base_url="http://localhost:8000/v1",
    model="Qwen/Qwen2-72B-Instruct",
)

# Any OpenAI-compatible API
llm = GenericAdapter(
    base_url="https://your-server.com/v1",
    model="your-model",
    api_key="your-key",
)
```

---

## Multi-Step Dynamic Retrieval

For complex tasks that require multiple tool calls, use sessions:

```python
# Create a session
session = router.create_session(
    query="Find why payment service is failing and create a Jira ticket."
)

# Round 1: Initial retrieval
tools = await session.retrieve()
# Returns: [k8s_get_pod_logs, k8s_get_pod_status]

# After LLM calls k8s_get_pod_logs → "Kafka consumer timeout"
session.mark_tool_executed("k8s_get_pod_logs", "Kafka consumer timeout")
session.add_observation("Kafka consumer timeout detected")

# Round 2: Retrieval adapts to new context
tools = await session.retrieve()
# Now returns: [kafka_get_consumer_lag, kafka_get_consumer_status]

# After investigating Kafka → "Consumer lag = 50,000"
session.mark_tool_executed("kafka_get_consumer_lag", "Consumer lag = 50000")
session.update_goal("Create Jira ticket for Kafka consumer lag issue")

# Round 3: New goal triggers different tools
tools = await session.retrieve()
# Returns: [jira_create_issue]
```

---

## Permissions & Security

```python
# Tools with permission requirements
router.register_tool(ToolMetadata(
    name="delete_device",
    description="Permanently deletes a device",
    operation="delete",
    risk="high",
    permissions=["device.delete"],
))

# Only return tools the user has permission for
tools = await router.retrieve(
    "Delete the old device",
    user_permissions=["device.read", "device.update"],
)
# delete_device is filtered out — user lacks device.delete
```

---

## Tool Dependencies

```python
# Define dependency chains
router.register_tool(ToolMetadata(
    name="create_jira_ticket",
    description="Creates a Jira ticket",
    dependencies=["get_pod_logs", "get_consumer_lag"],
))
```

---

## Observability & Metrics

```python
tools = await router.retrieve("Show my pods")
metrics = router.last_metrics

print(f"Tools available:     {metrics.tools_available}")
print(f"Initial candidates:  {metrics.tools_retrieved_initial}")
print(f"After filtering:     {metrics.tools_after_filter}")
print(f"Final tools:         {metrics.tools_final}")
print(f"Total latency:       {metrics.total_latency_ms:.1f}ms")
print(f"Tokens saved:        ~{metrics.estimated_tokens_saved}")
```

Example output:
```
Tools available:     1000
Initial candidates:    15
After filtering:        8
Final tools:            3
Total latency:       45.2ms
Tokens saved:        ~42000
```

---

## Benchmarking

```python
from toolr.benchmarks.dataset import BenchmarkDataset
from toolr.benchmarks.runner import BenchmarkRunner

# Use built-in benchmark dataset
dataset = BenchmarkDataset.default()

# Or create your own
dataset = BenchmarkDataset(name="My Benchmark")
from toolr.benchmarks.dataset import BenchmarkQuery
dataset.add(BenchmarkQuery(
    query="How many jobs are in groups?",
    required_tools=["get_group_jobs"],
))

# Run benchmark
runner = BenchmarkRunner(router)
result = await runner.run(dataset)
print(result.summary())
```

Output:
```
Benchmark: ToolR Default Benchmark
Total queries: 10

Recall@1: 70.00%
Recall@3: 90.00%
Recall@5: 100.00%
MRR:      0.8333

Avg latency: 15.3ms
Avg tokens:  120
```

---

## Query Analysis

Inspect how ToolR understands queries:

```python
analysis = router.analyzer.analyze(
    "How many jobs do I have which are added to some groups?"
)

print(f"Intents:       {analysis.intents}")
print(f"Entities:      {analysis.entities}")
print(f"Relationships: {analysis.relationships}")
print(f"Operation:     {analysis.operation}")
```

Output:
```
Intents:       ['count']
Entities:      ['job', 'group']
Relationships: ['job_belongs_to_group']
Operation:     read
```

---

## Architecture

```
                       USER QUERY
                           |
                           v
                    Query Analyzer
                           |
             +-------------+-------------+
             |             |             |
             v             v             v
           Intent       Entities    Relationships
             |             |             |
             +-------------+-------------+
                           |
                           v
                    Query Embedding
                           |
                 +---------+---------+
                 |                   |
                 v                   v
            Vector Search         BM25
                 |                   |
                 +---------+---------+
                           |
                           v
                     Rank Fusion (RRF)
                           |
                           v
                  Metadata Filtering
                           |
                           v
                    Graph Expansion
                           |
                           v
                      Reranker
                           |
                           v
                  Token Optimization
                           |
                           v
                     2-5 Tools → LLM
```

---

## Package Structure

```
src/toolr/
├── __init__.py              # Public API
├── core/
│   ├── router.py            # Main ToolRouter
│   ├── config.py            # Configuration
│   └── state.py             # Task state tracking
├── registry/
│   ├── models.py            # ToolMetadata, NormalizedTool, ScoredTool
│   ├── registry.py          # Tool registry
│   └── normalizer.py        # Auto-metadata inference
├── embeddings/
│   ├── base.py              # EmbeddingProvider ABC
│   ├── simple.py            # Zero-dep hash embedding
│   └── sentence_transformers.py  # Production embedding
├── stores/
│   ├── base.py              # VectorStore ABC
│   ├── memory.py            # In-memory store
│   └── pgvector.py          # PostgreSQL + pgvector
├── retrieval/
│   ├── bm25.py              # BM25 keyword search
│   ├── semantic.py          # Semantic search
│   ├── hybrid.py            # Hybrid retrieval + RRF
│   ├── filters.py           # Metadata filtering
│   ├── reranker.py          # Multi-signal reranking
│   └── token_optimizer.py   # Token-budget selection
├── analyzer/
│   ├── analyzer.py          # Query analyzer
│   ├── intents.py           # Intent classifier
│   └── entities.py          # Entity extractor
├── graph/
│   ├── graph.py             # Entity relationship graph
│   └── dependencies.py      # Tool dependency graph
├── mcp/
│   ├── discovery.py         # MCP tool discovery
│   └── proxy.py             # MCP call routing
├── llm/
│   ├── base.py              # LLMProvider ABC + ToolFormatter
│   ├── gemini.py            # Google Gemini adapter
│   ├── anthropic.py         # Anthropic Claude adapter
│   └── generic.py           # OpenAI-compatible adapter
├── runtime/
│   ├── executor.py          # Tool execution engine
│   └── session.py           # Multi-step sessions
└── benchmarks/
    ├── dataset.py           # Benchmark datasets
    └── runner.py            # Benchmark runner
```

---

## Running Tests

```bash
pip install -e ".[dev]"
pytest tests/ -v
```

---

## License

MIT
