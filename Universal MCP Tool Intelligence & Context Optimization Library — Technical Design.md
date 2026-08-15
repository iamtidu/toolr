# Universal MCP Tool Intelligence & Context Optimization Library

## 1. Project Overview

### Working Name

`ToolR`

### One-Line Description

> A model-agnostic, MCP-compatible tool intelligence and retrieval library that uses RAG, metadata filtering, semantic search, hybrid retrieval, relationships, and reranking to expose only the minimum set of relevant tools to an LLM.

---

# 2. Problem Statement

Modern AI agents can have hundreds or thousands of tools available through MCP servers.

Example:

```text
GitHub MCP          → 100 tools
Kubernetes MCP      → 100 tools
Kafka MCP           → 50 tools
Jira MCP             → 50 tools
Internal MCP        → 700 tools
--------------------------------
Total               → 1000 tools
```

If all tool definitions are provided to the LLM:

```text
1000 tools
    ↓
1000 descriptions
    ↓
1000 input schemas
    ↓
Large context
    ↓
Higher token usage
    ↓
Higher latency
    ↓
Higher cost
    ↓
More difficult tool selection
```

The objective of this library is:

```text
1000 available tools
        ↓
Tool Intelligence Layer
        ↓
2-5 relevant tools
        ↓
LLM
```

The LLM should only receive the tools that are relevant to the current task.

---

# 3. Main Goals

The library must:

1. Support MCP servers.
2. Support any LLM/provider.
3. Support local models.
4. Support cloud models.
5. Use RAG internally for tool discovery.
6. Keep embeddings completely outside the LLM context.
7. Search tools using semantic similarity.
8. Use keyword/hybrid search.
9. Understand intent.
10. Understand entities.
11. Understand relationships between entities.
12. Filter tools using structured metadata.
13. Support tool dependencies.
14. Support multi-step tool discovery.
15. Minimize the number of tools sent to the LLM.
16. Minimize tool-schema tokens.
17. Provide a standard API independent of model provider.
18. Provide measurable context and latency reduction.

---

# 4. Non-Goals

The library is NOT:

- A replacement for MCP.
- An LLM.
- A vector database.
- A general-purpose RAG framework.
- A replacement for OpenAI Agents SDK.
- A replacement for Claude Agent SDK.
- A replacement for LangGraph.

Instead:

```text
MCP
 ↓
ToolR
 ↓
LLM / Agent Framework
```

ToolR sits between the model and the tool ecosystem.

---

# 5. High-Level Architecture

```text
                         USER
                           |
                           v
                    +-------------+
                    |   Agent /   |
                    | Application |
                    +------+------+
                           |
                           v
                  +-------------------+
                  |      ToolR        |
                  | Tool Intelligence |
                  +---------+---------+
                            |
             +--------------+--------------+
             |              |              |
             v              v              v
       Query Analyzer   Tool Registry   Tool Graph
             |              |              |
             +--------------+--------------+
                            |
                            v
                    +---------------+
                    |  Hybrid RAG   |
                    |               |
                    | Embeddings    |
                    | BM25          |
                    | Metadata      |
                    +-------+-------+
                            |
                            v
                       Candidates
                            |
                            v
                    +---------------+
                    | Filter        |
                    | + Reranker    |
                    +-------+-------+
                            |
                            v
                       Top 2-5 tools
                            |
                            v
                          LLM
                            |
                            v
                       Tool Call
                            |
                            v
                    +---------------+
                    |  MCP Proxy    |
                    +-------+-------+
                            |
          +-----------------+------------------+
          |                 |                  |
          v                 v                  v
       GitHub             Kafka             Kubernetes
        MCP                MCP                  MCP
```

---

# 6. Core Architecture Components

ToolR consists of the following major components:

```text
Tool Registry
Tool Metadata Engine
Embedding Engine
Vector Store
Keyword Index
Query Analyzer
Hybrid Retriever
Metadata Filter
Tool Relationship Graph
Reranker
Token Optimizer
MCP Adapter
MCP Proxy
LLM Adapter
Runtime
Cache
Benchmark Engine
```

