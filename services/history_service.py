from core.state import in_memory_history


def load_history(chat_id: str) -> list:
    """Load stored messages from in-memory history."""
    return in_memory_history.get(chat_id, [])


def save_history(chat_id: str, messages: list, phone_number: str | None = None):
    """Persist updated conversation history in-memory."""
    in_memory_history[chat_id] = messages

