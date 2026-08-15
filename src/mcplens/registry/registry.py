"""
mcplens.registry.registry
~~~~~~~~~~~~~~~~~~~~~~~~

Central tool registry that stores and manages all registered tool metadata.
"""

from __future__ import annotations

import logging
from typing import Optional

from mcplens.registry.models import ToolMetadata

logger = logging.getLogger(__name__)


class ToolRegistry:
    """In-memory registry of all available tools.

    The registry is the single source of truth for tool metadata.
    Tools can be added individually, in bulk, or discovered
    automatically from MCP servers.

    Example::

        registry = ToolRegistry()
        registry.add(ToolMetadata(
            name="get_jobs",
            description="Returns all jobs",
            domain="jobs",
            resource="job",
            operation="read",
        ))

        tool = registry.get("get_jobs")
        all_tools = registry.list_all()
    """

    def __init__(self) -> None:
        self._tools: dict[str, ToolMetadata] = {}

    def add(self, tool: ToolMetadata) -> None:
        """Register a tool. Overwrites if a tool with the same name exists."""
        self._tools[tool.name] = tool
        logger.debug("Registered tool: %s", tool.name)

    def add_many(self, tools: list[ToolMetadata]) -> None:
        """Register multiple tools at once."""
        for tool in tools:
            self.add(tool)

    def remove(self, name: str) -> bool:
        """Remove a tool by name. Returns True if it existed."""
        if name in self._tools:
            del self._tools[name]
            logger.debug("Removed tool: %s", name)
            return True
        return False

    def get(self, name: str) -> Optional[ToolMetadata]:
        """Get a tool by its exact name."""
        return self._tools.get(name)

    def list_all(self) -> list[ToolMetadata]:
        """Return all registered tools."""
        return list(self._tools.values())

    def list_names(self) -> list[str]:
        """Return all registered tool names."""
        return list(self._tools.keys())

    def list_by_server(self, server: str) -> list[ToolMetadata]:
        """Return all tools from a specific MCP server."""
        return [t for t in self._tools.values() if t.server == server]

    def list_by_domain(self, domain: str) -> list[ToolMetadata]:
        """Return all tools in a specific domain."""
        return [t for t in self._tools.values() if t.domain == domain]

    def list_by_entity(self, entity: str) -> list[ToolMetadata]:
        """Return all tools that reference a specific entity."""
        return [
            t for t in self._tools.values()
            if entity in t.entities
        ]

    def clear(self) -> None:
        """Remove all registered tools."""
        self._tools.clear()

    @property
    def count(self) -> int:
        """Number of registered tools."""
        return len(self._tools)

    def get_all_entities(self) -> set[str]:
        """Collect all unique entities across all tools."""
        entities: set[str] = set()
        for tool in self._tools.values():
            entities.update(tool.entities)
        return entities

    def get_all_domains(self) -> set[str]:
        """Collect all unique domains across all tools."""
        return {t.domain for t in self._tools.values() if t.domain}
