from pydantic import BaseModel
from typing import Optional


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class Citation(BaseModel):
    index: int
    title: str
    uri: str
    snippet: str


class ChatResponse(BaseModel):
    response: str
    citations: list[Citation] = []
