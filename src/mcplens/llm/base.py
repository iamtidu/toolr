"""
mcplens.llm.base
~~~~~~~~~~~~~~

Abstract base for LLM provider adapters and tool format conversion.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from mcplens.registry.models import NormalizedTool


class LLMProvider(ABC):
    """Abstract base for LLM provider adapters.

    Subclass this to integrate any LLM API. The adapter handles
    converting ToolR's NormalizedTool format into the provider's
    expected tool/function schema and executing generation calls.

    Example::

        class MyLLM(LLMProvider):
            async def generate(self, messages, tools=None):
                ...
            def format_tools(self, tools):
                ...
    """

    @abstractmethod
    async def generate(
        self,
        messages: list[dict[str, Any]],
        tools: list[NormalizedTool] | None = None,
    ) -> dict[str, Any]:
        """Generate a response, optionally with tool use.

        Args:
            messages: Conversation messages in standard format.
            tools: Optional list of tools the LLM can call.

        Returns:
            Provider-specific response dict.
        """
        ...

    @abstractmethod
    def format_tools(
        self,
        tools: list[NormalizedTool],
    ) -> list[dict[str, Any]]:
        """Convert NormalizedTool list to provider-specific format.

        Args:
            tools: Tools in ToolR's normalized format.

        Returns:
            Tools in the provider's expected format.
        """
        ...


class ToolFormatter:
    """Utility for converting NormalizedTool to various provider formats."""

    @staticmethod
    def to_openai_compatible(tools: list[NormalizedTool]) -> list[dict[str, Any]]:
        """Convert to OpenAI-compatible function calling format.

        This format is also used by Ollama, vLLM, and other
        OpenAI-compatible APIs.
        """
        result = []
        for tool in tools:
            result.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.input_schema or {
                        "type": "object",
                        "properties": {},
                    },
                },
            })
        return result

    @staticmethod
    def to_anthropic(tools: list[NormalizedTool]) -> list[dict[str, Any]]:
        """Convert to Anthropic tool use format."""
        result = []
        for tool in tools:
            result.append({
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.input_schema or {
                    "type": "object",
                    "properties": {},
                },
            })
        return result

    @staticmethod
    def to_gemini(tools: list[NormalizedTool]) -> list[dict[str, Any]]:
        """Convert to Gemini function calling format."""
        functions = []
        for tool in tools:
            func_decl: dict[str, Any] = {
                "name": tool.name,
                "description": tool.description,
            }
            if tool.input_schema:
                # Gemini uses 'parameters' with OpenAPI-style schema
                func_decl["parameters"] = tool.input_schema
            functions.append(func_decl)

        return [{"function_declarations": functions}]