---

# 7. Tool Registry

The Tool Registry maintains information about every available tool.

Example:

```json
{
  "name": "get_group_jobs",
  "server": "jobs-mcp",
  "description": "Returns jobs associated with a group",
  "input_schema": {},
  "domain": "jobs",
  "resource": "job",
  "operation": "read",
  "intents": [
    "list",
    "count",
    "find"
  ],
  "entities": [
    "job",
    "group"
  ],
  "relationships": [
    "job_belongs_to_group"
  ],
  "risk": "low"
}
```

The complete schema is stored internally.

It is NOT automatically sent to the LLM.

---

# 8. MCP Tool Discovery

ToolR should automatically discover tools from MCP servers.

MCP:

```text
tools/list
```

returns tools.

ToolR:

```text
MCP Server
     |
     v
tools/list
     |
     v
Tool Collector
     |
     v
Metadata Normalizer
     |
     v
Tool Registry
```

Example:

```python
await router.register_mcp(
    name="kubernetes",
    client=kubernetes_mcp
)
```

The developer should not need to manually register every tool.

---

# 9. Tool Metadata

Every tool should have structured metadata.

Minimum metadata:

```text
name
description
server
domain
resource
operation
intent
entities
relationships
dependencies
risk
permissions
```

Example:

```json
{
  "name": "delete_kafka_topic",
  "domain": "kafka",
  "resource": "topic",
  "operation": "delete",
  "intent": ["delete", "remove"],
  "entities": ["topic", "kafka"],
  "relationships": [],
  "risk": "high"
}
```

---

# 10. Searchable Tool Document

The vector embedding should NOT be created from only the tool name.

Instead create a normalized searchable document.

Example:

```text
Tool: get_group_jobs

Domain: jobs

Resource: job

Operation: read

Description:
Returns jobs associated with a group.

Intent:
list
count
find

Entities:
job
group

Relationships:
job_belongs_to_group
```

This document is converted into an embedding.

The embedding stays in the vector database.

The embedding and metadata do not need to be sent to the LLM.

---

# 11. Embedding Engine

ToolR should provide an abstraction:

```python
class EmbeddingProvider:
    async def embed(self, text: str) -> list[float]:
        ...
```

Supported providers can include:

```text
Sentence Transformers
Hugging Face
OpenAI Embeddings
Voyage
Cohere
Ollama
Local embedding models
Custom embedding APIs
```

The user should be able to choose:

```python
ToolRouter(
    embedding_model="BAAI/bge-small-en-v1.5"
)
```

or:

```python
ToolRouter(
    embedding_provider=my_provider
)
```

---

# 12. Vector Database

ToolR should not force a single vector database.

Create an abstraction:

```python
class VectorStore:
    async def upsert(...)
    async def search(...)
    async def delete(...)
```

Initial implementations:

```text
Qdrant
pgvector
FAISS
Chroma
Milvus
```

Recommended default for the first version:

```text
Qdrant
```

because it provides vector search and metadata filtering.

---

# 13. Keyword Search

Embedding search alone is not sufficient.

Example:

```text
"How many jobs are in groups?"
```

Words such as:

```text
job
jobs
group
groups
added
```

may appear in many unrelated tool descriptions.

Therefore ToolR should also support keyword retrieval.

Use:

```text
BM25
```

or another lexical search engine.

---

# 14. Hybrid Retrieval

The retrieval pipeline should combine:

```text
Semantic Search
+
Keyword Search
```

Architecture:

```text
                   User Query
                       |
             +---------+---------+
             |                   |
             v                   v
       Embedding Search      BM25 Search
             |                   |
          Top 30               Top 30
             |                   |
             +---------+---------+
                       |
                       v
                 Rank Fusion
                       |
                       v
                    Top 20
```

