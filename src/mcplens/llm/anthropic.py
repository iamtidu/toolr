"""
mcplens.llm.anthropic
~~~~~~~~~~~~~~~~~~~

Anthropic Claude LLM adapter.
Install with: ``pip install toolr[anthropic]``
"""

from __future__ import annotations

import logging
from typing import Any, Optional

from mcplens.llm.base import LLMProvider, ToolFormatter
from mcplens.registry.models import NormalizedTool

logger = logging.getLogger(__name__)


class AnthropicAdapter(LLMProvider):
    """LLM adapter for Anthropic Claude.

    Wraps the ``anthropic`` SDK to provide tool-augmented
    generation with ToolR's NormalizedTool format.

    Args:
        api_key: Anthropic API key. If None, uses ANTHROPIC_API_KEY env var.
        model: Model name. Default: ``claude-sonnet-4-20250514``.

    Example::

        adapter = AnthropicAdapter(api_key="your-key")
        response = await adapter.generate(
            messages=[{"role": "user", "content": "Show my pods"}],
            tools=tools,
        )
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "claude-sonnet-4-20250514",
    ) -> None:
        try:
            import anthropic
        except ImportError:
            raise ImportError(
                "anthropic is required for AnthropicAdapter. "
                "Install it with: pip install toolr[anthropic]"
            )

        self._client = anthropic.AsyncAnthropic(api_key=api_key)
        self._model = model

    async def generate(
        self,
        messages: list[dict[str, Any]],
        tools: list[NormalizedTool] | None = None,
    ) -> dict[str, Any]:
        """Generate a response using Claude.

        Args:
            messages: Conversation messages (role + content dicts).
            tools: Optional tools available for tool use.

        Returns:
            Dict with 'content', 'tool_calls', and 'raw_response'.
        """
        kwargs: dict[str, Any] = {
            "model": self._model,
            "max_tokens": 4096,
            "messages": messages,
        }

        if tools:
            kwargs["tools"] = self.format_tools(tools)

        response = await self._client.messages.create(**kwargs)

        # Parse response
        result: dict[str, Any] = {
            "content": "",
            "tool_calls": [],
            "raw_response": response,
        }

        for block in response.content:
            if block.type == "text":
                result["content"] += block.text
            elif block.type == "tool_use":
                result["tool_calls"].append({
                    "id": block.id,
                    "name": block.name,
                    "arguments": block.input,
                })

        return result

    def format_tools(
        self,
        tools: list[NormalizedTool],
    ) -> list[dict[str, Any]]:
        """Convert tools to Anthropic tool use format."""
        return ToolFormatter.to_anthropic(tools)
