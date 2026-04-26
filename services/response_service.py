import json
import re
from typing import Any, Dict, List

from langchain_core.messages import AIMessage


def extract_sources_from_tool_results(tool_results: List[Dict[str, Any]]) -> List[str]:
    """
    Extract source filenames directly from RAW tool results.
    """
    sources = set()

    if not tool_results:
        print("[extract_sources] No tool results provided")
        return []

    print(f"[extract_sources] Processing {len(tool_results)} tool results")

    for tool_result in tool_results:
        if not isinstance(tool_result, dict):
            continue

        tool_name = tool_result.get("tool", "unknown")
        result_data = tool_result.get("full_result") or tool_result.get("result")

        if not result_data:
            print(f"[extract_sources] {tool_name}: No result data")
            continue

        if isinstance(result_data, list):
            if len(result_data) > 0:
                print(f"[extract_sources] {tool_name}: Got list with {len(result_data)} items")
                for item in result_data:
                    if isinstance(item, dict):
                        source = (
                            item.get("source")
                            or item.get("document")
                            or item.get("filename")
                            or item.get("pdf")
                        )
                        if source:
                            source_str = str(source).strip()
                            if source_str:
                                sources.add(source_str)
                                print(f"    -> {source_str}")
                        elif item.get("metadata"):
                            metadata = item["metadata"]
                            if isinstance(metadata, dict):
                                source = (
                                    metadata.get("source")
                                    or metadata.get("document")
                                    or metadata.get("filename")
                                )
                                if source:
                                    sources.add(str(source).strip())
                                    print(f"    -> {source}")
                if len(sources) == 0:
                    sources.add(tool_name)
                    print(f"    -> {tool_name} (no specific source found)")
            continue

        if isinstance(result_data, str):
            print(f"[extract_sources] {tool_name}: Result is string, parsing JSON...")
            try:
                result_data = json.loads(result_data)
            except Exception:
                print(f"[extract_sources] {tool_name}: Could not parse, skipping")
                continue

        if not isinstance(result_data, dict):
            continue

        print(f"[extract_sources] {tool_name}:")

        if "sources" in result_data:
            src_list = result_data["sources"]
            if isinstance(src_list, list):
                print(f"  Found 'sources' with {len(src_list)} items")
                for src in src_list:
                    if isinstance(src, dict) and "filename" in src:
                        filename = src["filename"]
                        if filename and isinstance(filename, str):
                            filename = filename.strip()
                            if filename:
                                sources.add(filename)
                                print(f"    -> {filename}")
                    elif isinstance(src, str) and src.strip():
                        sources.add(src.strip())
                        print(f"    -> {src.strip()}")

        if "results" in result_data:
            res_list = result_data["results"]
            if isinstance(res_list, list):
                print(f"  Found 'results' with {len(res_list)} items")
                for res in res_list:
                    if isinstance(res, dict) and "source" in res:
                        src = res["source"]
                        if isinstance(src, str) and src.strip():
                            sources.add(src.strip())
                            print(f"    -> {src}")

    final_sources = sorted(list(sources))
    print(f"[extract_sources] FINAL: {final_sources}")
    return final_sources


def clean_response_text(text: str) -> str:
    """Clean response text by removing markdown formatting."""
    if not text:
        return ""

    cleaned = re.sub(r"```[\s\S]*?```", "", text)
    cleaned = re.sub(r"`([^`]+)`", r"\1", cleaned)
    cleaned = re.sub(r"^#{1,6}\s+", "", cleaned)
    cleaned = re.sub(r"\*\*([^*]+)\*\*", r"\1", cleaned)
    cleaned = re.sub(r"\*([^*]+)\*", r"\1", cleaned)
    cleaned = re.sub(r"__([^_]+)__", r"\1", cleaned)
    cleaned = re.sub(r"_([^_]+)_", r"\1", cleaned)
    cleaned = cleaned.replace("\\n", "\n")

    if "Sources:" in cleaned:
        cleaned = cleaned.split("Sources:")[0]

    cleaned = cleaned.strip()
    return cleaned


def extract_final_answer(result: dict) -> str:
    """Extract final text answer from agent result."""
    for msg in reversed(result["messages"]):
        if isinstance(msg, AIMessage):
            if isinstance(msg.content, str) and msg.content.strip():
                return msg.content
            if isinstance(msg.content, list) and msg.content:
                block = msg.content[0]
                if isinstance(block, dict) and block.get("text", "").strip():
                    return block["text"]
                if str(block).strip():
                    return str(block)
    return "No response generated."


def has_meaningful_tool_results(tool_results: List[Dict[str, Any]]) -> bool:
    """Check if tool results contain meaningful information."""
    if not tool_results:
        print("[has_meaningful_tool_results] No tool results")
        return False

    for tool_result in tool_results:
        if not isinstance(tool_result, dict):
            continue

        result_data = tool_result.get("full_result") or tool_result.get("result")

        if isinstance(result_data, str):
            if len(result_data.strip()) > 10:
                print("[has_meaningful_tool_results] Found meaningful string result")
                return True
            continue

        if not isinstance(result_data, dict):
            continue

        if result_data.get("status") == "error":
            continue

        if result_data.get("sources") and isinstance(result_data["sources"], list):
            if len(result_data["sources"]) > 0:
                print("[has_meaningful_tool_results] Found sources")
                return True

        if result_data.get("information"):
            info_text = str(result_data["information"])
            if len(info_text) > 50:
                print("[has_meaningful_tool_results] Found information")
                return True

        if result_data.get("results") and isinstance(result_data["results"], list):
            if len(result_data["results"]) > 0:
                print("[has_meaningful_tool_results] Found results")
                return True

    print("[has_meaningful_tool_results] No meaningful results")
    return False

