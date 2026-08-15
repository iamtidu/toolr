"""
mcplens.analyzer.intents
~~~~~~~~~~~~~~~~~~~~~~

Rule-based intent classification from user queries.
"""

from __future__ import annotations

import re


# Maps canonical intent names to trigger phrases
ACTION_SYNONYMS: dict[str, list[str]] = {
    "count": [
        "how many", "count", "number of", "total", "amount of",
        "how much", "quantity",
    ],
    "list": [
        "show", "list", "get", "fetch", "display", "view",
        "return", "retrieve", "what are", "give me",
    ],
    "find": [
        "find", "search", "look for", "locate", "where is",
        "which", "identify",
    ],
    "describe": [
        "describe", "detail", "info", "information about",
        "tell me about", "explain", "what is",
    ],
    "create": [
        "create", "add", "make", "new", "insert", "register",
        "set up", "setup", "build",
    ],
    "update": [
        "update", "modify", "change", "edit", "alter",
        "patch", "set", "configure",
    ],
    "delete": [
        "delete", "remove", "destroy", "drop", "purge",
        "clean", "clear", "erase",
    ],
    "restart": [
        "restart", "reboot", "reset", "reload",
    ],
    "start": [
        "start", "launch", "begin", "enable", "activate",
        "turn on",
    ],
    "stop": [
        "stop", "halt", "disable", "deactivate", "turn off",
        "kill", "terminate", "shutdown", "shut down",
    ],
    "deploy": [
        "deploy", "release", "publish", "push",
    ],
    "scale": [
        "scale", "resize", "expand", "shrink",
    ],
    "monitor": [
        "monitor", "watch", "observe", "track", "check",
        "status", "health", "log", "logs",
    ],
    "diagnose": [
        "debug", "diagnose", "troubleshoot", "investigate",
        "why is", "why are", "what happened", "root cause",
        "failing", "failed", "error", "broken",
    ],
}

# Maps intents to operation types
INTENT_TO_OPERATION: dict[str, str] = {
    "count": "read",
    "list": "read",
    "find": "read",
    "describe": "read",
    "monitor": "read",
    "diagnose": "read",
    "create": "write",
    "update": "update",
    "delete": "delete",
    "restart": "admin",
    "start": "admin",
    "stop": "admin",
    "deploy": "admin",
    "scale": "admin",
}


class IntentClassifier:
    """Rule-based intent classifier using synonym dictionaries.

    Detects user intent (count, list, find, create, delete, etc.)
    by matching trigger phrases in the query text. No LLM call required.

    The classifier checks phrases in order of specificity (longer
    phrases first) to avoid partial matches.

    Example::

        classifier = IntentClassifier()
        intents = classifier.classify("How many jobs are in groups?")
        # intents == ["count"]
    """

    def __init__(
        self,
        custom_synonyms: dict[str, list[str]] | None = None,
    ) -> None:
        self._synonyms = dict(ACTION_SYNONYMS)
        if custom_synonyms:
            for intent, phrases in custom_synonyms.items():
                existing = self._synonyms.get(intent, [])
                self._synonyms[intent] = existing + phrases

        # Pre-sort phrases by length (longest first) for greedy matching
        self._sorted_entries: list[tuple[str, str]] = []
        for intent, phrases in self._synonyms.items():
            for phrase in phrases:
                self._sorted_entries.append((phrase.lower(), intent))
        self._sorted_entries.sort(key=lambda x: len(x[0]), reverse=True)

    def classify(self, query: str) -> list[str]:
        """Extract intents from a query string.

        Returns a list of detected intent names (may be empty).
        """
        query_lower = query.lower().strip()
        detected: list[str] = []

        for phrase, intent in self._sorted_entries:
            if phrase in query_lower and intent not in detected:
                detected.append(intent)

        return detected

    def get_operation(self, intents: list[str]) -> str:
        """Infer the primary operation type from detected intents.

        Returns the operation of the first matching intent,
        or empty string if no match.
        """
        for intent in intents:
            if intent in INTENT_TO_OPERATION:
                return INTENT_TO_OPERATION[intent]
        return ""

    def get_operations(self, intents: list[str]) -> list[str]:
        """Infer all operation types from detected intents.

        Returns deduplicated list of operation types (e.g. ['read', 'delete']).
        """
        ops: list[str] = []
        for intent in intents:
            if intent in INTENT_TO_OPERATION:
                op = INTENT_TO_OPERATION[intent]
                if op not in ops:
                    ops.append(op)
        return ops
