from fastapi import APIRouter
from fastapi.responses import StreamingResponse
import httpx
from app.core.config import settings

router = APIRouter()

async def stream_llm_response(message: str):
    async with httpx.AsyncClient(timeout=60.0) as client:
        async with client.stream(
            "POST",
            f"{settings.NLP_ENGINE_URL}/stream",
            json={"message": message},
        ) as response:
            async for chunk in response.aiter_text():
                yield f"data: {chunk}\n\n"  # SSE format

@router.post("/stream")
async def chat_stream(req: dict):
    return StreamingResponse(stream_llm_response(req["message"]),
                             media_type="text/event-stream")
