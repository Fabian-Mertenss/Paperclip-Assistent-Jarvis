from fastapi import APIRouter, HTTPException

from app import db

router = APIRouter()


@router.get("/history/{conversation_id}")
def get_history(conversation_id: str) -> dict:
    if not db.conversation_exists(conversation_id):
        raise HTTPException(status_code=404, detail="conversation_id not found")
    return {
        "conversation_id": conversation_id,
        "messages": db.get_history(conversation_id),
    }
