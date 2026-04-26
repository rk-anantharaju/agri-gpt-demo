from services.response_service import clean_response_text, extract_sources_from_tool_results


def test_clean_response_text_removes_markdown_and_source_footer():
    """Validates that markdown formatting and trailing Sources text are stripped from responses."""
    raw = """# Crop Advice

**Use** `mulch` for *moisture*.

Sources: Knowledge Base
"""

    cleaned = clean_response_text(raw)

    assert cleaned == "Crop Advice\n\nUse mulch for moisture."


def test_extract_sources_from_tool_results_supports_lists_and_dicts():
    """Validates that source extraction works for both list-style and dict-style tool outputs."""
    tool_results = [
        {
            "tool": "vignan_docs",
            "full_result": [
                {"source": "doc-a.pdf"},
                {"metadata": {"filename": "doc-b.pdf"}},
            ],
        },
        {
            "tool": "kb_lookup",
            "full_result": {
                "sources": [{"filename": "doc-c.pdf"}],
                "results": [{"source": "doc-d.pdf"}],
            },
        },
    ]

    sources = extract_sources_from_tool_results(tool_results)

    assert sources == ["doc-a.pdf", "doc-b.pdf", "doc-c.pdf", "doc-d.pdf"]

