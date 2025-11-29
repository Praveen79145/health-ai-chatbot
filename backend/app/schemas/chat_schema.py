from pydantic import BaseModel

class ChatRequest(BaseModel):
    message: str
    language: str | None = "en"

class ChatResponse(BaseModel):
    reply: str
    is_emergency: bool = False
