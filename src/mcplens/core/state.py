"""
mcplens.core.state
~~~~~~~~~~~~~~~~

Task state tracking for multi-step retrieval sessions.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class TaskState(BaseModel):
    """Tracks the evolving state of a multi-step tool retrieval session.

    As tools are executed and results come back, the task state
    is updated to inform subsequent retrieval passes (dynamic retrieval).

    Example::

        state = TaskState(original_query="Why is payment failing?")
        state.observations.append("Kafka consumer timeout detected")
        state.executed_tools.append("k8s_get_pod_logs")
    """

    original_query: str = ""
    current_goal: str = ""
    entities: list[str] = Field(default_factory=list)
    observations: list[str] = Field(default_factory=list)
    executed_tools: list[str] = Field(default_factory=list)
    failed_tools: list[str] = Field(default_factory=list)
    available_tools: list[str] = Field(default_factory=list)

    def update_after_execution(
        self,
        tool_name: str,
        result: str,
        success: bool = True,
    ) -> None:
        """Update state after a tool has been executed."""
        if success:
            self.executed_tools.append(tool_name)
            if result:
                self.observations.append(result)
        else:
            self.failed_tools.append(tool_name)

    def get_context_summary(self) -> str:
        """Generate a text summary of the current task state for re-retrieval."""
        parts = []
        if self.original_query:
            parts.append(f"Original query: {self.original_query}")
        if self.current_goal:
            parts.append(f"Current goal: {self.current_goal}")
        if self.observations:
            parts.append(f"Observations: {'; '.join(self.observations[-3:])}")
        if self.executed_tools:
            parts.append(f"Already used: {', '.join(self.executed_tools)}")
        return "\n".join(parts)
