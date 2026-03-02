from __future__ import annotations

from typing import Iterable

from .persona import Persona
from .types import ChatMessage, KnowledgeBaseItem


def should_escalate(message: str, persona: str) -> bool:
    text = message.lower()
    if any(kw in text for kw in ["escalate", "supervisor", "human agent", "manager", "complaint"]):
        return True
    if persona == Persona.FRUSTRATED_USER.value and any(kw in text for kw in ["cancel", "refund", "legal"]):
        return True
    return False


def build_handoff_context(
    persona: str,
    kb_snippet: KnowledgeBaseItem | None,
    conversation: Iterable[ChatMessage],
    escalation_id: str,
) -> str:
    messages = list(conversation)

    lines: list[str] = []
    lines.append(f"Escalation ID: {escalation_id}")
    lines.append(f"Detected persona: {persona}")
    if kb_snippet is not None:
        lines.append(f"KB article used: {kb_snippet['id']}")
    else:
        lines.append("KB article used: none matched")

    first_user = next((m["content"] for m in messages if m["role"] == "user"), "")
    last_user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")

    if first_user:
        lines.append(f"Issue summary (from first user message): {first_user}")

    lines.append(f"Latest user message: {last_user}")

    # Full conversation transcript in chronological order.
    if messages:
        lines.append("")
        lines.append("Conversation transcript (oldest first):")
        for idx, msg in enumerate(messages, start=1):
            speaker = "User" if msg["role"] == "user" else "Bot"
            lines.append(f"  {idx}. {speaker}: {msg['content']}")

    return "\n".join(lines)
