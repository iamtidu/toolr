"""
mcplens.graph.dependencies
~~~~~~~~~~~~~~~~~~~~~~~~~

Tool dependency graph for managing execution order.
"""

from __future__ import annotations

import logging
from collections import defaultdict, deque

logger = logging.getLogger(__name__)


class DependencyGraph:
    """Manages tool dependency chains and execution ordering.

    Tools can declare dependencies on other tools. The dependency
    graph ensures that when a tool is selected, its prerequisites
    are also included in the tool set.

    Example::

        deps = DependencyGraph()
        deps.add("create_jira_ticket", ["get_pod_logs", "get_consumer_lag"])
        deps.add("get_consumer_lag", ["get_consumer_status"])

        # Get all tools needed before running create_jira_ticket
        chain = deps.get_dependency_chain("create_jira_ticket")
        # chain == ["get_consumer_status", "get_consumer_lag", "create_jira_ticket"]
    """

    def __init__(self) -> None:
        self._dependencies: dict[str, list[str]] = defaultdict(list)
        self._dependents: dict[str, list[str]] = defaultdict(list)

    def add(self, tool_name: str, depends_on: list[str]) -> None:
        """Register dependencies for a tool.

        Args:
            tool_name: The tool that has dependencies.
            depends_on: List of tool names this tool depends on.
        """
        self._dependencies[tool_name] = depends_on
        for dep in depends_on:
            self._dependents[dep].append(tool_name)

    def remove(self, tool_name: str) -> None:
        """Remove a tool and its dependency edges."""
        deps = self._dependencies.pop(tool_name, [])
        for dep in deps:
            if tool_name in self._dependents.get(dep, []):
                self._dependents[dep].remove(tool_name)

    def get_dependencies(self, tool_name: str) -> list[str]:
        """Get direct dependencies of a tool."""
        return self._dependencies.get(tool_name, [])

    def get_dependents(self, tool_name: str) -> list[str]:
        """Get tools that depend on this tool."""
        return self._dependents.get(tool_name, [])

    def get_dependency_chain(self, tool_name: str) -> list[str]:
        """Get the full dependency chain in topological order (BFS).

        Returns all transitive dependencies ending with the
        requested tool, in an order where dependencies come first.

        Args:
            tool_name: The target tool.

        Returns:
            Ordered list of tool names (dependencies first, target last).
        """
        visited: set[str] = set()
        order: list[str] = []
        queue: deque[str] = deque([tool_name])

        while queue:
            current = queue.popleft()
            if current in visited:
                continue
            visited.add(current)

            deps = self._dependencies.get(current, [])
            for dep in deps:
                if dep not in visited:
                    queue.append(dep)

            order.append(current)

        # Reverse so dependencies come first
        order.reverse()
        return order

    def expand_tools(self, tool_names: list[str]) -> list[str]:
        """Expand a list of tools to include all their dependencies.

        Args:
            tool_names: Initially selected tools.

        Returns:
            Expanded list including all transitive dependencies.
        """
        all_tools: list[str] = []
        seen: set[str] = set()

        for name in tool_names:
            chain = self.get_dependency_chain(name)
            for tool in chain:
                if tool not in seen:
                    seen.add(tool)
                    all_tools.append(tool)

        return all_tools

    def clear(self) -> None:
        """Clear all dependency information."""
        self._dependencies.clear()
        self._dependents.clear()
