from fastapi import APIRouter, HTTPException

from app import db
from app.claude_client import send_message
from app.schemas import ChatRequest, ChatResponse

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    conversation_id = request.conversation_id
    if conversation_id and not db.conversation_exists(conversation_id):
        raise HTTPException(status_code=404, detail="conversation_id not found")
    conversation_id = db.create_conversation(conversation_id)

    db.add_message(conversation_id, "user", request.message)
    history = db.get_history(conversation_id)

    try:
        reply = send_message(history)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:  # anthropic.APIError and friends
        raise HTTPException(status_code=502, detail=f"Claude API error: {exc}") from exc

    db.add_message(conversation_id, "assistant", reply)

    return ChatResponse(conversation_id=conversation_id, reply=reply)
