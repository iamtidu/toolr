"""
mcplens.registry.models
~~~~~~~~~~~~~~~~~~~~~

Pydantic models for tool metadata, normalized tool format,
and searchable document generation.
"""

from __future__ import annotations

import json
from typing import Any

from pydantic import BaseModel, Field


class ToolMetadata(BaseModel):
    """Complete metadata for a registered tool.

    Every tool in ToolR carries structured metadata used for
    filtering, ranking, and graph-based retrieval — not just
    a name and description.
    """

    name: str = Field(..., description="Unique tool name (e.g. 'get_group_jobs')")
    server: str = Field(default="", description="MCP server this tool belongs to")
    description: str = Field(default="", description="Human-readable description")
    input_schema: dict[str, Any] = Field(
        default_factory=dict,
        description="JSON Schema for tool input parameters",
    )
    domain: str = Field(default="", description="Domain area (e.g. 'jobs', 'kafka')")
    resource: str = Field(default="", description="Primary resource (e.g. 'job', 'topic')")
    operation: str = Field(
        default="",
        description="Operation type: read, write, delete, update, admin",
    )
    intents: list[str] = Field(
        default_factory=list,
        description="Supported intents (e.g. ['list', 'count', 'find'])",
    )
    entities: list[str] = Field(
        default_factory=list,
        description="Related entities (e.g. ['job', 'group'])",
    )
    relationships: list[str] = Field(
        default_factory=list,
        description="Entity relationships (e.g. ['job_belongs_to_group'])",
    )
    dependencies: list[str] = Field(
        default_factory=list,
        description="Tool names this tool depends on",
    )
    risk: str = Field(default="low", description="Risk level: low, medium, high")
    permissions: list[str] = Field(
        default_factory=list,
        description="Required permissions (e.g. ['device.delete'])",
    )

    def to_searchable_document(self) -> str:
        """Generate an enriched text document for embedding.

        This creates a structured representation combining all metadata
        fields, which produces much better embeddings than using only
        the tool name or description.
        """
        parts = [f"Tool: {self.name}"]

        if self.domain:
            parts.append(f"Domain: {self.domain}")
        if self.resource:
            parts.append(f"Resource: {self.resource}")
        if self.operation:
            parts.append(f"Operation: {self.operation}")
        if self.description:
            parts.append(f"Description: {self.description}")
        if self.intents:
            parts.append(f"Intent: {' '.join(self.intents)}")
        if self.entities:
            parts.append(f"Entities: {' '.join(self.entities)}")
        if self.relationships:
            parts.append(f"Relationships: {' '.join(self.relationships)}")

        return "\n".join(parts)

    def estimate_tokens(self) -> int:
        """Estimate the token count of this tool's schema when sent to an LLM.

        Uses a rough heuristic of ~4 characters per token.
        """
        schema_text = json.dumps({
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema,
        })
        return len(schema_text) // 4


class NormalizedTool(BaseModel):
    """Provider-agnostic tool representation for LLM consumption.

    This is the format ToolR uses internally before converting
    to provider-specific formats (Gemini, Anthropic, etc.).
    """

    name: str
    description: str
    input_schema: dict[str, Any] = Field(default_factory=dict)
    server: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def from_tool_metadata(cls, tool: ToolMetadata) -> NormalizedTool:
        """Convert a ToolMetadata into a NormalizedTool for LLM output."""
        return cls(
            name=tool.name,
            description=tool.description,
            input_schema=tool.input_schema,
            server=tool.server,
            metadata={
                "domain": tool.domain,
                "resource": tool.resource,
                "operation": tool.operation,
                "risk": tool.risk,
            },
        )


class ScoredTool(BaseModel):
    """A tool with retrieval scores attached.

    Used internally during the retrieval pipeline to track
    how each tool scored on various signals.
    """

    tool: ToolMetadata
    score: float = 0.0
    semantic_score: float = 0.0
    keyword_score: float = 0.0
    entity_score: float = 0.0
    relationship_score: float = 0.0
    operation_score: float = 0.0
    intent_score: float = 0.0
