from fastapi import APIRouter, HTTPException, Request

from models.chat import ChatRequest, ChatResponse
from services.chat_service import process_chat_request

router = APIRouter(prefix="/agrigpt")


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, http_request: Request):
    """
    Chat endpoint with tool-first then Gemini fallback strategy.
    """
    try:
        app_agent = http_request.app.state.app_agent
        return process_chat_request(request, app_agent)
    except Exception as exc:
        import traceback

        traceback.print_exc()
        print("[/agrigpt/chat] ========== REQUEST FAILED ==========\n")
        raise HTTPException(status_code=500, detail=str(exc))