Possible ranking method:

```text
Reciprocal Rank Fusion (RRF)
```

---

# 15. Query Analyzer

The query should not directly become an embedding.

First analyze the query.

Example:

```text
"How many jobs do I have which are added to some groups?"
```

Extract:

```json
{
  "intent": "count",
  "entities": [
    "job",
    "group"
  ],
  "relationships": [
    "job_belongs_to_group"
  ],
  "operation": "read"
}
```

This structured representation is used for filtering and ranking.

---

# 16. Query Analyzer Implementation

The first implementation should avoid an extra LLM call.

Use:

```text
Entity dictionary
+
Synonyms
+
Keyword extraction
+
Intent classifier
+
Rules
```

Example:

```python
ENTITY_SYNONYMS = {
    "job": [
        "job",
        "jobs",
        "task",
        "tasks"
    ],

    "group": [
        "group",
        "groups",
        "team",
        "teams"
    ],

    "device": [
        "device",
        "devices",
        "machine"
    ]
}
```

Intent:

```python
ACTION_SYNONYMS = {
    "count": [
        "how many",
        "count",
        "number of"
    ],

    "list": [
        "show",
        "list",
        "get"
    ],

    "create": [
        "create",
        "add",
        "make"
    ],

    "delete": [
        "delete",
        "remove"
    ]
}
```

Later, an optional small local model can improve query analysis.

---

# 17. Entity-Based Filtering

Suppose there are:

```text
Jobs = 10 tools
Groups = 20 tools
Devices = 10 tools
```

User asks:

```text
"How many jobs do I have?"
```

Query:

```text
entity = job
intent = count
```

Candidate tools:

```text
get_jobs
get_job
create_job
delete_job
get_devices
get_groups
```

Filtering:

```text
get_jobs       -> KEEP
get_job        -> POSSIBLE
create_job     -> REMOVE
delete_job     -> REMOVE
get_devices    -> REMOVE
get_groups     -> REMOVE
```

---

# 18. Relationship-Based Retrieval

This is required for complex queries.

Example:

```text
"How many jobs do I have which are added to some groups?"
```

This is not just:

```text
job
+
group
```

It represents:

```text
JOB
 |
 | belongs_to
 |
GROUP
```

Tool metadata:

```json
{
  "name": "get_group_jobs",
  "entities": [
    "job",
    "group"
  ],
  "relationships": [
    "job_belongs_to_group"
  ]
}
```

This tool receives a strong ranking boost.

---

# 19. Tool Relationship Graph

ToolR maintains a graph.

Example:

```text
JOB
 |
 +---- belongs_to ----> GROUP
 |
 +---- assigned_to ---> USER
 |
 +---- runs_on -------> DEVICE
```

Tools can be associated with graph relationships.

Example:

```text
get_jobs
get_group_jobs
add_job_to_group
remove_job_from_group
```

Graph allows ToolR to identify tools that are related even when their textual descriptions are not highly similar.

---

# 20. Candidate Retrieval

Example:

```text
User:
"How many jobs do I have which are added to some groups?"
```

Initial retrieval:

```text
get_jobs
get_group_jobs
add_job_to_group
get_groups
get_devices
```

Metadata filtering:

```text
add_job_to_group
operation = write

User:
operation = read/count

REMOVE
```

Devices:

```text
entity = device

REMOVE
```

Final candidates:

```text
get_jobs
get_group_jobs
get_groups
```

---

# 21. Reranking

Candidate tools should be reranked.

Possible signals:

```text
semantic similarity
keyword score
intent match
entity match
relationship match
operation match
dependency score
historical success
tool popularity
risk
```

Example:

```text
get_group_jobs

semantic:       0.87
keyword:        0.91
entity:         1.00
relationship:   1.00
operation:      1.00
```

Final:

```text
score = 0.96
```

---

# 22. Reranker Architecture

