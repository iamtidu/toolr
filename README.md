# MCPLens 🔍

> **Model-agnostic MCP tool intelligence & context optimization library for AI agents.**

MCPLens dynamically retrieves, filters, and exposes only the **2–5 most relevant tools** to an LLM out of **hundreds or thousands of Model Context Protocol (MCP) tools**, saving up to **90%+ context tokens** while improving tool selection precision.

---

## Features

- 🔍 **Hybrid Retrieval (RAG + BM25)**: Combines dense vector search with sparse keyword search using Reciprocal Rank Fusion (RRF).
- 🧠 **Query Intelligence**: Multi-intent classification, entity extraction, and entity-relationship matching.
- 🌐 **Model-Agnostic & Native LLM Adapters**: Ready-to-use formatters and adapters for **Google Gemini**, **Anthropic Claude**, **OpenAI**, and generic OpenAI-compatible APIs (Ollama, vLLM).
- 🔌 **Native MCP Integration**: Discover tools dynamically from MCP servers or act as an intelligent proxy.
- 🛡️ **Security & Permission Filtering**: Automatically filters tools based on risk levels and user scopes/permissions.
- 🕸️ **Graph-Based Expansion**: Leverages entity-relationship and dependency graphs to discover related context tools.
- ⚡ **Zero-Dependency Core**: Lightweight default setup with in-memory vector store and zero-dep hash embeddings. Optional support for `sentence-transformers` and `pgvector`.

---

## Installation

```bash
# Core library (Zero external heavy ML dependencies)
pip install mcplens-ai

# With Sentence Transformers (Dense embeddings)
pip install mcplens-ai[sentence-transformers]

# With PostgreSQL + pgvector support
pip install mcplens-ai[pgvector]

# With Google Gemini / Anthropic adapters
pip install mcplens-ai[gemini,anthropic]

# Install all optional features
pip install mcplens-ai[all]
```

---

## Quickstart

```python
import asyncio
from mcplens import ToolRouter, MCPLensConfig, ToolMetadata

async def main():
    # 1. Initialize the Router
    router = ToolRouter(config=MCPLensConfig(max_tools=3))

    # 2. Register Tools (or auto-discover from MCP servers)
    router.register_tools([
        ToolMetadata(
            name="get_pod_logs",
            server="k8s-mcp",
            description="Retrieves log output from a Kubernetes pod",
            domain="kubernetes",
            resource="pod_logs",
            operation="read",
        ),
        ToolMetadata(
            name="get_consumer_lag",
            server="kafka-mcp",
            description="Checks lag metrics for Kafka consumer groups",
            domain="kafka",
            resource="consumer_group",
            operation="read",
        ),
        ToolMetadata(
            name="create_jira_ticket",
            server="jira-mcp",
            description="Creates a new Jira ticket",
            domain="jira",
            resource="issue",
            operation="create",
        ),
    ])

    # 3. Index Tools into vector & keyword search
    await router.index()

    # 4. Intelligent Retrieval for User Query
    tools = await router.retrieve("Why is my payment pod throwing errors?")

    for tool in tools:
        print(f"Name: {tool.name} | Server: {tool.server}")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## Native LLM Adapters

Expose retrieved tools directly in provider-specific formats:

### Google Gemini

```python
from mcplens.llm.gemini import GeminiAdapter

llm = GeminiAdapter(model="gemini-1.5-pro", api_key="YOUR_GEMINI_KEY")

response = await router.generate_with_llm(
    query="Show logs for payment pod",
    llm_provider=llm,
)
```

### Anthropic Claude

```python
from mcplens.llm.anthropic import AnthropicAdapter

llm = AnthropicAdapter(model="claude-3-5-sonnet-20241022", api_key="YOUR_CLAUDE_KEY")

response = await router.generate_with_llm(
    query="Show logs for payment pod",
    llm_provider=llm,
)
```

### Generic OpenAI-Compatible APIs (Ollama, vLLM, DeepSeek)

```python
from mcplens.llm.generic import GenericAdapter

# Ollama / Local LLM
llm = GenericAdapter(
    base_url="http://localhost:11434/v1",
    model="llama3.1",
    api_key="none",
)
```

---

## Multi-Step Dynamic Retrieval

For multi-step agent workflows:

```python
session = router.create_session(
    query="Find why payment service is failing and create a Jira ticket."
)

# Step 1: Initial tools
tools = await session.retrieve()
# Returns: [get_pod_logs, get_pod_status]

# LLM execution result
session.mark_tool_executed("get_pod_logs", "Kafka consumer timeout detected")

# Step 2: Session dynamically adapts tools based on updated state
tools = await session.retrieve()
# Returns: [get_consumer_lag, kafka_get_status]
```

---

## Observability & Metrics

```python
tools = await router.retrieve("Show my pod status")
metrics = router.last_metrics

print(f"Total tools available: {metrics.tools_available}")
print(f"Final selected tools:  {metrics.tools_final}")
print(f"Latency:               {metrics.total_latency_ms:.1f}ms")
print(f"Estimated token savings: ~{metrics.estimated_tokens_saved}")
```

---

## License

[MIT License](LICENSE)
