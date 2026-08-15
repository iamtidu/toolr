"""
mcplens.mcp.proxy
~~~~~~~~~~~~~~~

MCP proxy layer that routes tool calls to the correct MCP server.
"""

from __future__ import annotations

import logging
from typing import Any, Protocol, runtime_checkable

logger = logging.getLogger(__name__)


@runtime_checkable
class MCPExecutor(Protocol):
    """Protocol for MCP tool execution.

    Any object that can call a tool by name with arguments
    can serve as an MCP executor.
    """

    async def call_tool(
        self,
        name: str,
        arguments: dict[str, Any],
    ) -> Any:
        """Execute a tool call on the MCP server."""
        ...


class MCPProxy:
    """Routes tool calls to the appropriate MCP server.

    The proxy maintains a mapping from tool names to their
    source MCP servers, so the LLM only needs to know about
    tool names without worrying about routing.

    Example::

        proxy = MCPProxy()
        proxy.register_server("kubernetes", k8s_client)
        proxy.register_server("kafka", kafka_client)

        # Map tools to servers
        proxy.register_tool("get_pods", "kubernetes")
        proxy.register_tool("get_topics", "kafka")

        # Execute
        result = await proxy.call_tool("get_pods", {"namespace": "default"})
    """

    def __init__(self) -> None:
        self._servers: dict[str, MCPExecutor] = {}
        self._tool_to_server: dict[str, str] = {}

    def register_server(self, name: str, client: MCPExecutor) -> None:
        """Register an MCP server for tool execution.

        Args:
            name: Server name identifier.
            client: MCP client that can execute tool calls.
        """
        self._servers[name] = client
        logger.debug("Registered MCP server: %s", name)

    def register_tool(self, tool_name: str, server_name: str) -> None:
        """Map a tool name to its source MCP server.

        Args:
            tool_name: Name of the tool.
            server_name: Name of the server that hosts this tool.
        """
        self._tool_to_server[tool_name] = server_name

    def register_tools(self, tool_names: list[str], server_name: str) -> None:
        """Map multiple tool names to a server."""
        for name in tool_names:
            self._tool_to_server[name] = server_name

    async def call_tool(
        self,
        name: str,
        arguments: dict[str, Any] | None = None,
    ) -> Any:
        """Route a tool call to the appropriate MCP server.

        Args:
            name: Tool name to execute.
            arguments: Tool input arguments.

        Returns:
            The tool execution result.

        Raises:
            ValueError: If the tool or its server is not registered.
        """
        server_name = self._tool_to_server.get(name)
        if not server_name:
            raise ValueError(
                f"Tool '{name}' is not mapped to any MCP server. "
                f"Known tools: {list(self._tool_to_server.keys())}"
            )

        server = self._servers.get(server_name)
        if not server:
            raise ValueError(
                f"MCP server '{server_name}' is not registered. "
                f"Known servers: {list(self._servers.keys())}"
            )

        logger.debug("Calling tool '%s' on server '%s'", name, server_name)
        result = await server.call_tool(name, arguments or {})
        return result

    def get_server_for_tool(self, tool_name: str) -> str | None:
        """Look up which server a tool belongs to."""
        return self._tool_to_server.get(tool_name)

    def list_servers(self) -> list[str]:
        """List all registered server names."""
        return list(self._servers.keys())
