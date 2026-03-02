from __future__ import annotations

from typing import Literal, TypedDict


class ChatMessage(TypedDict):
    role: Literal["user", "assistant"]
    content: str


class KnowledgeBaseItem(TypedDict):
    id: str
    topic_keywords: list[str]
    content_generic: str


class PersonaProfile(TypedDict):
    """Dynamic persona description predicted by the LLM."""

    name: str
    description: str
    tone_guidelines: list[str]
