from typing import Annotated, Any, Dict, List, TypedDict

from langgraph.graph.message import add_messages

global_tool_results: List[Dict[str, Any]] = []
in_memory_history: Dict[str, list] = {}


class State(TypedDict):
    messages: Annotated[list, add_messages]

