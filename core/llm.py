from __future__ import annotations

from typing import Iterable, Optional

import json

from groq import Groq

from config import get_settings
from .persona import Persona
from .types import ChatMessage, KnowledgeBaseItem, PersonaProfile


def get_groq_client() -> Groq | None:
    settings = get_settings()
    if not settings.groq_api_key:
        return None
    return Groq(api_key=settings.groq_api_key)


def _build_system_prompt(
    persona: Optional[str],
    kb_snippet: KnowledgeBaseItem | None,
    persona_profile: PersonaProfile | None,
) -> str:
    base = "You are a customer support agent. Answer clearly and concisely."

    tone_parts: list[str] = []

    if persona_profile is not None:
        tone_parts.append(
            "Adapt your style to this persona: "
            f"{persona_profile.get('name', '')}. "
            f"Description: {persona_profile.get('description', '')}."
        )
        guidelines = persona_profile.get("tone_guidelines") or []
        if guidelines:
            joined = "; ".join(guidelines)
            tone_parts.append(f"Tone guidelines: {joined}.")
    elif persona is not None:
        if persona == Persona.TECHNICAL_EXPERT.value:
            tone_parts.append(
                "Use precise, technical language and assume the user understands engineering "
                "concepts. Avoid over-explaining basics."
            )
        elif persona == Persona.FRUSTRATED_USER.value:
            tone_parts.append(
                "Be empathetic, acknowledge the frustration, and provide step-by-step guidance "
                "in simple language."
            )
        else:
            tone_parts.append(
                "Focus on business impact, risks, and high-level outcomes. Keep explanations "
                "brief and avoid low-level technical detail."
            )

    if kb_snippet is not None:
        kb_text = kb_snippet.get("content_generic", "")
        kb_part = f"Relevant knowledge base article: {kb_text}"
    else:
        kb_part = (
            "If the knowledge base does not clearly answer, respond based on your general "
            "understanding but say that you will confirm with documentation if needed."
        )

    tone_block = " ".join(tone_parts) if tone_parts else ""
    return f"{base} {tone_block} {kb_part}".strip()


def detect_persona_profile(
    client: Groq | None,
    conversation: Iterable[ChatMessage],
) -> PersonaProfile | None:
    """Use the LLM to infer a dynamic persona profile from recent messages.

    Returns None if no client is available or parsing fails.
    """

    if client is None:
        return None

    settings = get_settings()

    recent = list(conversation)[-8:]
    convo_text_lines: list[str] = []
    for msg in recent:
        speaker = "User" if msg["role"] == "user" else "Agent"
        convo_text_lines.append(f"{speaker}: {msg['content']}")
    convo_text = "\n".join(convo_text_lines)

    system_prompt = (
        "You are an expert customer persona classifier. "
        "Given a short conversation between a user and an agent, "
        "infer a concise persona description for the USER. "
        "Respond with a single JSON object with keys: "
        "name (short label), description (1-2 sentences), tone_guidelines (array of short bullet strings). "
        "Do not include any text before or after the JSON. "
        "Do not invent escalation IDs or case numbers in the persona description."
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": (
                "Here is the recent conversation. Infer the user's persona.\n\n" f"{convo_text}"
            ),
        },
    ]

    completion = client.chat.completions.create(
        model=settings.groq_model,
        messages=messages,
        temperature=0.1,
        max_tokens=256,
    )

    raw = completion.choices[0].message.content.strip()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None

    name = str(data.get("name", ""))
    description = str(data.get("description", ""))
    tone_guidelines_raw = data.get("tone_guidelines") or []
    tone_guidelines = [str(x) for x in tone_guidelines_raw if str(x).strip()]

    if not name and not description and not tone_guidelines:
        return None

    return PersonaProfile(
        name=name or "general customer",
        description=description or "A customer seeking assistance.",
        tone_guidelines=tone_guidelines or ["Be clear, polite, and helpful"],
    )


def generate_response(
    client: Groq | None,
    persona: Optional[str],
    kb_snippet: KnowledgeBaseItem | None,
    conversation: Iterable[ChatMessage],
    persona_profile: PersonaProfile | None = None,
) -> str:
    system_prompt = _build_system_prompt(persona, kb_snippet, persona_profile)

    messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
    for msg in list(conversation)[-10:]:
        messages.append({"role": msg["role"], "content": msg["content"]})

    if client is None:
        last_user = ""
        for msg in reversed(messages):
            if msg["role"] == "user":
                last_user = msg["content"]
                break

        if persona_profile is not None:
            persona_label = persona_profile.get("name", "customer")
        elif persona is not None:
            persona_label = persona.replace("_", " ")
        else:
            persona_label = "customer"
        kb_text = kb_snippet["content_generic"] if kb_snippet else ""
        return (
            f"Persona detected: {persona_label}. "
            f"Here is how I would help based on the knowledge base: {kb_text} "
            f"For your question, here is a concise suggestion: please apply the guidance above to your specific situation."
        )

    settings = get_settings()

    completion = client.chat.completions.create(
        model=settings.groq_model,
        messages=messages,
        temperature=0.3,
        max_tokens=512,
    )

    return completion.choices[0].message.content.strip()
