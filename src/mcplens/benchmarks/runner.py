"""
mcplens.benchmarks.runner
~~~~~~~~~~~~~~~~~~~~~~~

Benchmark runner for evaluating tool retrieval quality.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from mcplens.benchmarks.dataset import BenchmarkDataset, BenchmarkQuery

if TYPE_CHECKING:
    from mcplens.core.router import ToolRouter

logger = logging.getLogger(__name__)


@dataclass
class QueryResult:
    """Result of a single benchmark query evaluation."""

    query: str
    required_tools: list[str]
    retrieved_tools: list[str]
    recall_at_1: float = 0.0
    recall_at_3: float = 0.0
    recall_at_5: float = 0.0
    mrr: float = 0.0
    latency_ms: float = 0.0
    tokens_used: int = 0


@dataclass
class BenchmarkResult:
    """Aggregate benchmark results."""

    dataset_name: str = ""
    total_queries: int = 0
    query_results: list[QueryResult] = field(default_factory=list)

    @property
    def avg_recall_at_1(self) -> float:
        if not self.query_results:
            return 0.0
        return sum(r.recall_at_1 for r in self.query_results) / len(self.query_results)

    @property
    def avg_recall_at_3(self) -> float:
        if not self.query_results:
            return 0.0
        return sum(r.recall_at_3 for r in self.query_results) / len(self.query_results)

    @property
    def avg_recall_at_5(self) -> float:
        if not self.query_results:
            return 0.0
        return sum(r.recall_at_5 for r in self.query_results) / len(self.query_results)

    @property
    def avg_mrr(self) -> float:
        if not self.query_results:
            return 0.0
        return sum(r.mrr for r in self.query_results) / len(self.query_results)

    @property
    def avg_latency_ms(self) -> float:
        if not self.query_results:
            return 0.0
        return sum(r.latency_ms for r in self.query_results) / len(self.query_results)

    @property
    def avg_tokens(self) -> float:
        if not self.query_results:
            return 0.0
        return sum(r.tokens_used for r in self.query_results) / len(self.query_results)

    def summary(self) -> str:
        """Generate a human-readable summary of benchmark results."""
        lines = [
            f"Benchmark: {self.dataset_name}",
            f"Total queries: {self.total_queries}",
            f"",
            f"Recall@1: {self.avg_recall_at_1:.2%}",
            f"Recall@3: {self.avg_recall_at_3:.2%}",
            f"Recall@5: {self.avg_recall_at_5:.2%}",
            f"MRR:      {self.avg_mrr:.4f}",
            f"",
            f"Avg latency: {self.avg_latency_ms:.1f}ms",
            f"Avg tokens:  {self.avg_tokens:.0f}",
        ]
        return "\n".join(lines)


class BenchmarkRunner:
    """Runs benchmark evaluations on a ToolRouter.

    Measures retrieval quality (Recall@K, MRR) and efficiency
    (latency, token usage) across a dataset of queries.

    Args:
        router: The ToolRouter to evaluate.

    Example::

        runner = BenchmarkRunner(router)
        dataset = BenchmarkDataset.default()
        result = await runner.run(dataset)
        print(result.summary())
    """

    def __init__(self, router: ToolRouter) -> None:
        self._router = router

    async def run(self, dataset: BenchmarkDataset) -> BenchmarkResult:
        """Run all benchmark queries and compute metrics.

        Args:
            dataset: The benchmark dataset to evaluate.

        Returns:
            BenchmarkResult with aggregate and per-query metrics.
        """
        result = BenchmarkResult(
            dataset_name=dataset.name,
            total_queries=len(dataset),
        )

        for benchmark_query in dataset:
            query_result = await self._evaluate_query(benchmark_query)
            result.query_results.append(query_result)

        logger.info(
            "Benchmark complete: %d queries, Recall@3=%.2f%%, MRR=%.4f",
            result.total_queries,
            result.avg_recall_at_3 * 100,
            result.avg_mrr,
        )

        return result

    async def _evaluate_query(
        self,
        benchmark: BenchmarkQuery,
    ) -> QueryResult:
        """Evaluate a single benchmark query.

        Measures recall at various K values and mean reciprocal rank.
        """
        start = time.perf_counter()
        retrieved = await self._router.retrieve(benchmark.query)
        latency_ms = (time.perf_counter() - start) * 1000

        retrieved_names = [t.name for t in retrieved]
        tokens_used = sum(t.input_schema.__len__() for t in retrieved)

        # Compute recall at K
        required_set = set(benchmark.required_tools)

        def recall_at_k(k: int) -> float:
            if not required_set:
                return 1.0
            top_k = set(retrieved_names[:k])
            found = required_set & top_k
            return len(found) / len(required_set)

        # Compute MRR (Mean Reciprocal Rank)
        mrr = 0.0
        for required_tool in benchmark.required_tools:
            if required_tool in retrieved_names:
                rank = retrieved_names.index(required_tool) + 1
                mrr = max(mrr, 1.0 / rank)

        return QueryResult(
            query=benchmark.query,
            required_tools=benchmark.required_tools,
            retrieved_tools=retrieved_names,
            recall_at_1=recall_at_k(1),
            recall_at_3=recall_at_k(3),
            recall_at_5=recall_at_k(5),
            mrr=mrr,
            latency_ms=latency_ms,
            tokens_used=tokens_used,
        )