```text
                Candidates
                    |
          +---------+---------+
          |         |         |
       Semantic  Metadata  Graph
          |         |         |
          +---------+---------+
                    |
                    v
                 Reranker
                    |
                    v
                Top 2-5
```

Possible implementations:

```text
Cross Encoder
BGE Reranker
Cohere Rerank
Local reranker
Custom scoring model
```

---

# 23. Tool Selection

The final result should be very small.

Example:

```json
{
  "selected_tools": [
    "get_group_jobs",
    "get_jobs"
  ]
}
```

Only these complete tool definitions are exposed to the LLM.

---

# 24. LLM Context Optimization

This is one of the most important design rules.

DO NOT send:

```text
1000 tool descriptions
1000 embeddings
1000 metadata objects
```

to the LLM.

Instead:

```text
1000 tools
   |
   v
ToolR internal index
   |
   v
2-5 tools
   |
   v
LLM
```

Only the final tools':

```text
name
description
inputSchema
```

are sent to the LLM.

---

# 25. Token Budget

ToolR should support:

```python
ToolRouter(
    max_tools=5,
    max_tool_tokens=4000
)
```

The router must select tools while respecting the budget.

Example:

```text
Tool A = 500 tokens
Tool B = 600 tokens
Tool C = 900 tokens
Tool D = 700 tokens

Total = 2700 tokens
```

If the budget is:

```text
3000 tokens
```

all can be included.

---

# 26. MCP Proxy

ToolR should optionally act as an MCP proxy.

Architecture:

```text
                LLM
                 |
                 v
            ToolR Proxy
                 |
        +--------+--------+
        |        |        |
       MCP      MCP      MCP
     GitHub    Kafka     K8s
```

The LLM only sees the selected tools.

The actual MCP servers remain unchanged.

---

# 27. MCP Compatibility

ToolR should work with standard MCP servers.

Example:

```text
Existing MCP Server
        |
        v
    tools/list
        |
        v
      ToolR
        |
        v
   Index tools
```

No modification should be required in the existing MCP server.

---

# 28. Model Agnostic Architecture

ToolR must not depend on a particular LLM.

Architecture:

```text
                    ToolR
                      |
       +--------------+--------------+
       |              |              |
       v              v              v
    OpenAI         Anthropic       Gemini
       |              |              |
       v              v              v
     Qwen           Llama          Mistral
       |
       v
     vLLM
       |
       v
    Ollama
```

---

# 29. LLM Adapter

Define:

```python
class LLMProvider:

    async def generate(
        self,
        messages,
        tools=None
    ):
        ...
```

Implement adapters:

```text
OpenAIAdapter
AnthropicAdapter
GeminiAdapter
OllamaAdapter
VLLMAdapter
OpenAICompatibleAdapter
```

The retrieval engine never needs to know which model is being used.

---

# 30. Example Developer API

```python
from toolr import ToolRouter

router = ToolRouter(
    vector_store="qdrant",
    embedding_model="BAAI/bge-small-en-v1.5"
)

await router.register_mcp(
    name="kubernetes",
    client=kubernetes_client
)

await router.register_mcp(
    name="kafka",
    client=kafka_client
)

tools = await router.retrieve(
    "Why is my payment Kafka consumer slow?"
)
```

Result:

```python
[
    kafka_get_consumer_lag,
    kafka_get_consumer_status,
    kafka_get_topic
]
```

---

# 31. Agent Wrapper API

Eventually:

```python
agent = router.agent(
    model=model,
    mcp_servers=[
        kafka,
        kubernetes,
        github
    ]
)

result = await agent.run(
    "Why is my payment Kafka consumer slow?"
)
```

Internally:

```text
agent.run()
     |
     v
ToolR
     |
     v
retrieve tools
     |
     v
LLM
     |
     v
tool call
     |
     v
MCP
     |
     v
tool result
```

---

# 32. Multi-Step Tool Discovery

Tool retrieval should not necessarily happen only once.

Example:

```text
User:
"Find why payment service is failing and create a Jira ticket."
```

