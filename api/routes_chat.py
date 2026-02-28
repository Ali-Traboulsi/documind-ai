from fastapi import APIRouter, HTTPException
from services.agent_service import run_chat_query
from models.chat_models import ChatRequest, ChatResponse

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        # run_chat_query returns {"response": str, "citations": list}
        result = await run_chat_query(request.message, custom_session_id=request.session_id)
        return result
    except Exception as e:
        print(f"Chat Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))