from __future__ import annotations

from typing import Iterable

from .types import KnowledgeBaseItem


def load_kb() -> list[KnowledgeBaseItem]:
    return [
        {
            "id": "billing_basic",
            "topic_keywords": ["billing", "invoice", "payment", "charge"],
            "content_generic": "Our billing cycle is monthly. You can download invoices from the billing section of your account.",
        },
        {
            "id": "integration_api",
            "topic_keywords": ["api", "integration", "webhook", "sdk"],
            "content_generic": "You can integrate using our REST API with OAuth 2.0. The API reference covers endpoints for authentication, data ingestion, and reporting.",
        },
        {
            "id": "performance_latency",
            "topic_keywords": ["latency", "slow", "performance", "response time"],
            "content_generic": "Performance issues can be caused by network conditions, request payload size, or concurrency limits. Monitoring dashboards help you identify bottlenecks.",
        },
    ]


def retrieve_kb_snippet(message: str, kb: Iterable[KnowledgeBaseItem]) -> KnowledgeBaseItem | None:
    text = message.lower()
    best_score = 0
    best_item: KnowledgeBaseItem | None = None

    for item in kb:
        score = 0
        for kw in item["topic_keywords"]:
            if kw in text:
                score += 1
        if score > best_score:
            best_score = score
            best_item = item

    return best_item
