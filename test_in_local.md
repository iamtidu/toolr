# Testing ToolR Locally — Step-by-Step Guide

This guide walks you through testing the ToolR library on your local machine with **100+ tools**, running queries, and seeing the intelligent tool selection in action.

---

## Prerequisites

- **Python 3.10+** installed
- **pip** package manager

---

## Required Libraries

ToolR's core has only **2 dependencies**:

| Library | Version | Purpose |
|---------|---------|---------|
| `pydantic` | >= 2.0 | Data models and validation |
| `numpy` | >= 1.24 | Vector math (cosine similarity) |

**Dev/test dependencies:**

| Library | Version | Purpose |
|---------|---------|---------|
| `pytest` | >= 7.0 | Test runner |
| `pytest-asyncio` | >= 0.21 | Async test support |

**Optional (NOT required for local testing):**

| Library | Install Command | Purpose |
|---------|----------------|---------|
| `sentence-transformers` | `pip install toolr[sentence-transformers]` | Production-quality embeddings |
| `asyncpg` + `pgvector` | `pip install toolr[pgvector]` | PostgreSQL vector store |
| `google-generativeai` | `pip install toolr[gemini]` | Gemini LLM adapter |
| `anthropic` | `pip install toolr[anthropic]` | Claude LLM adapter |
| `httpx` | `pip install httpx` | Generic LLM adapter (Ollama/vLLM) |

> **Note:** For local testing, you need **zero optional dependencies**. ToolR ships with an in-memory vector store and a zero-dependency embedding provider.

---

## Step 1 — Install ToolR

### Option A: Install from the source directory (recommended)

```bash
cd E:\Vibe Coding\mcp_tool_finder
pip install -e ".[dev]"
```

### Option B: Create a new project and import ToolR

```bash
# Create your test project
mkdir E:\Vibe Coding\my_toolr_test
cd E:\Vibe Coding\my_toolr_test

# Install ToolR from local source
pip install -e "E:\Vibe Coding\mcp_tool_finder[dev]"
```

**Verify installation:**

```bash
python -c "from toolr import ToolRouter; print('ToolR installed successfully!')"
```

---

## Step 2 — Run the Pre-Built Demo (Quickest Way)

A ready-to-run demo script with **123 tools** across 9 MCP servers is included:

```bash
cd E:\Vibe Coding\mcp_tool_finder
python demo_100_tools.py
```

This will:
1. Register 123 tools from 9 domains (Kubernetes, Kafka, Jira, GitHub, Database, Monitoring, CI/CD, Jobs, Devices)
2. Build the search index
3. Run 15 test queries and show which tools are selected
4. Drop into **interactive mode** where you can type your own queries

### What You'll See

```
======================================================================
  ToolR Demo -- 100+ MCP Tools Test
======================================================================

[+] Registering 123 tools across 9 MCP servers...
    OK - Registered in 15.2ms

[+] Building search index (embeddings + BM25)...
    OK - Indexed in 35.4ms

[*] Router Stats:
    Total tools:  123
    Domains:      cicd, database, devices, github, jira, jobs, kafka, kubernetes, monitoring, users
    Entities:     35 unique entities

======================================================================
  RETRIEVAL RESULTS
======================================================================

----------------------------------------------------------------------
  Query 1: "How many jobs do I have which are added to some groups?"
----------------------------------------------------------------------

  >> Selected 3 tools (from 123 available):
     * jobs_get_group_jobs                  [jobs-mcp]
       Get all jobs assigned to a specific group
     * jobs_get_jobs                        [jobs-mcp]
       List all jobs
     * jobs_get_groups                      [jobs-mcp]
       List all job groups

  Pipeline:
     Available:      123
     Retrieved:      30
     After filter:   20
     Final:          3
     Latency:        6.8ms
     Tokens saved:   ~3050

----------------------------------------------------------------------
  Query 4: "Delete the old staging Kafka topic"
----------------------------------------------------------------------

  >> Selected 2 tools (from 123 available):
     * kafka_delete_topic                   [kafka-mcp]
       Delete a Kafka topic permanently
     * kafka_get_topic                      [kafka-mcp]
       Get details of a specific Kafka topic

======================================================================
  SUMMARY
======================================================================

  Total tools registered:   123
  Tokens if ALL sent:       ~3150
  Tools returned per query: <=5
  Context reduction:        ~96%+

======================================================================
  INTERACTIVE MODE -- Type your own queries (type 'quit' to exit)
======================================================================

> Your query: Why is the database slow?

  >> 5 tools selected (from 123):
     * db_get_slow_queries                  [database-mcp]
     * db_get_connections                   [database-mcp]
     * db_get_replication_status            [database-mcp]
     * db_run_query                         [database-mcp]
     * db_list_databases                    [database-mcp]

  Latency: 5.2ms | Tokens saved: ~3025
```

---

## Step 3 — Write Your Own Test Script

Create a new file `my_test.py`:

```python
import asyncio
from toolr import ToolRouter, ToolRConfig, ToolMetadata

async def main():
    # 1. Create router
    router = ToolRouter(config=ToolRConfig(
        max_tools=5,          # Return at most 5 tools
        max_tool_tokens=4000, # Token budget
    ))

    # 2. Register your tools
    router.register_tools([
        ToolMetadata(
            name="get_users",
            server="my-api",
            description="List all users in the system",
            domain="users",
            resource="user",
            operation="read",
            entities=["user"],
            intents=["list", "find"],
        ),
        ToolMetadata(
            name="create_user",
            server="my-api",
            description="Create a new user account",
            domain="users",
            resource="user",
            operation="write",
            entities=["user"],
            intents=["create"],
        ),
        # ... add more tools here
    ])

    # 3. Build the index
    await router.index()

    # 4. Query
    tools = await router.retrieve("Show me all users")
    
    print(f"Selected {len(tools)} tools:")
    for t in tools:
        print(f"  - {t.name}: {t.description}")
    
    # 5. Check metrics
    m = router.last_metrics
    print(f"\nAvailable: {m.tools_available} -> Final: {m.tools_final}")
    print(f"Latency: {m.total_latency_ms:.1f}ms")

asyncio.run(main())
```

