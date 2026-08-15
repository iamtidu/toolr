"""
mcplens.benchmarks.dataset
~~~~~~~~~~~~~~~~~~~~~~~~~

Benchmark dataset definitions for evaluating tool retrieval quality.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class BenchmarkQuery:
    """A single benchmark query with expected results."""

    query: str
    required_tools: list[str]
    optional_tools: list[str] = field(default_factory=list)
    description: str = ""


class BenchmarkDataset:
    """Collection of benchmark queries for evaluation.

    Each benchmark query defines the expected tools that should be
    retrieved. Use this to measure Recall@K, MRR, and other metrics.

    Example::

        dataset = BenchmarkDataset(name="MCP Tools Benchmark")
        dataset.add(BenchmarkQuery(
            query="How many jobs are assigned to groups?",
            required_tools=["get_group_jobs"],
        ))

        # Or use the built-in default benchmark
        dataset = BenchmarkDataset.default()
    """

    def __init__(self, name: str = "default") -> None:
        self.name = name
        self.queries: list[BenchmarkQuery] = []

    def add(self, query: BenchmarkQuery) -> None:
        """Add a benchmark query."""
        self.queries.append(query)

    def add_many(self, queries: list[BenchmarkQuery]) -> None:
        """Add multiple benchmark queries."""
        self.queries.extend(queries)

    def __len__(self) -> int:
        return len(self.queries)

    def __iter__(self):
        return iter(self.queries)

    @classmethod
    def default(cls) -> BenchmarkDataset:
        """Create the default benchmark dataset from the design doc.

        Includes representative queries across domains and operations.
        """
        dataset = cls(name="ToolR Default Benchmark")
        dataset.add_many([
            BenchmarkQuery(
                query="How many jobs are assigned to groups?",
                required_tools=["get_group_jobs"],
                optional_tools=["get_jobs", "get_groups"],
                description="Count query with relationship",
            ),
            BenchmarkQuery(
                query="Delete the payment Kafka topic.",
                required_tools=["delete_kafka_topic"],
                description="Destructive operation on specific resource",
            ),
            BenchmarkQuery(
                query="Show logs of the payment pod.",
                required_tools=["get_pod_logs"],
                optional_tools=["get_pod_status"],
                description="Read logs for a specific pod",
            ),
            BenchmarkQuery(
                query="Restart the failed payment service.",
                required_tools=["restart_service"],
                optional_tools=["get_service_status"],
                description="Admin operation on a service",
            ),
            BenchmarkQuery(
                query="Create a Jira ticket for this error.",
                required_tools=["create_jira_issue"],
                description="Create operation in external system",
            ),
            BenchmarkQuery(
                query="Find devices belonging to group A.",
                required_tools=["get_group_devices"],
                optional_tools=["get_devices"],
                description="Find with entity relationship",
            ),
            BenchmarkQuery(
                query="How many devices are offline?",
                required_tools=["get_devices"],
                optional_tools=["get_device_status"],
                description="Count query with status filter",
            ),
            BenchmarkQuery(
                query="Why is my payment Kafka consumer slow?",
                required_tools=["get_consumer_lag", "get_consumer_status"],
                optional_tools=["get_topic_config"],
                description="Diagnostic query requiring multiple tools",
            ),
            BenchmarkQuery(
                query="Scale the payment service to 5 replicas.",
                required_tools=["scale_deployment"],
                description="Admin scaling operation",
            ),
            BenchmarkQuery(
                query="What is the status of all pods in the production namespace?",
                required_tools=["get_pods"],
                optional_tools=["get_pod_status"],
                description="List operation with namespace filter",
            ),
        ])
        return dataset