Initial tools:

```text
k8s_get_pod_logs
k8s_get_pod_status
```

LLM calls:

```text
k8s_get_pod_logs
```

Result:

```text
Kafka consumer timeout
```

ToolR updates the task state.

New retrieval:

```text
kafka_get_consumer_lag
kafka_get_consumer_status
kafka_get_topic_config
```

LLM calls:

```text
kafka_get_consumer_lag
```

Result:

```text
Consumer lag = 50,000
```

New retrieval:

```text
jira_create_issue
```

This creates:

```text
Dynamic Tool Retrieval
```

rather than static tool retrieval.

---

# 33. Task State

ToolR should maintain:

```json
{
  "original_query": "...",
  "current_goal": "...",
  "entities": [],
  "observations": [],
  "executed_tools": [],
  "failed_tools": [],
  "available_tools": []
}
```

The state helps future retrieval.

---

# 34. Tool Dependency Graph

Tools can have dependencies.

Example:

```text
get_pod_logs
      |
      v
detect_kafka_error
      |
      v
get_consumer_lag
      |
      v
create_jira_ticket
```

The graph can be manually defined initially.

Later it can be automatically learned from historical executions.

---

# 35. Permissions

Tool selection should also consider permissions.

Example:

```json
{
  "name": "delete_device",
  "risk": "high",
  "required_permission": "device.delete"
}
```

If the current user doesn't have permission:

```text
delete_device
```

must never be exposed to the model.

Therefore:

```text
Retrieval
    |
    v
Permission Filter
    |
    v
Reranking
```

---

# 36. Security

The library should support:

```text
Authentication
Authorization
Tool permissions
Sensitive tool classification
High-risk tool classification
Audit logging
Tool execution policies
```

Never assume that retrieval equals authorization.

A tool must pass:

```text
Relevance
+
Permission
+
Policy
```

before being exposed.

---

# 37. Caching

Tool metadata changes much less frequently than user queries.

Therefore cache:

```text
Tool metadata
Tool embeddings
Tool relationships
Query embeddings
Frequent retrieval results
```

When an MCP server changes its tools:

```text
tools/list
   |
   v
detect changes
   |
   v
re-index changed tools
```

Do not rebuild the entire index unnecessarily.

---

# 38. Storage Architecture

Recommended:

```text
                ToolR
                  |
      +-----------+-----------+
      |           |           |
      v           v           v
   Qdrant       Redis       SQLite/
  Vectors       Cache       PostgreSQL
```

Qdrant:

```text
embeddings
metadata
```

Redis:

```text
cache
```

PostgreSQL/SQLite:

```text
tool registry
relationships
configuration
execution history
```

For the MVP, Qdrant + SQLite is sufficient.

---

# 39. Package Structure

```text
toolr/
│
├── pyproject.toml
├── README.md
├── LICENSE
│
├── src/
│   └── toolr/
│
│       ├── __init__.py
│       │
│       ├── core/
│       │   ├── router.py
│       │   ├── config.py
│       │   └── state.py
│       │
│       ├── registry/
│       │   ├── registry.py
│       │   ├── models.py
│       │   └── normalizer.py
│       │
│       ├── embeddings/
│       │   ├── base.py
│       │   ├── sentence_transformers.py
│       │   └── openai.py
│       │
│       ├── stores/
│       │   ├── base.py
│       │   ├── qdrant.py
│       │   ├── pgvector.py
│       │   └── memory.py
│       │
│       ├── retrieval/
│       │   ├── semantic.py
│       │   ├── bm25.py
│       │   ├── hybrid.py
│       │   ├── filters.py
│       │   └── reranker.py
│       │
│       ├── analyzer/
│       │   ├── analyzer.py
│       │   ├── entities.py
│       │   └── intents.py
│       │
│       ├── graph/
│       │   ├── graph.py
│       │   └── dependencies.py
│       │
│       ├── mcp/
│       │   ├── client.py
│       │   ├── discovery.py
│       │   └── proxy.py
│       │
│       ├── llm/
│       │   ├── base.py
│       │   ├── openai.py
│       │   ├── anthropic.py
│       │   ├── ollama.py
│       │   ├── vllm.py
│       │   └── generic.py
│       │
│       ├── runtime/
│       │   ├── executor.py
│       │   └── session.py
│       │
│       └── benchmarks/
│           ├── dataset.py
│           └── runner.py
│
└── tests/
```

