from core.observability import build_trace_metadata, build_trace_tags


def test_build_trace_tags_includes_operation():
    """Validates that LangSmith tags include the app namespace and operation name."""
    tags = build_trace_tags("chat")

    assert tags == ["agrigpt", "fastapi", "langgraph", "chat", "api"]


def test_build_trace_metadata_masks_phone_number():
    """Validates that trace metadata keeps useful request context without logging the full phone number."""
    metadata = build_trace_metadata(
        chat_id="chat-9",
        phone_number="919876543210",
        message="hello",
        endpoint="/agrigpt/chat",
    )

    assert metadata["chat_id"] == "chat-9"
    assert metadata["endpoint"] == "/agrigpt/chat"
    assert metadata["message_length"] == 5
    assert metadata["phone_tail"] == "3210"
