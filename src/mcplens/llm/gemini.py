"""
mcplens.llm.gemini
~~~~~~~~~~~~~~~~

Google Gemini LLM adapter.
Install with: ``pip install toolr[gemini]``
"""

from __future__ import annotations

import logging
from typing import Any, Optional

from mcplens.llm.base import LLMProvider, ToolFormatter
from mcplens.registry.models import NormalizedTool

logger = logging.getLogger(__name__)


class GeminiAdapter(LLMProvider):
    """LLM adapter for Google Gemini.

    Wraps the ``google-generativeai`` SDK to provide tool-augmented
    generation with ToolR's NormalizedTool format.

    Args:
        api_key: Gemini API key. If None, uses GOOGLE_API_KEY env var.
        model: Gemini model name. Default: ``gemini-2.0-flash``.

    Example::

        adapter = GeminiAdapter(api_key="your-key")
        tools = [NormalizedTool(name="get_pods", description="...")]
        response = await adapter.generate(
            messages=[{"role": "user", "content": "Show my pods"}],
            tools=tools,
        )
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gemini-2.0-flash",
    ) -> None:
        try:
            import google.generativeai as genai
        except ImportError:
            raise ImportError(
                "google-generativeai is required for GeminiAdapter. "
                "Install it with: pip install toolr[gemini]"
            )

        if api_key:
            genai.configure(api_key=api_key)

        self._genai = genai
        self._model_name = model

    async def generate(
        self,
        messages: list[dict[str, Any]],
        tools: list[NormalizedTool] | None = None,
    ) -> dict[str, Any]:
        """Generate a response using Gemini.

        Args:
            messages: Conversation messages (role + content dicts).
            tools: Optional tools available for function calling.

        Returns:
            Dict with 'content', 'tool_calls', and 'raw_response'.
        """
        # Configure model with tools
        model_kwargs: dict[str, Any] = {}
        if tools:
            model_kwargs["tools"] = self.format_tools(tools)

        model = self._genai.GenerativeModel(
            model_name=self._model_name,
            **model_kwargs,
        )

        # Convert messages to Gemini format
        gemini_messages = self._convert_messages(messages)

        # Generate
        chat = model.start_chat(history=gemini_messages[:-1])
        response = chat.send_message(gemini_messages[-1]["parts"])

        # Parse response
        result: dict[str, Any] = {
            "content": "",
            "tool_calls": [],
            "raw_response": response,
        }

        for part in response.parts:
            if hasattr(part, "text") and part.text:
                result["content"] += part.text
            elif hasattr(part, "function_call"):
                fc = part.function_call
                result["tool_calls"].append({
                    "name": fc.name,
                    "arguments": dict(fc.args) if fc.args else {},
                })

        return result

    def format_tools(
        self,
        tools: list[NormalizedTool],
    ) -> list[dict[str, Any]]:
        """Convert tools to Gemini function calling format."""
        return ToolFormatter.to_gemini(tools)

    @staticmethod
    def _convert_messages(
        messages: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Convert standard messages to Gemini Content format."""
        gemini_messages = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            # Map standard roles to Gemini roles
            gemini_role = "user" if role in ("user", "system") else "model"

            gemini_messages.append({
                "role": gemini_role,
                "parts": [content],
            })

        return gemini_messages
