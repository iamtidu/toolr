"""
mcplens.runtime.executor
~~~~~~~~~~~~~~~~~~~~~~

Tool execution engine that routes calls through the MCP proxy
and updates task state.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from typing import Any

from mcplens.core.state import TaskState
from mcplens.mcp.proxy import MCPProxy

logger = logging.getLogger(__name__)


@dataclass
class ExecutionResult:
    """Result of a tool execution."""

    tool_name: str
    success: bool
    result: Any = None
    error: str = ""
    duration_ms: float = 0.0


@dataclass
class ExecutionHistory:
    """Tracks all tool executions in a session."""

    executions: list[ExecutionResult] = field(default_factory=list)

    @property
    def total_executions(self) -> int:
        return len(self.executions)

    @property
    def successful(self) -> int:
        return sum(1 for e in self.executions if e.success)

    @property
    def failed(self) -> int:
        return sum(1 for e in self.executions if not e.success)

    def get_last(self, n: int = 5) -> list[ExecutionResult]:
        return self.executions[-n:]


class ToolExecutor:
    """Executes tool calls via the MCP proxy and tracks results.

    The executor wraps tool execution with timing, error handling,
    and automatic task state updates. It maintains a history of
    all executions for diagnostic and adaptive retrieval purposes.

    Args:
        proxy: MCP proxy for routing tool calls.

    Example::

        executor = ToolExecutor(proxy=mcp_proxy)
        result = await executor.execute(
            tool_name="get_pods",
            arguments={"namespace": "default"},
            task_state=state,
        )
    """

    def __init__(self, proxy: MCPProxy) -> None:
        self._proxy = proxy
        self._history = ExecutionHistory()

    @property
    def history(self) -> ExecutionHistory:
        """Access the execution history."""
        return self._history

    async def execute(
        self,
        tool_name: str,
        arguments: dict[str, Any] | None = None,
        task_state: TaskState | None = None,
    ) -> ExecutionResult:
        """Execute a tool call and update task state.

        Args:
            tool_name: Name of the tool to execute.
            arguments: Tool input arguments.
            task_state: Optional task state to update after execution.

        Returns:
            ExecutionResult with the tool output or error.
        """
        start = time.perf_counter()

        try:
            result = await self._proxy.call_tool(tool_name, arguments or {})
            duration_ms = (time.perf_counter() - start) * 1000

            execution = ExecutionResult(
                tool_name=tool_name,
                success=True,
                result=result,
                duration_ms=duration_ms,
            )

            logger.info(
                "Tool '%s' executed successfully in %.1fms",
                tool_name,
                duration_ms,
            )

        except Exception as exc:
            duration_ms = (time.perf_counter() - start) * 1000

            execution = ExecutionResult(
                tool_name=tool_name,
                success=False,
                error=str(exc),
                duration_ms=duration_ms,
            )

            logger.error(
                "Tool '%s' failed after %.1fms: %s",
                tool_name,
                duration_ms,
                exc,
            )

        self._history.executions.append(execution)

        # Update task state
        if task_state:
            result_str = str(execution.result) if execution.success else ""
            task_state.update_after_execution(
                tool_name=tool_name,
                result=result_str,
                success=execution.success,
            )

        return execution

    async def execute_many(
        self,
        calls: list[tuple[str, dict[str, Any]]],
        task_state: TaskState | None = None,
    ) -> list[ExecutionResult]:
        """Execute multiple tool calls sequentially.

        Args:
            calls: List of (tool_name, arguments) tuples.
            task_state: Optional task state to update.

        Returns:
            List of ExecutionResult for each call.
        """
        results = []
        for tool_name, arguments in calls:
            result = await self.execute(tool_name, arguments, task_state)
            results.append(result)
        return results