Run it:

```bash
python my_test.py
```

---

## Step 4 — Test with a Separate Project

If you want a completely separate project that imports ToolR:

```bash
# 1. Create project directory
mkdir E:\Vibe Coding\my_app
cd E:\Vibe Coding\my_app

# 2. Install ToolR from the local source
pip install -e "E:\Vibe Coding\mcp_tool_finder"

# 3. Verify
python -c "from toolr import ToolRouter; print('Ready!')"

# 4. Create your script (copy the example from Step 3 into my_app/main.py)

# 5. Run
python main.py
```

---

## Step 5 — Test with MCP Server Discovery (Mock)

If you want to simulate MCP server discovery instead of manual registration:

```python
import asyncio
from toolr import ToolRouter

class MyMockMCPServer:
    """Simulates an MCP server with tools/list"""
    
    async def list_tools(self):
        return [
            {
                "name": "get_orders",
                "description": "List all customer orders",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "status": {"type": "string", "enum": ["pending", "shipped", "delivered"]},
                        "limit": {"type": "integer", "default": 50}
                    }
                }
            },
            {
                "name": "create_order",
                "description": "Place a new customer order",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "customer_id": {"type": "string"},
                        "items": {"type": "array"}
                    },
                    "required": ["customer_id", "items"]
                }
            },
            {
                "name": "cancel_order",
                "description": "Cancel an existing order",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "order_id": {"type": "string"}
                    },
                    "required": ["order_id"]
                }
            },
        ]

async def main():
    router = ToolRouter()

    # Auto-discover tools from MCP server
    tools = await router.register_mcp(
        name="orders-mcp",
        client=MyMockMCPServer(),
    )
    print(f"Discovered {len(tools)} tools from MCP server")

    # ToolR auto-infers metadata:
    for tool in tools:
        print(f"  {tool.name}: operation={tool.operation}, entities={tool.entities}")

    await router.index()

    # Query
    result = await router.retrieve("Show me pending orders")
    for t in result:
        print(f"  -> {t.name}: {t.description}")

asyncio.run(main())
```

---

## Step 6 — Run the Unit Tests

```bash
cd E:\Vibe Coding\mcp_tool_finder
python -m pytest tests/test_toolr.py -v
```

Expected output:

```
============================= 49 passed in 0.64s ==============================
```

---

## Step 7 — Run Benchmarks

```python
import asyncio
from toolr import ToolRouter, ToolMetadata
from toolr.benchmarks.dataset import BenchmarkDataset, BenchmarkQuery
from toolr.benchmarks.runner import BenchmarkRunner

async def main():
    router = ToolRouter()

    # Register your tools (use the demo_100_tools.py tools or your own)
    router.register_tools([...])  # Add your tools here
    await router.index()

    # Create benchmark
    dataset = BenchmarkDataset(name="My Benchmark")
    dataset.add(BenchmarkQuery(
        query="How many jobs are in groups?",
        required_tools=["jobs_get_group_jobs"],
    ))
    dataset.add(BenchmarkQuery(
        query="Delete the Kafka topic",
        required_tools=["kafka_delete_topic"],
    ))

    # Run
    runner = BenchmarkRunner(router)
    result = await runner.run(dataset)
    print(result.summary())

asyncio.run(main())
```

---

## Query Examples to Try

Here are some queries to test in interactive mode:

| Query | Expected Domain |
|-------|----------------|
| "How many jobs are assigned to groups?" | Jobs |
| "Show me pod logs for the payment service" | Kubernetes |
| "Why is the Kafka consumer lagging?" | Kafka |
| "Delete the staging Kafka topic" | Kafka |
| "Create a Jira ticket for the outage" | Jira |
| "Scale payment service to 10 replicas" | Kubernetes |
| "List all offline devices" | Devices |
| "Show open pull requests" | GitHub |
| "Check database replication lag" | Database |
| "Restart the failed payment service" | Kubernetes |
| "Show active monitoring alerts" | Monitoring |
| "Trigger the CI/CD pipeline" | CI/CD |
| "Rollback production deployment" | CI/CD / K8s |
| "How many active database connections?" | Database |
| "Get test results from latest build" | CI/CD |
| "Assign a role to the new user" | Users |
| "Reboot the offline device" | Devices |

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'toolr'"

```bash
pip install -e "E:\Vibe Coding\mcp_tool_finder"
```

### "No module named 'pydantic'"

```bash
pip install pydantic numpy
```

### "UnicodeEncodeError" on Windows

The demo script uses ASCII characters only. If you write your own script with emojis, set the environment:

```bash
set PYTHONIOENCODING=utf-8
python my_script.py
```

### Tests fail with "No module named 'pytest'"

```bash
pip install pytest pytest-asyncio
```

---

## Summary

| What | Command |
|------|---------|
| Install ToolR | `pip install -e "E:\Vibe Coding\mcp_tool_finder[dev]"` |
| Run demo (123 tools) | `python demo_100_tools.py` |
| Run tests (49 tests) | `python -m pytest tests/test_toolr.py -v` |
| Core deps only | `pip install pydantic numpy` |
| All deps | `pip install pydantic numpy pytest pytest-asyncio` |