---

# 40. Retrieval Algorithm

The core algorithm:

```text
INPUT:
User Query

1. Analyze query
       |
       +--> intent
       +--> entities
       +--> relationships
       +--> operation

2. Create query embedding

3. Run semantic search

4. Run BM25 search

5. Merge using RRF

6. Apply entity filter

7. Apply operation filter

8. Apply permission filter

9. Expand relationship graph

10. Score dependencies

11. Rerank candidates

12. Apply token budget

13. Return minimum sufficient tools
```

Pseudo-code:

```python
async def retrieve(query):

    analysis = analyzer.analyze(query)

    query_vector = await embeddings.embed(
        analysis.search_text
    )

    semantic = await vector_store.search(
        query_vector
    )

    lexical = await keyword_store.search(
        analysis.search_text
    )

    candidates = hybrid.merge(
        semantic,
        lexical
    )

    candidates = filters.apply(
        candidates,
        analysis
    )

    candidates = graph.expand(
        candidates,
        analysis
    )

    candidates = reranker.rank(
        query,
        candidates
    )

    candidates = token_optimizer.select(
        candidates
    )

    return candidates
```

---

# 41. Token Optimizer

The final stage must answer:

> What is the smallest set of tools that can reasonably solve the task?

Example:

```text
Candidate tools:

A = 500 tokens
B = 700 tokens
C = 300 tokens
D = 900 tokens
E = 600 tokens
```

Budget:

```text
2000 tokens
```

The optimizer chooses the most useful combination.

This makes the library explicitly context-budget aware.

---

# 42. Model-Agnostic Tool Format

Internally ToolR should use its own normalized format:

```python
NormalizedTool(
    name=...,
    description=...,
    input_schema=...,
    server=...,
    metadata=...
)
```

Then convert to provider format.

```text
NormalizedTool
      |
      +---- OpenAI
      |
      +---- Anthropic
      |
      +---- Gemini
      |
      +---- Generic
```

This prevents provider-specific logic from leaking into the core.

---

# 43. Observability

ToolR should expose metrics:

```text
tools_available
tools_retrieved
tools_exposed
retrieval_latency
embedding_latency
reranking_latency
tool_selection_accuracy
context_tokens_saved
```

Example:

```text
Available tools:      1000
Retrieved tools:        15
Final tools:             3

Tool context before:  42,000 tokens
Tool context after:     2,100 tokens

Reduction:              95%
```

These are example measurements, not guaranteed results.

---

# 44. Benchmark Dataset

Create benchmark queries such as:

```text
"How many jobs are assigned to groups?"

"Delete the payment Kafka topic."

"Show logs of the payment pod."

"Restart the failed payment service."

"Create a Jira ticket for this error."

"Find devices belonging to group A."

"How many devices are offline?"
```

Each benchmark should contain:

```json
{
  "query": "...",
  "required_tools": [
    "get_group_jobs"
  ]
}
```

Measure:

```text
Recall@1
Recall@3
Recall@5
MRR
Tool selection accuracy
Token reduction
Retrieval latency
End-to-end latency
```

---

# 45. Critical Success Metric

The most important metric is not:

```text
"Did we find similar tools?"
```

It is:

```text
"Did we expose enough correct tools for the LLM to successfully complete the task?"
```

Therefore evaluate:

```text
Task Success Rate
+
Tool Selection Recall
+
Context Reduction
+
Latency
```

---

# 46. Development Roadmap

