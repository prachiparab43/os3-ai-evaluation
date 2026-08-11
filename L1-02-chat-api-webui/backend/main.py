from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from models import ChatRequest, ChatResponse
from session_store import get_history, add_message
from llm_client import get_llm_response


app = FastAPI(
    title="Chat API",
    description="L1-02 Chat API and Web-Based Chat Interface",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    session_id = request.session_id or str(uuid4())

    history = get_history(session_id)

    add_message(
        session_id,
        "user",
        message
    )

    history = get_history(session_id)

    try:
        reply = get_llm_response(history)

    except Exception as e:
        print("LLM ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    add_message(
        session_id,
        "assistant",
        reply
    )

    return ChatResponse(
        session_id=session_id,
        reply=reply,
        timestamp=datetime.now(timezone.utc).isoformat()
    )