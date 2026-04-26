from services.history_service import load_history, save_history


def test_save_and_load_history_round_trips_messages():
    """Validates that the in-memory history layer stores and retrieves chat messages by chat id."""
    chat_id = "chat-history-1"
    messages = [{"role": "user", "content": "hello"}]

    save_history(chat_id, messages, phone_number="9999999999")

    assert load_history(chat_id) == messages

