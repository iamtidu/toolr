"""
mcplens.mcp.discovery
~~~~~~~~~~~~~~~~~~~

Tool discovery from MCP servers.
"""

from __future__ import annotations

import logging
from typing import Any, Protocol, runtime_checkable

from mcplens.registry.models import ToolMetadata
from mcplens.registry.normalizer import MetadataNormalizer

logger = logging.getLogger(__name__)


@runtime_checkable
class MCPClient(Protocol):
    """Protocol for MCP client implementations.

    Any object that has a ``list_tools()`` method returning tool
    definitions can be used as an MCP client with ToolR.
    """

    async def list_tools(self) -> list[dict[str, Any]]:
        """Return the list of tools from the MCP server."""
        ...


class MCPToolDiscovery:
    """Discovers and normalizes tools from MCP servers.

    Calls ``tools/list`` (via the client's ``list_tools()`` method)
    on an MCP server and converts the raw tool definitions into
    ``ToolMetadata`` objects with auto-inferred metadata.

    Args:
        auto_normalize: Whether to auto-infer missing metadata fields.

    Example::

        discovery = MCPToolDiscovery()
        tools = await discovery.discover(
            client=my_mcp_client,
            server_name="kubernetes",
        )
    """

    def __init__(self, auto_normalize: bool = True) -> None:
        self._normalizer = MetadataNormalizer()
        self._auto_normalize = auto_normalize

    async def discover(
        self,
        client: MCPClient,
        server_name: str = "",
    ) -> list[ToolMetadata]:
        """Discover tools from an MCP server.

        Args:
            client: An MCP client object with a ``list_tools()`` method.
            server_name: Name to assign to the server field of each tool.

        Returns:
            List of ToolMetadata discovered from the server.
        """
        raw_tools = await client.list_tools()
        logger.info(
            "Discovered %d tools from MCP server '%s'",
            len(raw_tools),
            server_name,
        )

        tools: list[ToolMetadata] = []
        for raw_tool in raw_tools:
            tool = self._parse_raw_tool(raw_tool, server_name)
            if self._auto_normalize:
                tool = self._normalizer.normalize(tool)
            tools.append(tool)

        return tools

    @staticmethod
    def _parse_raw_tool(
        raw: dict[str, Any],
        server_name: str,
    ) -> ToolMetadata:
        """Parse a raw MCP tool definition into ToolMetadata.

        MCP tool format typically includes:
        - name (str)
        - description (str)
        - inputSchema (dict)
        """
        return ToolMetadata(
            name=raw.get("name", ""),
            server=server_name,
            description=raw.get("description", ""),
            input_schema=raw.get("inputSchema", raw.get("input_schema", {})),
            # Additional fields from metadata if provided
            domain=raw.get("domain", ""),
            resource=raw.get("resource", ""),
            operation=raw.get("operation", ""),
            intents=raw.get("intents", []),
            entities=raw.get("entities", []),
            relationships=raw.get("relationships", []),
            dependencies=raw.get("dependencies", []),
            risk=raw.get("risk", "low"),
            permissions=raw.get("permissions", []),
        )
