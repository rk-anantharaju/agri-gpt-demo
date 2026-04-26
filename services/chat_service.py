from langchain_core.messages import HumanMessage, SystemMessage

from core.state import global_tool_results
from core.observability import langsmith_request_trace
from models.chat import ChatRequest, ChatResponse
from services.agent_service import get_gemini_fallback
from services.history_service import load_history, save_history
from services.response_service import (
    clean_response_text,
    extract_final_answer,
    extract_sources_from_tool_results,
    has_meaningful_tool_results,
)


def process_chat_request(request: ChatRequest, app_agent) -> ChatResponse:
    print("\n[/agrigpt/chat] ========== START REQUEST ==========")
    print(f"[/agrigpt/chat] chatId={request.chatId} | phone={request.phone_number}")
    print(f"[/agrigpt/chat] message={request.message[:60]}")

    with langsmith_request_trace(
        operation="chat",
        chat_id=request.chatId,
        phone_number=request.phone_number,
        message=request.message,
        endpoint="/agrigpt/chat",
    ):
        global_tool_results.clear()

        history = load_history(request.chatId)
        print(f"[/agrigpt/chat] Loaded {len(history)} messages from history.")

        system_prompt = SystemMessage(
            content=(
                "You are AgriGPT, a simple agricultural assistant.\n\n"
                "YOUR MISSION: Provide accurate, helpful answers using your tools.\n\n"
                "TOOL USAGE:\n"
                "1. Use 'simulate_pests' for any questions about pests, diseases, or crop health.\n"
                "2. Use 'government_schemes' for questions about subsidies or agricultural programs.\n\n"
                "RESPONSE FORMATTING:\n"
                "- Write in PLAIN TEXT only - NO markdown\n"
                "- Be concise and helpful"
            )
        )

        history = [msg for msg in history if not isinstance(msg, SystemMessage)]
        history = [system_prompt] + history
        history.append(HumanMessage(content=request.message))

        print("\n[STEP 1] Invoking agent...")
        result = app_agent.invoke({"messages": history})
        print(f"[STEP 1] Agent returned {len(result['messages'])} messages")

        final_answer = extract_final_answer(result)
        save_history(request.chatId, result["messages"], phone_number=request.phone_number)

        print("\n[STEP 2] Checking tool results...")
        sources = []
        has_meaningful = has_meaningful_tool_results(global_tool_results)
        print(f"[STEP 2] Has meaningful results: {has_meaningful}")

        print("\n[STEP 3] Source strategy...")
        if has_meaningful:
            print("[STEP 3] Tools found results - extracting sources")
            sources = extract_sources_from_tool_results(global_tool_results)
            if not sources:
                sources = ["Knowledge Base"]
        else:
            print("[STEP 3] Tools found no results - using Gemini fallback")
            gemini_answer, gemini_status = get_gemini_fallback(request.message)

            if gemini_status == "success":
                final_answer = (
                    "I couldn't find specific information in the knowledge base. Based on general agricultural knowledge:\n\n"
                    f"{gemini_answer}"
                )
                sources = ["Gemini API"]
            else:
                final_answer = f"I couldn't retrieve information: {gemini_answer}"
                sources = ["Error - Unable to retrieve"]

        cleaned_response = clean_response_text(final_answer)

        print(f"[STEP 4] FINAL SOURCES: {sources}")
        print("[/agrigpt/chat] ========== END REQUEST ==========\n")

        return ChatResponse(
            chatId=request.chatId,
            phone_number=request.phone_number,
            response=cleaned_response,
            sources=sources,
        )
