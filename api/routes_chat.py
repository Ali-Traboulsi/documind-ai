from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.agent_service import run_chat_query

router = APIRouter()

# 1. Define a request model
class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None

@router.post("/chat")
async def chat(request: ChatRequest): # Change this from 'message: str' to 'request: ChatRequest'
    try:
        # Pass the message from the JSON body to the service
        answer = await run_chat_query(request.message, custom_session_id=request.session_id)
        return {"response": answer}
    except Exception as e:
        print(f"Chat Error: {e}") # Log the error to your console
        raise HTTPException(status_code=500, detail=str(e))