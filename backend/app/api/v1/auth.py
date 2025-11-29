from fastapi import APIRouter
from app.schemas.chat_schema import ChatRequest, ChatResponse

router = APIRouter()

@router.post("/", response_model=ChatResponse)
async def chat_endpoint(payload: ChatRequest):
  # For now just echo. We'll wire to NLP in next step.
  return ChatResponse(
      reply=f"(Backend dummy) You said: {payload.message}",
      is_emergency=False,
  )
