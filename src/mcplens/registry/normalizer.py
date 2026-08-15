"""
mcplens.registry.normalizer
~~~~~~~~~~~~~~~~~~~~~~~~~~

Auto-infers structured metadata (domain, resource, operation, intents,
entities) from a tool's name and description when not explicitly provided.
"""

from __future__ import annotations

import re

from mcplens.registry.models import ToolMetadata


# Maps common verb prefixes in tool names to operation types
_OPERATION_PREFIXES: dict[str, str] = {
    "get": "read",
    "list": "read",
    "fetch": "read",
    "show": "read",
    "describe": "read",
    "search": "read",
    "find": "read",
    "count": "read",
    "create": "write",
    "add": "write",
    "make": "write",
    "new": "write",
    "insert": "write",
    "put": "write",
    "update": "update",
    "modify": "update",
    "edit": "update",
    "patch": "update",
    "set": "update",
    "delete": "delete",
    "remove": "delete",
    "destroy": "delete",
    "drop": "delete",
    "purge": "delete",
    "restart": "admin",
    "start": "admin",
    "stop": "admin",
    "scale": "admin",
    "deploy": "admin",
    "rollback": "admin",
}

# Maps common verb prefixes to intents
_INTENT_PREFIXES: dict[str, list[str]] = {
    "get": ["list", "find"],
    "list": ["list"],
    "fetch": ["list", "find"],
    "show": ["list"],
    "search": ["find", "search"],
    "find": ["find", "search"],
    "count": ["count"],
    "describe": ["describe"],
    "create": ["create"],
    "add": ["create", "add"],
    "make": ["create"],
    "update": ["update", "modify"],
    "modify": ["update", "modify"],
    "edit": ["update", "modify"],
    "delete": ["delete", "remove"],
    "remove": ["delete", "remove"],
    "restart": ["restart"],
    "start": ["start"],
    "stop": ["stop"],
    "deploy": ["deploy"],
    "scale": ["scale"],
}


class MetadataNormalizer:
    """Infers missing metadata fields from tool name and description.

    When tools are discovered from MCP servers, they often only have
    a name and description. The normalizer extracts structured metadata
    by parsing the tool name's prefix/suffix patterns and scanning
    the description for known entity keywords.

    Example::

        normalizer = MetadataNormalizer()
        tool = ToolMetadata(
            name="get_group_jobs",
            description="Returns jobs associated with a group",
        )
        enriched = normalizer.normalize(tool)
        # enriched.operation == "read"
        # enriched.entities == ["group", "job"]
        # enriched.resource == "job"
    """

    def normalize(self, tool: ToolMetadata) -> ToolMetadata:
        """Fill in missing metadata by analyzing the tool name and description.

        Does NOT overwrite fields that are already set.
        Returns a new ToolMetadata with inferred fields.
        """
        data = tool.model_dump()

        name_parts = self._split_name(tool.name)

        # Infer operation — scan parts for a recognized verb prefix
        verb_index = -1
        if not tool.operation and name_parts:
            for i, part in enumerate(name_parts):
                if part.lower() in _OPERATION_PREFIXES:
                    data["operation"] = _OPERATION_PREFIXES[part.lower()]
                    verb_index = i
                    break

        # Infer intents
        if not tool.intents and name_parts:
            for part in name_parts:
                if part.lower() in _INTENT_PREFIXES:
                    data["intents"] = _INTENT_PREFIXES[part.lower()]
                    break

        # Infer entities from name parts (skip the verb prefix)
        if not tool.entities and len(name_parts) > 1:
            entities = []
            for part in name_parts[1:]:
                singular = self._singularize(part.lower())
                if singular and singular not in entities:
                    entities.append(singular)
            data["entities"] = entities

        # Infer resource (last entity in the name)
        if not tool.resource and data.get("entities"):
            data["resource"] = data["entities"][-1]

        # Infer domain from server name or first entity
        if not tool.domain:
            if tool.server:
                # e.g. "kafka-mcp" -> "kafka"
                data["domain"] = tool.server.replace("-mcp", "").replace("_mcp", "")
            elif data.get("entities"):
                data["domain"] = data["entities"][0]

        return ToolMetadata(**data)

    @staticmethod
    def _split_name(name: str) -> list[str]:
        """Split a tool name into component words.

        Handles both snake_case and camelCase.
        """
        # First handle snake_case
        parts = name.split("_")
        # Then handle camelCase within each part
        result = []
        for part in parts:
            sub_parts = re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?=[A-Z]|$)", part)
            if sub_parts:
                result.extend(sub_parts)
            elif part:
                result.append(part)
        return result

    @staticmethod
    def _singularize(word: str) -> str:
        """Very basic singularization for common English plurals."""
        if word.endswith("ies"):
            return word[:-3] + "y"
        if word.endswith("ses") or word.endswith("xes") or word.endswith("zes"):
            return word[:-2]
        if word.endswith("s") and not word.endswith("ss"):
            return word[:-1]
        return word
