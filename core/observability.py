from contextlib import nullcontext
from typing import Any, Dict, List

import langsmith as ls

from core.config import LANGSMITH_PROJECT, LANGSMITH_TRACING_ENABLED


def build_trace_tags(operation: str, source: str = "api") -> List[str]:
    """Build a compact set of tags for LangSmith traces."""
    return ["agrigpt", "fastapi", "langgraph", operation, source]


def build_trace_metadata(
    *,
    chat_id: str | None,
    phone_number: str | None,
    message: str | None,
    endpoint: str,
) -> Dict[str, Any]:
    """Build trace metadata while avoiding full phone-number logging."""
    phone_tail = phone_number[-4:] if phone_number else None

    metadata: Dict[str, Any] = {
        "app": "agrigpt-backend-agent",
        "endpoint": endpoint,
        "chat_id": chat_id,
        "message_length": len(message or ""),
    }
    if phone_tail:
        metadata["phone_tail"] = phone_tail
    return metadata


def langsmith_request_trace(
    *,
    enabled: bool | None = None,
    operation: str,
    chat_id: str | None,
    phone_number: str | None,
    message: str | None,
    endpoint: str,
):
    """Create a LangSmith tracing context for a request when tracing is enabled."""
    tracing_enabled = LANGSMITH_TRACING_ENABLED if enabled is None else enabled
    if not tracing_enabled:
        return nullcontext()

    return ls.tracing_context(
        enabled=True,
        project_name=LANGSMITH_PROJECT,
        tags=build_trace_tags(operation),
        metadata=build_trace_metadata(
            chat_id=chat_id,
            phone_number=phone_number,
            message=message,
            endpoint=endpoint,
        ),
    )