## Phase 1 — Basic RAG

```text
MCP
 ↓
Tool Registry
 ↓
Embedding
 ↓
Qdrant
 ↓
Top-K tools
```

Target:

```text
10-50 tools
```

---

## Phase 2 — Hybrid Retrieval

Add:

```text
BM25
+
Embedding
+
RRF
```

Target:

```text
100-500 tools
```

---

## Phase 3 — Structured Intelligence

Add:

```text
Intent
Entities
Operations
Metadata filters
```

Target:

```text
500-1000 tools
```

---

## Phase 4 — Tool Graph

Add:

```text
Relationships
Dependencies
Multi-tool retrieval
```

---

## Phase 5 — Reranking

Add:

```text
Cross Encoder
```

---

## Phase 6 — MCP Proxy

Make ToolR sit transparently between:

```text
LLM
  |
ToolR
  |
MCP
```

---

## Phase 7 — Model Adapters

Support:

```text
OpenAI
Anthropic
Gemini
Qwen
Llama
Mistral
Ollama
vLLM
Generic OpenAI-compatible APIs
```

---

## Phase 8 — Adaptive Runtime

Add:

```text
Task state
Dynamic retrieval
Tool dependencies
Execution history
Learning from successful tool selections
```

---

# 47. Final Runtime Flow

Complete system:

```text
                         USER
                           |
                           v
                    +-------------+
                    | Application |
                    +------+------+
                           |
                           v
                    +-------------+
                    |   ToolR     |
                    +------+------+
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
                     Rank Fusion
                           |
                           v
                    Top Candidates
                           |
                           v
                Metadata Filtering
                           |
                           v
                  Permission Filter
                           |
                           v
                 Dependency Graph
                           |
                           v
                      Reranker
                           |
                           v
                  Token Optimization
                           |
                           v
                     2-5 Tools
                           |
                           v
                          LLM
                           |
                           v
                      Tool Call
                           |
                           v
                      MCP Proxy
                           |
          +----------------+----------------+
          |                |                |
          v                v                v
       GitHub            Kafka             K8s
        MCP               MCP              MCP
          |                |                |
          +----------------+----------------+
                           |
                           v
                      Tool Result
                           |
                           v
                     Task State
                           |
                           +------> Re-retrieve if needed
```

---

# 48. Final Design Principle

The most important principle of ToolR is:

```text
ALL TOOLS ARE AVAILABLE
        |
        v
BUT
        |
        v
NOT ALL TOOLS ARE VISIBLE TO THE LLM
```

The library separates:

```text
Tool Availability
        ≠
Tool Visibility
```

A company may have:

```text
10,000 available tools
```

but the LLM may see:

```text
3 tools
```

for a particular task.

---

# 49. What Makes This Different

The project should NOT be marketed simply as:

> "MCP tool search."

The stronger positioning is:

> **ToolR is a model-agnostic context optimization layer for AI agents that dynamically constructs the smallest sufficient toolset from thousands of MCP tools.**

Its intelligence comes from:

```text
RAG
+
Hybrid Search
+
Intent
+
Entities
+
Relationships
+
Dependencies
+
Permissions
+
Reranking
+
Token Budgeting
+
Dynamic Retrieval
```

---

# 50. First Implementation Target

Do NOT implement the entire architecture initially.

Build this first:

```text
MCP Server
     |
     v
Tool Discovery
     |
     v
Tool Registry
     |
     v
Tool Metadata
     |
     v
Embedding
     |
     v
Qdrant
     |
     v
Query
     |
     v
Semantic Search
     |
     v
Top 5 tools
```

Then test it with:

```text
10 tools
50 tools
100 tools
500 tools
1000 tools
```

Only after the basic retrieval works, add:

```text
BM25
Intent
Entities
Relationships
Graph
Reranker
Token optimizer
MCP Proxy
LLM adapters
```

This keeps the project manageable and lets every phase produce a measurable improvement.