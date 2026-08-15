"""
mcplens.llm.generic
~~~~~~~~~~~~~~~~~

Generic OpenAI-compatible LLM adapter.

Works with any API that follows the OpenAI chat completions format,
including Ollama, vLLM, LM Studio, and self-hosted models.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Optional

from mcplens.llm.base import LLMProvider, ToolFormatter
from mcplens.registry.models import NormalizedTool

logger = logging.getLogger(__name__)


class GenericAdapter(LLMProvider):
    """OpenAI-compatible LLM adapter for self-hosted and third-party models.

    Works with any API that follows the OpenAI chat completions format.
    Uses ``httpx`` for async HTTP requests — no SDK dependency required.

    Args:
        base_url: API base URL (e.g. ``http://localhost:11434/v1`` for Ollama).
        model: Model name.
        api_key: Optional API key. Use ``"none"`` for local servers.
        extra_headers: Optional extra HTTP headers.

    Example::

        # Ollama
        adapter = GenericAdapter(
            base_url="http://localhost:11434/v1",
            model="llama3.1",
            api_key="none",
        )

        # vLLM
        adapter = GenericAdapter(
            base_url="http://localhost:8000/v1",
            model="Qwen/Qwen2-72B-Instruct",
        )

        # Any OpenAI-compatible API
        adapter = GenericAdapter(
            base_url="https://my-model-server.com/v1",
            model="my-model",
            api_key="my-key",
        )

        response = await adapter.generate(
            messages=[{"role": "user", "content": "Hello"}],
            tools=my_tools,
        )
    """

    def __init__(
        self,
        base_url: str,
        model: str,
        api_key: str = "",
        extra_headers: Optional[dict[str, str]] = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._api_key = api_key
        self._extra_headers = extra_headers or {}

    async def generate(
        self,
        messages: list[dict[str, Any]],
        tools: list[NormalizedTool] | None = None,
    ) -> dict[str, Any]:
        """Generate a response using the OpenAI-compatible API.

        Args:
            messages: Conversation messages.
            tools: Optional tools for function calling.

        Returns:
            Dict with 'content', 'tool_calls', and 'raw_response'.
        """
        try:
            import httpx
        except ImportError:
            raise ImportError(
                "httpx is required for GenericAdapter. "
                "Install it with: pip install httpx"
            )

        headers = {
            "Content-Type": "application/json",
            **self._extra_headers,
        }
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"

        body: dict[str, Any] = {
            "model": self._model,
            "messages": messages,
        }

        if tools:
            body["tools"] = self.format_tools(tools)

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self._base_url}/chat/completions",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
            data = response.json()

        # Parse response
        result: dict[str, Any] = {
            "content": "",
            "tool_calls": [],
            "raw_response": data,
        }

        choice = data.get("choices", [{}])[0]
        message = choice.get("message", {})

        result["content"] = message.get("content", "") or ""

        for tc in message.get("tool_calls", []):
            func = tc.get("function", {})
            arguments = func.get("arguments", "{}")
            if isinstance(arguments, str):
                try:
                    arguments = json.loads(arguments)
                except json.JSONDecodeError:
                    arguments = {}

            result["tool_calls"].append({
                "id": tc.get("id", ""),
                "name": func.get("name", ""),
                "arguments": arguments,
            })

        return result

    def format_tools(
        self,
        tools: list[NormalizedTool],
    ) -> list[dict[str, Any]]:
        """Convert tools to OpenAI-compatible function calling format."""
        return ToolFormatter.to_openai_compatible(tools)
