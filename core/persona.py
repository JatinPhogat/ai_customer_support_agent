from __future__ import annotations

from enum import Enum


class Persona(str, Enum):
    TECHNICAL_EXPERT = "technical_expert"
    FRUSTRATED_USER = "frustrated_user"
    BUSINESS_EXECUTIVE = "business_executive"


def classify_persona(message: str) -> Persona:
    text = message.lower()

    tech_keywords = ["api", "stack trace", "exception", "latency", "throughput", "sdk", "integration"]
    business_keywords = ["roi", "kpi", "budget", "timeline", "stakeholder", "contract", "invoice"]
    frustration_markers = ["not working", "angry", "frustrated", "useless", "terrible", "complaint"]
    greetings = ["hi", "hello", "hey", "good morning", "good afternoon", "good evening"]

    if any(word in text for word in frustration_markers):
        return Persona.FRUSTRATED_USER
    if any(word in text for word in tech_keywords):
        return Persona.TECHNICAL_EXPERT
    if any(word in text for word in business_keywords):
        return Persona.BUSINESS_EXECUTIVE

    if "error" in text or "bug" in text or "debug" in text:
        return Persona.TECHNICAL_EXPERT

    # Very short, generic greetings should not look like a business or technical persona.
    if len(text.split()) <= 5 and any(greet in text for greet in greetings):
        return Persona.FRUSTRATED_USER

    # Neutral questions without strong signals default to a friendly, non-technical tone.
    return Persona.FRUSTRATED_USER
