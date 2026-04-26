from typing import List

from pydantic import BaseModel


class ChatRequest(BaseModel):
    chatId: str
    phone_number: str
    message: str


class ChatResponse(BaseModel):
    chatId: str
    phone_number: str
    response: str
    sources: List[str] = []

