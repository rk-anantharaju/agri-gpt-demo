import os

from dotenv import load_dotenv

load_dotenv()

langsmith_api_key = os.getenv("LANGSMITH_API_KEY")
if langsmith_api_key:
    os.environ.setdefault("LANGSMITH_TRACING", "true")
    os.environ.setdefault("LANGCHAIN_TRACING_V2", "true")
    os.environ.setdefault("LANGCHAIN_ENDPOINT", "https://api.smith.langchain.com")
    os.environ.setdefault("LANGCHAIN_API_KEY", langsmith_api_key)
    os.environ.setdefault("LANGSMITH_PROJECT", "agrigpt-backend-agent")

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
MCP_TIMEOUT = float(os.getenv("MCP_TIMEOUT", "30"))
MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DB = os.getenv("MONGODB_DB", "agrigpt")
MONGODB_COLLECTION = os.getenv("MONGODB_COLLECTION", "chats")
MAX_MESSAGES = 20
LANGSMITH_PROJECT = os.getenv("LANGSMITH_PROJECT", "agrigpt-backend-agent")
LANGSMITH_TRACING_ENABLED = os.getenv("LANGSMITH_TRACING", "").lower() == "true"
