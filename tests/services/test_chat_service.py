from langchain_core.messages import AIMessage

from core.state import global_tool_results
from models.chat import ChatRequest
from services.chat_service import process_chat_request


class FakeAgent:
    def __init__(self, result):
        self.result = result
        self.invocations = []

    def invoke(self, payload):
        self.invocations.append(payload)
        global_tool_results.append(
            {
                "tool": "government_schemes",
                "result": "Active Government Schemes for India: PM-KISAN",
                "full_result": "Active Government Schemes for India: PM-KISAN",
            }
        )
        return self.result


class NoToolAgent:
    def __init__(self, result):
        self.result = result
        self.invocations = []

    def invoke(self, payload):
        self.invocations.append(payload)
        return self.result


def test_process_chat_request_returns_tool_answer_and_sources():
    """Validates the happy path where tools return useful data and the response keeps tool-based sources."""
    global_tool_results.clear()
    app_agent = FakeAgent({"messages": [AIMessage(content="PM-KISAN can help farmers.")]})
    request = ChatRequest(
        chatId="chat-1",
        phone_number="9999999999",
        message="What schemes help farmers?",
    )

    response = process_chat_request(request, app_agent)

    assert response.chatId == "chat-1"
    assert response.phone_number == "9999999999"
    assert response.response == "PM-KISAN can help farmers."
    assert response.sources == ["Knowledge Base"]
    assert len(app_agent.invocations) == 1


def test_process_chat_request_uses_gemini_fallback_when_tools_return_nothing(monkeypatch):
    """Validates the fallback path when no meaningful tool results are produced."""
    global_tool_results.clear()
    app_agent = NoToolAgent({"messages": [AIMessage(content="I need to fall back.")]})

    def fake_fallback(query):
        return "General fallback answer.", "success"

    monkeypatch.setattr("services.chat_service.get_gemini_fallback", fake_fallback)
    request = ChatRequest(
        chatId="chat-2",
        phone_number="8888888888",
        message="Explain crop rotation.",
    )

    response = process_chat_request(request, app_agent)

    assert response.response.startswith(
        "I couldn't find specific information in the knowledge base. Based on general agricultural knowledge:"
    )
    assert "General fallback answer." in response.response
    assert response.sources == ["Gemini API"]
