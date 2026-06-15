from typing import Optional, List, Dict, Any
from fastapi import APIRouter
from pydantic import BaseModel
from app.rag.pipeline import query_rag
from app.core.deps import CurrentAdmin

router = APIRouter(tags=["chat"])


class ChatRequest(BaseModel):
    query: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    session_id: Optional[str] = None
    sources: Optional[List[Dict[str, Any]]] = None


async def handle_chat_query(request: ChatRequest) -> dict:
    result = await query_rag(request.query)
    return {
        "response": result["response"],
        "session_id": request.session_id,
        "sources": result.get("sources", []),
    }


@router.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    return await handle_chat_query(request)


@router.post("/api/admin/chat", response_model=ChatResponse)
async def admin_chat(request: ChatRequest, _: CurrentAdmin):
    return await handle_chat_query(request)
