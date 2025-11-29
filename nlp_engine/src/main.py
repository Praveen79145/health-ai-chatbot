from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional
import os

from dotenv import load_dotenv
from groq import Groq

# ---------- Load environment & init client ----------

load_dotenv()  # loads .env from nlp_engine/.env
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY is not set in environment or .env file")

client = Groq(api_key=GROQ_API_KEY)

# ---------- FastAPI app ----------

app = FastAPI(title="NLP Engine")

# ---------- Models ----------

class NLPEngineRequest(BaseModel):
    message: str
    language: Optional[str] = "en"


class NLPEngineResponse(BaseModel):
    answer: str
    is_emergency: bool = False


# ---------- Simple emergency detection ----------

EMERGENCY_KEYWORDS = [
    "chest pain",
    "difficulty breathing",
    "severe bleeding",
    "unconscious",
    "no breathing",
    "heart attack",
    "stroke",
]


def detect_emergency(text: str) -> bool:
    t = text.lower()
    return any(k in t for k in EMERGENCY_KEYWORDS)


def build_prompt(user_message: str) -> str:
    """
    Build a safe, public-health oriented prompt for the LLM.
    """
    return (
        "You are a public health information assistant. "
        "You give general information about symptoms, prevention, vaccination, "
        "risk factors, and when to seek emergency medical care. "
        "You do NOT give a diagnosis, do NOT prescribe medicines, and you always "
        "recommend consulting a doctor for final decisions.\n\n"
        f"User question: {user_message}"
    )


# ---------- Non-streaming endpoint (backend calls /chat) ----------

@app.post("/chat", response_model=NLPEngineResponse)
async def chat(req: NLPEngineRequest):
    is_emergency = detect_emergency(req.message)
    prompt = build_prompt(req.message)

    completion = client.chat.completions.create(
        model="llama3-8b-8192",
        messages=[
            {"role": "system", "content": "You are a safe medical public health assistant."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_tokens=500,
    )

    # Groq SDK: message content is here
    answer = completion.choices[0].message.content

    if is_emergency:
        answer += (
            "\n\n⚠️ This may be an emergency. Please go to the nearest hospital immediately "
            "or call your local emergency number. I am not a substitute for a doctor."
        )

    return NLPEngineResponse(answer=answer, is_emergency=is_emergency)


# ---------- Streaming endpoint (backend calls /stream) ----------

@app.post("/stream")
async def stream_answer(req: NLPEngineRequest):
    """
    Streams answer text token-by-token using Groq streaming.
    Backend wraps this as Server-Sent Events (SSE).
    """
    is_emergency = detect_emergency(req.message)
    prompt = build_prompt(req.message)

    def generate():
        completion = client.chat.completions.create(
            model="llama3-8b-8192",
            stream=True,
            messages=[
                {"role": "system", "content": "You are a safe medical public health assistant."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=500,
        )

        for chunk in completion:
            delta = chunk.choices[0].delta.content or ""
            if delta:
                # Each chunk is plain text; backend will wrap into SSE
                yield delta

        if is_emergency:
            yield (
                "\n\n⚠️ This may be an emergency. Please go to the nearest hospital immediately "
                "or call your local emergency number. I am not a substitute for a doctor."
            )

    return StreamingResponse(generate(), media_type="text/event-stream")
