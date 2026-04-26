import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph

from core.config import GOOGLE_API_KEY
from core.state import State, global_tool_results
from tools.agri_tools import AGRI_TOOLS


def build_agent():
    all_tools = AGRI_TOOLS

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0,
        google_api_key=GOOGLE_API_KEY,
    )
    llm_with_tools = llm.bind_tools(all_tools, tool_choice="auto")

    def agent_node(state: State):
        return {"messages": [llm_with_tools.invoke(state["messages"])]}

    def should_continue(state: State):
        last = state["messages"][-1]
        return "tools" if (hasattr(last, "tool_calls") and last.tool_calls) else END

    def tool_execution_node(state: State):
        messages = state["messages"]
        last_message = messages[-1]

        if not hasattr(last_message, "tool_calls") or not last_message.tool_calls:
            return {"messages": []}

        tool_results_messages = []

        for tool_call in last_message.tool_calls:
            tool_name = tool_call["name"]
            tool_input = tool_call.get("args", {})
            tool_id = tool_call.get("id", "")

            try:
                tool_to_run = None
                for tool in all_tools:
                    if tool.name == tool_name:
                        tool_to_run = tool
                        break

                if tool_to_run:
                    result = tool_to_run.invoke(tool_input)

                    print(f"[tool_execution] {tool_name} returned result")
                    print(f"[tool_execution] Result type: {type(result)}")

                    if isinstance(result, list) and len(result) > 0:
                        first_item = result[0]
                        print(
                            f"[tool_execution] Result is list, first item keys: {first_item.keys() if isinstance(first_item, dict) else 'N/A'}"
                        )
                        print(f"[tool_execution] First item sample: {str(first_item)[:200]}")
                    elif isinstance(result, dict):
                        print(f"[tool_execution] Result is dict, keys: {result.keys()}")

                    tool_result_item = {
                        "tool": tool_name,
                        "result": result,
                        "full_result": result,
                    }
                    global_tool_results.append(tool_result_item)
                    print(f"[tool_execution] Stored raw result for {tool_name}")

                    result_str = json.dumps(result) if isinstance(result, dict) else str(result)
                    tool_message = ToolMessage(
                        content=result_str,
                        tool_call_id=tool_id,
                        name=tool_name,
                    )
                    tool_results_messages.append(tool_message)

            except Exception as e:
                print(f"[tool_execution] Error executing {tool_name}: {e}")
                import traceback

                traceback.print_exc()

                error_result = {"status": "error", "message": str(e), "sources": []}
                global_tool_results.append(
                    {
                        "tool": tool_name,
                        "result": error_result,
                        "full_result": error_result,
                    }
                )

                tool_message = ToolMessage(
                    content=str(error_result),
                    tool_call_id=tool_id,
                    name=tool_name,
                )
                tool_results_messages.append(tool_message)

        return {"messages": tool_results_messages}

    workflow = StateGraph(State)
    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", tool_execution_node)
    workflow.add_edge(START, "agent")
    workflow.add_conditional_edges("agent", should_continue)
    workflow.add_edge("tools", "agent")
    return workflow.compile()


def get_gemini_fallback(query: str) -> tuple[str, str]:
    """Call Gemini API directly when tools don't find answers."""
    print(f"[gemini_fallback] Calling Gemini for query: {query[:60]}")
    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0.7,
            google_api_key=GOOGLE_API_KEY,
        )

        response = llm.invoke(
            [
                SystemMessage(
                    content=(
                        "You are an expert agricultural assistant. Provide clear, detailed answers about agriculture, crops, pests, and farming practices."
                    )
                ),
                HumanMessage(content=query),
            ]
        )

        answer = response.content if hasattr(response, "content") else str(response)
        print(f"[gemini_fallback] Got answer from Gemini ({len(answer)} chars)")
        return answer, "success"

    except Exception as e:
        print(f"[gemini_fallback] Error calling Gemini: {e}")
        return f"Unable to generate answer: {str(e)}", "error"

