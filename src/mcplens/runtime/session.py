"""
mcplens.runtime.session
~~~~~~~~~~~~~~~~~~~~~

Multi-step retrieval session with dynamic tool discovery.
"""

from __future__ import annotations

import logging
from typing import Any, Optional, TYPE_CHECKING

from mcplens.core.state import TaskState
from mcplens.registry.models import NormalizedTool

if TYPE_CHECKING:
    from mcplens.core.router import ToolRouter

logger = logging.getLogger(__name__)


class Session:
    """Manages a multi-step tool retrieval session.

    A session tracks the evolving task state across multiple
    retrieval and execution rounds, enabling dynamic tool
    discovery where later retrieval passes are informed by
    the results of earlier tool executions.

    Example::

        session = Session(router=router, query="Why is payment failing?")

        # Round 1: initial tools
        tools = await session.retrieve()
        # ... LLM calls k8s_get_pod_logs -> "Kafka consumer timeout"

        # Update state with observation
        session.add_observation("Kafka consumer timeout detected")
        session.mark_tool_executed("k8s_get_pod_logs")

        # Round 2: retrieval adapts based on new context
        tools = await session.retrieve()
        # Now returns kafka-related tools
    """

    def __init__(
        self,
        router: ToolRouter,
        query: str,
        user_permissions: Optional[list[str]] = None,
    ) -> None:
        self._router = router
        self._state = TaskState(original_query=query, current_goal=query)
        self._user_permissions = user_permissions
        self._round = 0

    @property
    def state(self) -> TaskState:
        """Access the current task state."""
        return self._state

    @property
    def round(self) -> int:
        """Current retrieval round number."""
        return self._round

    async def retrieve(self) -> list[NormalizedTool]:
        """Retrieve tools based on current task state.

        On the first call, uses the original query.
        On subsequent calls, incorporates observations
        and execution history for re-retrieval.

        Returns:
            List of NormalizedTool suitable for LLM consumption.
        """
        self._round += 1

        # Build retrieval query from state
        if self._round == 1:
            query = self._state.original_query
        else:
            # Use enriched context for re-retrieval
            query = self._state.get_context_summary()
            if self._state.current_goal:
                query = self._state.current_goal

        logger.info(
            "Session round %d: retrieving tools for: %s",
            self._round,
            query[:100],
        )

        # Use the router's retrieve method
        tools = await self._router.retrieve(
            query=query,
            user_permissions=self._user_permissions,
            exclude_tools=self._state.executed_tools,
        )

        # Update state with available tools
        self._state.available_tools = [t.name for t in tools]

        return tools

    def add_observation(self, observation: str) -> None:
        """Add an observation from a tool execution result.

        Observations inform subsequent retrieval rounds.
        """
        self._state.observations.append(observation)
        logger.debug("Session observation: %s", observation[:100])

    def mark_tool_executed(
        self,
        tool_name: str,
        result: str = "",
        success: bool = True,
    ) -> None:
        """Mark a tool as having been executed.

        Args:
            tool_name: Name of the executed tool.
            result: Tool execution result (used as observation).
            success: Whether execution succeeded.
        """
        self._state.update_after_execution(tool_name, result, success)

    def update_goal(self, new_goal: str) -> None:
        """Update the current goal for the next retrieval round."""
        self._state.current_goal = new_goal
        logger.debug("Session goal updated: %s", new_goal[:100])

    def get_summary(self) -> dict[str, Any]:
        """Get a summary of the session state."""
        return {
            "round": self._round,
            "original_query": self._state.original_query,
            "current_goal": self._state.current_goal,
            "executed_tools": self._state.executed_tools,
            "failed_tools": self._state.failed_tools,
            "available_tools": self._state.available_tools,
            "observations_count": len(self._state.observations),
        }
