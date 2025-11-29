from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import chat  # you can add auth, feedback later

app = FastAPI(
    title="Health AI Chatbot Backend",
    version="1.0.0"
)

# CORS so React (localhost:5173) can call backend
origins = [
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router, prefix="/api/v1/chat", tags=["chat"])

@app.get("/")
def root():
    return {"message": "Health AI Chatbot Backend is running"}
